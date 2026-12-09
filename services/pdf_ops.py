from __future__ import annotations

import base64
import csv
import io
import zipfile
from typing import Any

import pymupdf as fitz  # PyMuPDF
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
import pdfplumber
from PIL import Image
from docx import Document as DocxDocument
from docx.shared import Pt


from services.pdf_excel_engine import convert_pdf_to_excel


def _open_pdf_unlocked(pdf_bytes: bytes) -> fitz.Document:
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as exc:
        raise ValueError("Invalid or corrupted PDF file.") from exc
    if doc.needs_pass:
        doc.close()
        raise ValueError("This PDF is password-protected. Please unlock it first using Watermark & Protect PDF.")
    return doc


def parse_page_range(spec: str, total_pages: int) -> list[int]:
    """Parse 1-based page range string like '1-3, 5, 7-' into sorted 0-based indices."""
    cleaned = (spec or "").strip().lower()
    if not cleaned or cleaned == "all":
        return list(range(total_pages))

    indices: list[int] = []
    seen: set[int] = set()
    try:
        for part in cleaned.split(","):
            token = part.strip()
            if not token:
                continue
            if "-" in token:
                start_s, end_s = token.split("-", 1)
                start = int(start_s) if start_s.strip() else 1
                end = int(end_s) if end_s.strip() else total_pages
                if start > end:
                    start, end = end, start
                for p in range(max(1, start), min(total_pages, end) + 1):
                    idx = p - 1
                    if idx not in seen:
                        seen.add(idx)
                        indices.append(idx)
            else:
                p = int(token)
                if 1 <= p <= total_pages:
                    idx = p - 1
                    if idx not in seen:
                        seen.add(idx)
                        indices.append(idx)
    except ValueError as exc:
        raise ValueError(f"Invalid page range '{spec}'. Use format like '1-3, 5' or 'all'.") from exc
    if not indices:
        raise ValueError(f"No valid pages found in range '{spec}' (PDF has {total_pages} pages).")
    return indices


def _clean_cell(val: Any) -> str:
    if val is None:
        return ""
    return str(val).replace("\r\n", "\n").strip()


def pdf_to_excel(
    pdf_bytes: bytes,
    output_format: str = "xlsx",
    layout: str = "combined",
    page_range: str = "all",
) -> tuple[bytes, dict[str, Any]]:
    """Extract layout-faithful tables, banners, and numbers from PDF to XLSX or CSV."""
    doc = _open_pdf_unlocked(pdf_bytes)
    try:
        selected_indices = parse_page_range(page_range, doc.page_count)
    finally:
        doc.close()

    return convert_pdf_to_excel(
        pdf_bytes,
        output_format=output_format,
        layout=layout,
        page_indices=selected_indices,
    )


def pdf_to_images(
    pdf_bytes: bytes,
    fmt: str = "jpg",
    dpi: int = 150,
    quality: int = 88,
    page_range: str = "all",
    base_name: str = "page",
) -> tuple[bytes, str, str, dict[str, Any], list[dict[str, str]]]:
    """Render PDF pages to JPG or PNG. Returns (bytes, filename, media_type, stats, previews)."""
    fmt_clean = fmt.lower().strip()
    if fmt_clean not in ("jpg", "jpeg", "png"):
        fmt_clean = "jpg"
    ext = "jpg" if fmt_clean in ("jpg", "jpeg") else "png"
    dpi = max(72, min(dpi, 300))
    quality = max(20, min(quality, 98))

    doc = _open_pdf_unlocked(pdf_bytes)
    try:
        total_pages = doc.page_count
        selected = parse_page_range(page_range, total_pages)
        zoom = dpi / 72.0
        matrix = fitz.Matrix(zoom, zoom)

        rendered: list[tuple[str, bytes]] = []
        previews: list[dict[str, str]] = []

        for idx in selected:
            page = doc[idx]
            pix = page.get_pixmap(matrix=matrix, alpha=False)
            pil_img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

            img_buf = io.BytesIO()
            if ext == "jpg":
                pil_img.save(img_buf, format="JPEG", quality=quality, optimize=True, progressive=True)
            else:
                pil_img.save(img_buf, format="PNG", optimize=True)
            img_bytes = img_buf.getvalue()
            fname = f"{base_name}_page_{idx + 1}.{ext}"
            rendered.append((fname, img_bytes))

            if len(previews) < 8:
                thumb = pil_img.copy()
                thumb.thumbnail((360, 480))
                t_buf = io.BytesIO()
                thumb.save(t_buf, format="JPEG", quality=75)
                b64 = base64.b64encode(t_buf.getvalue()).decode("ascii")
                previews.append({
                    "label": f"Page {idx + 1} ({pix.width}x{pix.height})",
                    "data_url": f"data:image/jpeg;base64,{b64}",
                })
    finally:
        doc.close()

    stats = {
        "total_pages": total_pages,
        "exported_pages": len(rendered),
        "dpi": dpi,
        "format": ext.upper(),
    }

    if len(rendered) == 1:
        fname, data = rendered[0]
        mime = "image/jpeg" if ext == "jpg" else "image/png"
        return data, fname, mime, stats, previews

    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fname, data in rendered:
            zf.writestr(fname, data)

    return zip_buf.getvalue(), f"{base_name}_pages.zip", "application/zip", stats, previews


