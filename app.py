from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Annotated

from fastapi import Body, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from services.ai_ops import GEMINI_MODEL, ai_assist, ai_export_document, resolve_gemini_key
from services.business_ops import generate_invoice_pdf, generate_qr_code
from services.image_ops import compress_images, convert_images, images_to_pdf, remove_background
from services.office_ops import excel_to_pdf, word_to_pdf
from services.pdf_ops import (
    compress_pdf,
    merge_pdfs,
    organize_pdf,
    pdf_to_excel,
    pdf_to_images,
    pdf_to_word,
    split_pdf,
    watermark_and_protect_pdf,
)
from services.storage import build_result_payload, store


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
STATIC_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="FileCraft", version="2.1.0")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

STATS_FILE = BASE_DIR / "temp_outputs" / "site_stats.json"
STATS_FILE.parent.mkdir(parents=True, exist_ok=True)
ACTIVE_SESSIONS: dict[str, float] = {}
SEEN_SESSIONS: set[str] = set()
ACTIVE_TTL = 120.0


def _load_total_visits() -> int:
    try:
        if STATS_FILE.exists():
            data = json.loads(STATS_FILE.read_text(encoding="utf-8"))
            return int(data.get("total_visits", 0))
    except Exception:
        pass
    return 0


def _save_total_visits(count: int) -> None:
    try:
        STATS_FILE.write_text(json.dumps({"total_visits": count}), encoding="utf-8")
    except Exception:
        pass


TOTAL_VISITS = _load_total_visits()


def _prune_sessions() -> int:
    now = time.time()
    stale = [sid for sid, ts in ACTIVE_SESSIONS.items() if now - ts > ACTIVE_TTL]
    for sid in stale:
        ACTIVE_SESSIONS.pop(sid, None)
    return max(1, len(ACTIVE_SESSIONS)) if ACTIVE_SESSIONS else 0


@app.middleware("http")
async def disable_static_cache(request: Request, call_next):
    response = await call_next(request)
    if request.url.path == "/" or request.url.path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    return response


@app.get("/favicon.ico", include_in_schema=False)
async def favicon() -> Response:
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
        '<defs><linearGradient id="fcg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#3a3fe6"/><stop offset="100%" stop-color="#7c3aed"/>'
        '</linearGradient></defs>'
        '<rect width="32" height="32" rx="9" fill="url(#fcg)"/>'
        '<path d="M9 9.5A1.5 1.5 0 0 1 10.5 8h7l5.5 5.5v9A1.5 1.5 0 0 1 21.5 24h-11A1.5 1.5 0 0 1 9 22.5v-13Z" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round"/>'
        '<path d="M17.5 8v5.5H23" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round"/>'
        '<path d="M12.5 17.5h7M12.5 20.5h4.5" stroke="#fff" stroke-width="2" stroke-linecap="round"/>'
        '</svg>'
    )
    return Response(content=svg, media_type="image/svg+xml")


def _stem(filename: str | None, fallback: str = "document") -> str:
    if not filename:
        return fallback
    return os.path.splitext(os.path.basename(filename))[0] or fallback


async def _read_single(file: UploadFile) -> tuple[str, bytes]:
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    return file.filename or "file", data


async def _read_many(files: list[UploadFile]) -> list[tuple[str, bytes]]:
    if not files:
        raise HTTPException(status_code=400, detail="Please upload at least one file.")
    items: list[tuple[str, bytes]] = []
    for f in files:
        data = await f.read()
        if data:
            items.append((f.filename or "file", data))
    if not items:
        raise HTTPException(status_code=400, detail="All uploaded files are empty.")
    return items


@app.get("/", response_class=HTMLResponse)
async def index() -> FileResponse:
    return FileResponse(str(STATIC_DIR / "index.html"))


SEO_TOOL_IDS = [
    "pdf-to-excel", "excel-to-pdf", "image-to-pdf", "pdf-to-jpg",
    "compress-image", "compress-pdf", "merge-pdf", "split-pdf",
    "organize-pdf", "protect-pdf", "word-to-pdf", "pdf-to-word",
    "convert-image", "remove-background",
    "sip-calculator", "stepup-sip", "emi-calculator", "compound-interest", "retirement-planner",
    "invoice-generator", "email-signature", "qr-generator", "profit-margin", "discount-calculator",
    "ai-studio",
]


@app.get("/robots.txt", include_in_schema=False)
async def robots_txt(request: Request) -> Response:
    base = str(request.base_url).rstrip("/")
    content = f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n"
    return Response(content=content, media_type="text/plain")


@app.get("/sitemap.xml", include_in_schema=False)
async def sitemap_xml(request: Request) -> Response:
    base = str(request.base_url).rstrip("/")
    urls = [f"  <url><loc>{base}/</loc><changefreq>weekly</changefreq><priority>1.0</priority></url>"]
    for tid in SEO_TOOL_IDS:
        urls.append(f"  <url><loc>{base}/?tool={tid}</loc><changefreq>weekly</changefreq><priority>0.8</priority></url>")
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n"
    return Response(content=xml, media_type="application/xml")


@app.get("/api/health")
async def health() -> JSONResponse:
    return JSONResponse({"status": "ok", "app": "FileCraft"})


@app.post("/api/ping")
async def ping_live_user(payload: dict = Body(default={})) -> JSONResponse:
    global TOTAL_VISITS
    sid = str(payload.get("sid") or "").strip()[:64]
    if sid:
        ACTIVE_SESSIONS[sid] = time.time()
        if sid not in SEEN_SESSIONS:
            SEEN_SESSIONS.add(sid)
            TOTAL_VISITS += 1
            _save_total_visits(TOTAL_VISITS)
    live_count = _prune_sessions()
    return JSONResponse({"live_users": max(1, live_count), "total_visits": TOTAL_VISITS})


@app.get("/api/stats")
async def get_stats() -> JSONResponse:
    live_count = _prune_sessions()
    return JSONResponse({"live_users": live_count, "total_visits": TOTAL_VISITS})


@app.get("/api/download/{file_id}")
async def download_file(file_id: str) -> FileResponse:
    record = store.get(file_id)
    if not record or not record.path.exists():
        raise HTTPException(status_code=404, detail="File expired or not found. Please convert again.")
    return FileResponse(
        path=str(record.path),
        filename=record.filename,
        media_type=record.media_type,
    )


@app.post("/api/pdf-to-excel")
async def api_pdf_to_excel(
    file: Annotated[UploadFile, File(...)],
    output_format: Annotated[str, Form()] = "xlsx",
    layout: Annotated[str, Form()] = "combined",
    page_range: Annotated[str, Form()] = "all",
) -> JSONResponse:
    fname, raw = await _read_single(file)
    try:
        out_bytes, stats = pdf_to_excel(raw, output_format=output_format, layout=layout, page_range=page_range)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"PDF to Excel failed: {exc}") from exc

    ext = "csv" if output_format.lower() == "csv" else "xlsx"
    mime = "text/csv" if ext == "csv" else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    rec = store.register_bytes(out_bytes, f"{_stem(fname)}.{ext}", mime)
    return JSONResponse(build_result_payload(rec, len(raw), stats=stats))


@app.post("/api/excel-to-pdf")
async def api_excel_to_pdf(
    file: Annotated[UploadFile, File(...)],
    page_size: Annotated[str, Form()] = "A4",
    orientation: Annotated[str, Form()] = "auto",
) -> JSONResponse:
    fname, raw = await _read_single(file)
    try:
        out_bytes, stats = excel_to_pdf(raw, filename=fname, page_size=page_size, orientation=orientation)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Excel to PDF failed: {exc}") from exc

    rec = store.register_bytes(out_bytes, f"{_stem(fname)}.pdf", "application/pdf")
    return JSONResponse(build_result_payload(rec, len(raw), stats=stats))


@app.post("/api/image-to-pdf")
async def api_image_to_pdf(
    files: Annotated[list[UploadFile], File(...)],
    page_size: Annotated[str, Form()] = "A4",
    orientation: Annotated[str, Form()] = "auto",
    margin: Annotated[str, Form()] = "small",
) -> JSONResponse:
    items = await _read_many(files)
    total_in = sum(len(d) for _, d in items)
    try:
        out_bytes, stats = images_to_pdf(items, page_size=page_size, orientation=orientation, margin=margin)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Image to PDF failed: {exc}") from exc

    base = _stem(items[0][0], "images")
    rec = store.register_bytes(out_bytes, f"{base}.pdf", "application/pdf")
    return JSONResponse(build_result_payload(rec, total_in, stats=stats))


@app.post("/api/pdf-to-jpg")
async def api_pdf_to_jpg(
    file: Annotated[UploadFile, File(...)],
    fmt: Annotated[str, Form()] = "jpg",
    dpi: Annotated[int, Form()] = 150,
    quality: Annotated[int, Form()] = 88,
    page_range: Annotated[str, Form()] = "all",
) -> JSONResponse:
    fname, raw = await _read_single(file)
    try:
        out_bytes, out_name, mime, stats, previews = pdf_to_images(
            raw, fmt=fmt, dpi=dpi, quality=quality, page_range=page_range, base_name=_stem(fname, "page")
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"PDF to Image failed: {exc}") from exc

    rec = store.register_bytes(out_bytes, out_name, mime)
    return JSONResponse(build_result_payload(rec, len(raw), stats=stats, previews=previews))