def compress_pdf(
    pdf_bytes: bytes,
    level: str = "medium",
    rasterize: bool = False,
) -> tuple[bytes, dict[str, Any]]:
    """Compress PDF by re-encoding embedded images, cleaning objects, and deflating streams."""
    presets = {
        "low": {"quality": 85, "max_dim": 2200, "raster_dpi": 180},
        "medium": {"quality": 62, "max_dim": 1500, "raster_dpi": 135},
        "extreme": {"quality": 42, "max_dim": 1050, "raster_dpi": 96},
    }
    cfg = presets.get(level.lower(), presets["medium"])
    original_size = len(pdf_bytes)

    doc = _open_pdf_unlocked(pdf_bytes)
    page_count = doc.page_count
    images_recompressed = 0

    try:
        if rasterize:
            # Flatten pages into compressed JPEG-backed PDF pages (effective for bloated vector/CAD PDFs)
            out_doc = fitz.open()
            zoom = cfg["raster_dpi"] / 72.0
            mat = fitz.Matrix(zoom, zoom)
            for page in doc:
                pix = page.get_pixmap(matrix=mat, alpha=False)
                pil_img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                img_buf = io.BytesIO()
                pil_img.save(img_buf, format="JPEG", quality=cfg["quality"], optimize=True)
                rect = page.rect
                new_page = out_doc.new_page(width=rect.width, height=rect.height)
                new_page.insert_image(rect, stream=img_buf.getvalue())
                images_recompressed += 1
            best_bytes = out_doc.tobytes(garbage=4, deflate=True, clean=True)
            out_doc.close()
        else:
            seen_xrefs: set[int] = set()
            for page in doc:
                for img_info in page.get_images(full=True):
                    xref = img_info[0]
                    if xref in seen_xrefs:
                        continue
                    seen_xrefs.add(xref)
                    try:
                        base_img = doc.extract_image(xref)
                    except Exception:
                        continue
                    if not base_img or not base_img.get("image"):
                        continue
                    # Skip soft masks / tiny icons
                    if base_img.get("smask", 0) != 0:
                        continue
                    w = int(base_img.get("width", 0))
                    h = int(base_img.get("height", 0))
                    if w <= 32 or h <= 32:
                        continue

                    orig_img_bytes = base_img["image"]
                    try:
                        pil = Image.open(io.BytesIO(orig_img_bytes))
                        if pil.mode in ("RGBA", "LA", "P"):
                            if pil.mode == "P" and "transparency" in pil.info:
                                continue
                            if pil.mode in ("RGBA", "LA"):
                                bg = Image.new("RGB", pil.size, (255, 255, 255))
                                bg.paste(pil, mask=pil.split()[-1])
                                pil = bg
                            else:
                                pil = pil.convert("RGB")
                        elif pil.mode != "RGB":
                            pil = pil.convert("RGB")

                        max_dim = cfg["max_dim"]
                        if max(pil.width, pil.height) > max_dim:
                            pil.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

                        re_buf = io.BytesIO()
                        pil.save(re_buf, format="JPEG", quality=cfg["quality"], optimize=True)
                        new_img_bytes = re_buf.getvalue()
                        if len(new_img_bytes) < len(orig_img_bytes) * 0.95:
                            page.replace_image(xref, stream=new_img_bytes)
                            images_recompressed += 1
                    except Exception:
                        continue

            best_bytes = doc.tobytes(garbage=4, deflate=True, clean=True, use_objstms=True)
    finally:
        doc.close()

    # Keep original if compression somehow grew a tiny already-optimal PDF
    kept_original = False
    if len(best_bytes) >= original_size and not rasterize:
        best_bytes = pdf_bytes
        kept_original = True

    return best_bytes, {
        "pages": page_count,
        "level": level,
        "rasterized": rasterize,
        "images_recompressed": images_recompressed,
        "already_optimal": kept_original,
    }