@app.post("/api/compress-image")
async def api_compress_image(
    files: Annotated[list[UploadFile], File(...)],
    quality: Annotated[int, Form()] = 75,
    max_width: Annotated[int, Form()] = 0,
    target_kb: Annotated[int, Form()] = 0,
    output_format: Annotated[str, Form()] = "auto",
) -> JSONResponse:
    items = await _read_many(files)
    total_in = sum(len(d) for _, d in items)
    try:
        out_bytes, out_name, mime, stats, previews = compress_images(
            items, quality=quality, max_width=max_width, target_kb=target_kb, output_format=output_format
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Image compression failed: {exc}") from exc

    rec = store.register_bytes(out_bytes, out_name, mime)
    return JSONResponse(build_result_payload(rec, total_in, stats=stats, previews=previews))


@app.post("/api/compress-pdf")
async def api_compress_pdf(
    file: Annotated[UploadFile, File(...)],
    level: Annotated[str, Form()] = "medium",
    rasterize: Annotated[bool, Form()] = False,
) -> JSONResponse:
    fname, raw = await _read_single(file)
    try:
        out_bytes, stats = compress_pdf(raw, level=level, rasterize=rasterize)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"PDF compression failed: {exc}") from exc

    rec = store.register_bytes(out_bytes, f"{_stem(fname)}_compressed.pdf", "application/pdf")
    return JSONResponse(build_result_payload(rec, len(raw), stats=stats))


@app.post("/api/merge-pdf")
async def api_merge_pdf(
    files: Annotated[list[UploadFile], File(...)],
) -> JSONResponse:
    items = await _read_many(files)
    if len(items) < 2:
        raise HTTPException(status_code=400, detail="Please upload at least 2 PDF files to merge.")
    total_in = sum(len(d) for _, d in items)
    try:
        out_bytes, stats = merge_pdfs([d for _, d in items])
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Merge PDF failed: {exc}") from exc

    rec = store.register_bytes(out_bytes, "merged_document.pdf", "application/pdf")
    return JSONResponse(build_result_payload(rec, total_in, stats=stats))