def merge_pdfs(pdf_files: list[bytes]) -> tuple[bytes, dict[str, Any]]:
    """Merge multiple PDF byte buffers into one PDF."""
    merged = fitz.open()
    total_pages = 0
    try:
        for data in pdf_files:
            src = _open_pdf_unlocked(data)
            try:
                total_pages += src.page_count
                merged.insert_pdf(src)
            finally:
                src.close()
        out = merged.tobytes(garbage=3, deflate=True)
    finally:
        merged.close()

    return out, {
        "files_merged": len(pdf_files),
        "total_pages": total_pages,
    }


def split_pdf(
    pdf_bytes: bytes,
    mode: str = "range",
    page_range: str = "1",
    every_n: int = 1,
    base_name: str = "split",
) -> tuple[bytes, str, str, dict[str, Any]]:
    """Split or extract pages from a PDF."""
    src = _open_pdf_unlocked(pdf_bytes)
    try:
        total_pages = src.page_count
        if mode == "range":
            indices = parse_page_range(page_range, total_pages)
            out_doc = fitz.open()
            try:
                for idx in indices:
                    out_doc.insert_pdf(src, from_page=idx, to_page=idx)
                out_bytes = out_doc.tobytes(garbage=3, deflate=True)
            finally:
                out_doc.close()
            return out_bytes, f"{base_name}_extracted.pdf", "application/pdf", {
                "total_pages": total_pages,
                "output_files": 1,
                "extracted_pages": len(indices),
            }

        step = 1 if mode == "each" else max(1, every_n)
        zip_buf = io.BytesIO()
        parts = 0
        with zipfile.ZipFile(zip_buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for start in range(0, total_pages, step):
                end = min(total_pages - 1, start + step - 1)
                part_doc = fitz.open()
                try:
                    part_doc.insert_pdf(src, from_page=start, to_page=end)
                    label = f"p{start + 1}" if start == end else f"p{start + 1}-{end + 1}"
                    zf.writestr(f"{base_name}_{label}.pdf", part_doc.tobytes(garbage=3, deflate=True))
                    parts += 1
                finally:
                    part_doc.close()

        return zip_buf.getvalue(), f"{base_name}_split.zip", "application/zip", {
            "total_pages": total_pages,
            "output_files": parts,
            "pages_per_file": step,
        }
    finally:
        src.close()


def organize_pdf(
    pdf_bytes: bytes,
    rotation: int = 0,
    rotate_pages: str = "all",
    delete_pages: str = "",
) -> tuple[bytes, dict[str, Any]]:
    """Rotate selected pages and/or delete unwanted pages from a PDF."""
    if rotation not in (90, 180, 270) and not delete_pages.strip():
        raise ValueError("Please select a rotation angle or enter pages to delete.")
    doc = _open_pdf_unlocked(pdf_bytes)
    try:
        total_pages = doc.page_count
        if rotation in (90, 180, 270):
            targets = parse_page_range(rotate_pages, total_pages)
            for idx in targets:
                page = doc[idx]
                page.set_rotation((page.rotation + rotation) % 360)

        deleted_count = 0
        if delete_pages.strip():
            to_delete = sorted(parse_page_range(delete_pages, total_pages), reverse=True)
            if len(to_delete) >= total_pages:
                raise ValueError("Cannot delete all pages from the PDF.")
            for idx in to_delete:
                doc.delete_page(idx)
                deleted_count += 1

        remaining = doc.page_count
        out_bytes = doc.tobytes(garbage=3, deflate=True)
    finally:
        doc.close()

    return out_bytes, {
        "original_pages": total_pages,
        "remaining_pages": remaining,
        "deleted_pages": deleted_count,
        "rotation_applied": rotation,
    }


def watermark_and_protect_pdf(
    pdf_bytes: bytes,
    watermark_text: str = "",
    watermark_opacity: float = 0.22,
    user_password: str = "",
    unlock_password: str = "",
) -> tuple[bytes, dict[str, Any]]:
    """Add diagonal watermark, encrypt with password, or unlock an encrypted PDF."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    try:
        was_locked = doc.needs_pass
        if was_locked:
            if not unlock_password or not doc.authenticate(unlock_password):
                raise ValueError("This PDF is password-protected. Please enter the correct current password.")
        elif not watermark_text.strip() and not user_password.strip():
            raise ValueError("Please enter a watermark text or set a password.")

        wm_applied = False
        text = watermark_text.strip()
        if text:
            wm_applied = True
            opacity = max(0.05, min(0.85, watermark_opacity))
            for page in doc:
                rect = page.rect
                cx, cy = rect.width / 2, rect.height / 2
                fontsize = max(24, min(rect.width, rect.height) / 9)
                tw = fitz.get_text_length(text, fontname="helv", fontsize=fontsize)
                p = fitz.Point(cx - tw / 2, cy)
                page.insert_text(
                    p,
                    text,
                    fontname="helv",
                    fontsize=fontsize,
                    color=(0.35, 0.4, 0.5),
                    fill_opacity=opacity,
                    morph=(fitz.Point(cx, cy), fitz.Matrix(45)),
                )

        encrypted = False
        if user_password.strip():
            encrypted = True
            out_bytes = doc.tobytes(
                garbage=3,
                deflate=True,
                encryption=fitz.PDF_ENCRYPT_AES_256,
                user_pw=user_password,
                owner_pw=user_password + "_owner",
            )
        else:
            out_bytes = doc.tobytes(garbage=3, deflate=True)

        pages = doc.page_count
    finally:
        doc.close()

    return out_bytes, {
        "pages": pages,
        "watermark_applied": wm_applied,
        "password_protected": encrypted,
        "unlocked": bool(unlock_password and not encrypted),
    }


def pdf_to_word(
    pdf_bytes: bytes,
    output_format: str = "docx",
    page_range: str = "all",
) -> tuple[bytes, dict[str, Any]]:
    """Convert PDF text and tables into an editable DOCX or plain TXT file."""
    doc = _open_pdf_unlocked(pdf_bytes)
    try:
        total_pages = doc.page_count
        selected = parse_page_range(page_range, total_pages)

        if output_format.lower() == "txt":
            parts: list[str] = []
            for idx in selected:
                parts.append(f"=== Page {idx + 1} ===\n{doc[idx].get_text('text').strip()}")
            txt_bytes = "\n\n".join(parts).encode("utf-8")
            return txt_bytes, {
                "total_pages": total_pages,
                "pages_converted": len(selected),
                "format": "TXT",
            }

        docx_doc = DocxDocument()
        plumber_pdf = pdfplumber.open(io.BytesIO(pdf_bytes))
        tables_count = 0
        try:
            for pos, idx in enumerate(selected):
                if pos > 0:
                    docx_doc.add_page_break()

                page = doc[idx]
                p_dict = page.get_text("dict")
                for block in p_dict.get("blocks", []):
                    if block.get("type") != 0:
                        continue
                    lines_text: list[str] = []
                    max_size = 0.0
                    is_bold = False
                    for line in block.get("lines", []):
                        spans_txt = []
                        for span in line.get("spans", []):
                            t = span.get("text", "")
                            if t:
                                spans_txt.append(t)
                                max_size = max(max_size, float(span.get("size", 11)))
                                if span.get("flags", 0) & 16:
                                    is_bold = True
                        joined = "".join(spans_txt).strip()
                        if joined:
                            lines_text.append(joined)

                    para_text = " ".join(lines_text).strip()
                    if not para_text:
                        continue

                    if max_size >= 18:
                        docx_doc.add_heading(para_text, level=1)
                    elif max_size >= 14:
                        docx_doc.add_heading(para_text, level=2)
                    else:
                        p = docx_doc.add_paragraph()
                        run = p.add_run(para_text)
                        run.bold = is_bold
                        run.font.size = Pt(11)

                # Append any bordered tables from the page
                p_tables = plumber_pdf.pages[idx].extract_tables() or []
                for tbl in p_tables:
                    cleaned = [
                        [_clean_cell(c) for c in r]
                        for r in tbl
                        if r and any(_clean_cell(c) for c in r)
                    ]
                    if not cleaned:
                        continue
                    cols = max(len(r) for r in cleaned)
                    word_tbl = docx_doc.add_table(rows=len(cleaned), cols=cols)
                    word_tbl.style = "Table Grid"
                    for r_i, row in enumerate(cleaned):
                        for c_i in range(cols):
                            val = row[c_i] if c_i < len(row) else ""
                            word_tbl.cell(r_i, c_i).text = val
                    docx_doc.add_paragraph("")
                    tables_count += 1
        finally:
            plumber_pdf.close()

        out_buf = io.BytesIO()
        docx_doc.save(out_buf)
        return out_buf.getvalue(), {
            "total_pages": total_pages,
            "pages_converted": len(selected),
            "tables_included": tables_count,
            "format": "DOCX",
        }
    finally:
        doc.close()