@app.post("/api/split-pdf")
async def api_split_pdf(
    file: Annotated[UploadFile, File(...)],
    mode: Annotated[str, Form()] = "range",
    page_range: Annotated[str, Form()] = "1",
    every_n: Annotated[int, Form()] = 1,
) -> JSONResponse:
    fname, raw = await _read_single(file)
    try:
        out_bytes, out_name, mime, stats = split_pdf(
            raw, mode=mode, page_range=page_range, every_n=every_n, base_name=_stem(fname, "split")
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Split PDF failed: {exc}") from exc

    rec = store.register_bytes(out_bytes, out_name, mime)
    return JSONResponse(build_result_payload(rec, len(raw), stats=stats))


@app.post("/api/organize-pdf")
async def api_organize_pdf(
    file: Annotated[UploadFile, File(...)],
    rotation: Annotated[int, Form()] = 0,
    rotate_pages: Annotated[str, Form()] = "all",
    delete_pages: Annotated[str, Form()] = "",
) -> JSONResponse:
    fname, raw = await _read_single(file)
    try:
        out_bytes, stats = organize_pdf(
            raw, rotation=rotation, rotate_pages=rotate_pages, delete_pages=delete_pages
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Organize PDF failed: {exc}") from exc

    rec = store.register_bytes(out_bytes, f"{_stem(fname)}_edited.pdf", "application/pdf")
    return JSONResponse(build_result_payload(rec, len(raw), stats=stats))


@app.post("/api/protect-pdf")
async def api_protect_pdf(
    file: Annotated[UploadFile, File(...)],
    watermark_text: Annotated[str, Form()] = "",
    watermark_opacity: Annotated[float, Form()] = 0.22,
    user_password: Annotated[str, Form()] = "",
    unlock_password: Annotated[str, Form()] = "",
) -> JSONResponse:
    fname, raw = await _read_single(file)
    try:
        out_bytes, stats = watermark_and_protect_pdf(
            raw,
            watermark_text=watermark_text,
            watermark_opacity=watermark_opacity,
            user_password=user_password,
            unlock_password=unlock_password,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"PDF Protect/Watermark failed: {exc}") from exc

    rec = store.register_bytes(out_bytes, f"{_stem(fname)}_secured.pdf", "application/pdf")
    return JSONResponse(build_result_payload(rec, len(raw), stats=stats))


@app.post("/api/word-to-pdf")
async def api_word_to_pdf(
    file: Annotated[UploadFile, File(...)],
    page_size: Annotated[str, Form()] = "A4",
) -> JSONResponse:
    fname, raw = await _read_single(file)
    try:
        out_bytes, stats = word_to_pdf(raw, filename=fname, page_size=page_size)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Word to PDF failed: {exc}") from exc

    rec = store.register_bytes(out_bytes, f"{_stem(fname)}.pdf", "application/pdf")
    return JSONResponse(build_result_payload(rec, len(raw), stats=stats))


@app.post("/api/pdf-to-word")
async def api_pdf_to_word(
    file: Annotated[UploadFile, File(...)],
    output_format: Annotated[str, Form()] = "docx",
    page_range: Annotated[str, Form()] = "all",
) -> JSONResponse:
    fname, raw = await _read_single(file)
    try:
        out_bytes, stats = pdf_to_word(raw, output_format=output_format, page_range=page_range)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"PDF to Word failed: {exc}") from exc

    ext = "txt" if output_format.lower() == "txt" else "docx"
    mime = "text/plain" if ext == "txt" else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    rec = store.register_bytes(out_bytes, f"{_stem(fname)}.{ext}", mime)
    return JSONResponse(build_result_payload(rec, len(raw), stats=stats))


@app.post("/api/convert-image")
async def api_convert_image(
    files: Annotated[list[UploadFile], File(...)],
    target_format: Annotated[str, Form()] = "png",
    quality: Annotated[int, Form()] = 92,
) -> JSONResponse:
    items = await _read_many(files)
    total_in = sum(len(d) for _, d in items)
    try:
        out_bytes, out_name, mime, stats, previews = convert_images(
            items, target_format=target_format, quality=quality
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Image conversion failed: {exc}") from exc

    rec = store.register_bytes(out_bytes, out_name, mime)
    return JSONResponse(build_result_payload(rec, total_in, stats=stats, previews=previews))


@app.post("/api/remove-background")
async def api_remove_background(
    file: Annotated[UploadFile, File(...)],
    mode: Annotated[str, Form()] = "auto",
    bg_color: Annotated[str, Form()] = "transparent",
    sensitivity: Annotated[int, Form()] = 45,
) -> JSONResponse:
    fname, raw = await _read_single(file)
    try:
        out_bytes, out_name, mime, stats, previews = remove_background(
            raw, filename=fname, mode=mode, bg_color=bg_color, sensitivity=sensitivity
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Remove Background failed: {exc}") from exc

    rec = store.register_bytes(out_bytes, out_name, mime)
    return JSONResponse(build_result_payload(rec, len(raw), stats=stats, previews=previews))


@app.post("/api/generate-qr")
async def api_generate_qr(payload: dict = Body(...)) -> JSONResponse:
    try:
        data, fname, mime, data_url = generate_qr_code(
            content=str(payload.get("content") or ""),
            fill_color=str(payload.get("fill_color") or "#131316"),
            back_color=str(payload.get("back_color") or "#ffffff"),
            box_size=int(payload.get("box_size") or 10),
            fmt=str(payload.get("fmt") or "png"),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"QR generation failed: {exc}") from exc

    rec = store.register_bytes(data, fname, mime)
    return JSONResponse({
        "file_id": rec.file_id,
        "filename": rec.filename,
        "download_url": f"/api/download/{rec.file_id}",
        "preview_url": data_url,
        "size_human": f"{len(data) / 1024:.1f} KB",
    })


@app.post("/api/generate-invoice")
async def api_generate_invoice(payload: dict = Body(...)) -> JSONResponse:
    try:
        pdf_bytes, fname, stats = generate_invoice_pdf(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Invoice generation failed: {exc}") from exc

    rec = store.register_bytes(pdf_bytes, fname, "application/pdf")
    return JSONResponse(build_result_payload(rec, len(pdf_bytes), stats=stats))


@app.get("/api/ai/status")
async def api_ai_status() -> JSONResponse:
    return JSONResponse({
        "configured": bool(resolve_gemini_key()),
        "model": GEMINI_MODEL,
    })


@app.post("/api/ai/assist")
async def api_ai_assist(
    prompt: Annotated[str, Form()] = "",
    mode: Annotated[str, Form()] = "assistant",
    api_key: Annotated[str, Form()] = "",
    file: UploadFile | None = File(None),
) -> JSONResponse:
    fbytes: bytes | None = None
    fname = ""
    if file is not None:
        raw = await file.read()
        if raw:
            fbytes = raw
            fname = file.filename or "document"
    try:
        result = ai_assist(
            prompt=prompt,
            mode=mode,
            file_bytes=fbytes,
            filename=fname,
            override_key=api_key,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"AI request failed: {exc}") from exc

    return JSONResponse(result)


@app.post("/api/ai/export")
async def api_ai_export(payload: dict = Body(...)) -> JSONResponse:
    try:
        out_bytes, fname, mime = ai_export_document(
            content=str(payload.get("content") or ""),
            title=str(payload.get("title") or "AI_Document"),
            fmt=str(payload.get("fmt") or "pdf"),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"AI export failed: {exc}") from exc

    rec = store.register_bytes(out_bytes, fname, mime)
    return JSONResponse(build_result_payload(rec, len(out_bytes)))
