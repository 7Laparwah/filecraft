from __future__ import annotations

import base64
import csv
import io
import json
import os
import re
import time
from pathlib import Path
from typing import Any

import openpyxl
import pymupdf as fitz
import requests
from docx import Document as DocxDocument
from PIL import Image, ImageOps

from services.office_ops import word_to_pdf


BASE_DIR = Path(__file__).resolve().parent.parent
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "").strip() or "gemini-3.5-flash-lite"
FALLBACK_MODELS = ("gemini-3.5-flash-lite", "gemini-flash-lite-latest", "gemini-2.5-flash-lite", "gemini-3.5-flash")
GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"

TOOL_CATALOG_SUMMARY = """
Available FileCraft tools (id -> purpose):
- pdf-to-excel: Extract PDF tables/ledgers into formatted XLSX or CSV
- excel-to-pdf: Convert XLSX/CSV spreadsheets into paginated PDF
- image-to-pdf: Combine JPG/PNG/WEBP images into a PDF
- pdf-to-jpg: Render PDF pages as JPG/PNG images
- compress-image: Compress JPG/PNG/WEBP by quality or exact target KB (e.g. 50KB, 100KB)
- compress-pdf: Reduce PDF file size
- merge-pdf: Combine 2 or more PDFs into one
- split-pdf: Extract specific page ranges or split PDF pages
- organize-pdf: Rotate PDF pages (90/180/270) or delete pages
- protect-pdf: Add diagonal watermark, set password, or unlock PDF
- word-to-pdf: Convert DOCX/TXT/MD into formatted PDF
- pdf-to-word: Convert PDF into editable DOCX or TXT
- convert-image: Batch convert PNG/JPG/WEBP/ICO/BMP/TIFF
- remove-background: Remove image background into transparent PNG or solid color
- sip-calculator: Calculate mutual fund SIP returns
- stepup-sip: Step-up SIP growth calculator
- emi-calculator: Loan EMI & amortization calculator
- compound-interest: Compound interest calculator
- retirement-planner: Retirement corpus & SIP planner
- invoice-generator: GST Bill / Invoice Generator (0%, 3%, 5%, 18%, 40%, custom GST, Taxable, Total Balance, PDF)
- email-signature: HTML email signature builder
- qr-generator: QR Code generator (URL, UPI, Wi-Fi, Text)
- profit-margin: Profit margin & markup calculator
- discount-calculator: Discount & GST calculator
""".strip()


def resolve_gemini_key(override_key: str = "") -> str:
    """Resolve Gemini API key from env var, gitignored .env file, or user override."""
    env_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if env_key:
        return env_key

    dotenv_path = BASE_DIR / ".env"
    if dotenv_path.exists():
        try:
            for line in dotenv_path.read_text(encoding="utf-8").splitlines():
                stripped = line.strip()
                if not stripped or stripped.startswith("#") or "=" not in stripped:
                    continue
                k, v = stripped.split("=", 1)
                if k.strip() == "GEMINI_API_KEY":
                    val = v.strip().strip('"').strip("'")
                    if val:
                        return val
        except OSError:
            pass

    return (override_key or "").strip()


def extract_document_parts(file_bytes: bytes, filename: str) -> list[dict[str, Any]]:
    """Extract text or vision image parts from PDF, DOCX, XLSX/CSV, TXT, or Image files."""
    lower = (filename or "").lower()
    parts: list[dict[str, Any]] = []

    if lower.endswith((".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff")):
        pil = Image.open(io.BytesIO(file_bytes))
        pil = ImageOps.exif_transpose(pil)
        if pil.mode != "RGB":
            pil = pil.convert("RGB")
        pil.thumbnail((1400, 1400), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        pil.save(buf, format="JPEG", quality=85)
        parts.append({"text": f"[Attached Image: {filename} ({pil.width}x{pil.height})]"})
        parts.append({
            "inline_data": {
                "mime_type": "image/jpeg",
                "data": base64.b64encode(buf.getvalue()).decode("ascii"),
            }
        })
        return parts

    if lower.endswith(".pdf"):
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        try:
            if doc.needs_pass:
                raise ValueError("This PDF is password-protected. Please unlock it first before asking AI.")
            text_chunks: list[str] = []
            max_pages = min(doc.page_count, 12)
            for idx in range(max_pages):
                t = (doc[idx].get_text("text") or "").strip()
                if t:
                    text_chunks.append(f"--- Page {idx + 1} ---\n{t}")
            joined = "\n\n".join(text_chunks).strip()

            if len(joined) >= 40:
                parts.append({"text": f"[Attached PDF: {filename}, {doc.page_count} page(s)]\n\n{joined[:18000]}"})
            else:
                # Scanned PDF fallback: send first 2 pages as images for Gemini Vision
                parts.append({"text": f"[Attached Scanned PDF: {filename}, {doc.page_count} page(s)]"})
                for idx in range(min(doc.page_count, 2)):
                    pix = doc[idx].get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
                    pil = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                    pil.thumbnail((1400, 1400), Image.Resampling.LANCZOS)
                    buf = io.BytesIO()
                    pil.save(buf, format="JPEG", quality=82)
                    parts.append({
                        "inline_data": {
                            "mime_type": "image/jpeg",
                            "data": base64.b64encode(buf.getvalue()).decode("ascii"),
                        }
                    })
            return parts
        finally:
            doc.close()

    if lower.endswith(".docx"):
        d = DocxDocument(io.BytesIO(file_bytes))
        lines = [p.text.strip() for p in d.paragraphs if p.text.strip()]
        for tbl in d.tables[:8]:
            for row in tbl.rows[:40]:
                lines.append(" | ".join(c.text.strip() for c in row.cells))
        text = "\n".join(lines)[:18000]
        parts.append({"text": f"[Attached Word Document: {filename}]\n\n{text}"})
        return parts

    if lower.endswith((".xlsx", ".xlsm")):
        wb = openpyxl.load_workbook(io.BytesIO(file_bytes), data_only=True)
        lines: list[str] = []
        for sname in wb.sheetnames[:5]:
            lines.append(f"=== Sheet: {sname} ===")
            ws = wb[sname]
            for r_i, row in enumerate(ws.iter_rows(values_only=True)):
                if r_i >= 100:
                    break
                vals = ["" if v is None else str(v) for v in row]
                if any(vals):
                    lines.append(" | ".join(vals))
        parts.append({"text": f"[Attached Excel: {filename}]\n\n" + "\n".join(lines)[:18000]})
        return parts

    if lower.endswith(".csv"):
        raw_txt = file_bytes.decode("utf-8-sig", errors="replace")
        reader = csv.reader(io.StringIO(raw_txt))
        lines = [" | ".join(r) for i, r in enumerate(reader) if i < 120]
        parts.append({"text": f"[Attached CSV: {filename}]\n\n" + "\n".join(lines)[:18000]})
        return parts

    # TXT / MD / JSON / generic text
    text = file_bytes.decode("utf-8-sig", errors="replace")[:18000]
    parts.append({"text": f"[Attached File: {filename}]\n\n{text}"})
    return parts


def _call_gemini(
    system_prompt: str,
    user_parts: list[dict[str, Any]],
    api_key: str,
    json_mode: bool = False,
) -> str:
    if not api_key:
        raise ValueError(
            "Google Gemini API key is not configured yet. Please add GEMINI_API_KEY in server environment or AI Settings."
        )

    body: dict[str, Any] = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": user_parts}],
        "generationConfig": {
            "temperature": 0.35 if json_mode else 0.55,
            "maxOutputTokens": 4096,
        },
    }
    if json_mode:
        body["generationConfig"]["responseMimeType"] = "application/json"

    models_to_try = list(dict.fromkeys([GEMINI_MODEL, *FALLBACK_MODELS]))
    resp = None
    last_detail = ""
    for idx, model_name in enumerate(models_to_try):
        endpoint = f"{GEMINI_API_BASE}/{model_name}:generateContent"
        try:
            resp = requests.post(
                endpoint,
                headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
                json=body,
                timeout=35,
            )
        except requests.Timeout as exc:
            last_detail = f"Timeout contacting {model_name}: {exc}"
            if idx < len(models_to_try) - 1:
                continue
            raise ValueError(f"Network timeout contacting Gemini API: {exc}") from exc
        except requests.RequestException as exc:
            raise ValueError(f"Network error contacting Gemini API: {exc}") from exc

        if resp.status_code == 200:
            break

        detail = resp.text
        try:
            err_json = resp.json()
            detail = err_json.get("error", {}).get("message") or detail
        except Exception:
            pass
        last_detail = detail

        if resp.status_code in (400, 401, 403):
            raise ValueError(f"Gemini API error ({resp.status_code}): {detail}")
        # Retry / fall back across alternate models when unavailable or temporarily overloaded
        if resp.status_code in (404, 429, 503):
            if resp.status_code in (429, 503):
                time.sleep(0.8)
            continue
        raise ValueError(f"Gemini API request failed ({resp.status_code}): {detail}")

    if resp is None or resp.status_code != 200:
        code = resp.status_code if resp is not None else 500
        raise ValueError(f"Gemini API error ({code}): {last_detail}")

    data = resp.json()
    candidates = data.get("candidates") or []
    if not candidates:
        raise ValueError("Gemini returned an empty response. Please try rephrasing your prompt.")

    parts = candidates[0].get("content", {}).get("parts") or []
    text_out = "".join(p.get("text", "") for p in parts).strip()
    if not text_out:
        raise ValueError("Gemini returned no text output.")
    return text_out


def _parse_json_safe(raw: str) -> dict[str, Any]:
    cleaned = raw.strip()
    m = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
    if m:
        cleaned = m.group(0)
    return json.loads(cleaned)


def ai_assist(
    prompt: str,
    mode: str = "assistant",
    file_bytes: bytes | None = None,
    filename: str = "",
    override_key: str = "",
) -> dict[str, Any]:
    """Run Gemini AI assistant, smart tool router, or GST invoice parser."""
    api_key = resolve_gemini_key(override_key)
    user_text = (prompt or "").strip()
    if not user_text and not file_bytes:
        raise ValueError("Please enter a prompt or attach a file for AI.")

    parts: list[dict[str, Any]] = []
    if file_bytes:
        parts.extend(extract_document_parts(file_bytes, filename))
    parts.append({"text": user_text or "Analyze this document and summarize key details cleanly."})

    if mode == "parse_invoice":
        sys_prompt = (
            "You are a precise GST billing data extractor for FileCraft. "
            "Extract invoice/order details from the user's text or attached image/PDF into STRICT JSON with keys:\n"
            "{\n"
            '  "invoice_no": "string (empty if not mentioned)",\n'
            '  "from_name": "string",\n'
            '  "from_gstin": "string",\n'
            '  "from_address": "string",\n'
            '  "to_name": "string",\n'
            '  "to_gstin": "string",\n'
            '  "to_address": "string",\n'
            '  "tax_percent": number (default 18),\n'
            '  "discount_percent": number (default 0),\n'
            '  "amount_paid": number (default 0),\n'
            '  "notes": "string",\n'
            '  "items": [{"desc": "string", "qty": number, "rate": number, "gst_percent": number}]\n'
            "}\n"
            "Allowed standard GST slabs are 0, 3, 5, 18, 40 or any exact rate stated. Never invent personal data; leave missing fields empty string."
        )
        raw = _call_gemini(sys_prompt, parts, api_key, json_mode=True)
        parsed = _parse_json_safe(raw)
        return {"mode": "parse_invoice", "invoice_data": parsed, "reply": "Extracted GST bill fields from your input."}

    if mode == "route_tool":
        sys_prompt = (
            "You are the smart tool router for FileCraft. Match the user's request (in English or Hinglish) to the best FileCraft tool.\n"
            f"{TOOL_CATALOG_SUMMARY}\n\n"
            "Return STRICT JSON:\n"
            '{"tool_id": "one-of-the-ids-above", "reason": "short 1-line explanation", "suggested_prompt": "optional follow-up"}\n'
            "If the user wants to write/draft/summarize/analyze/edit a document from scratch, set tool_id to \"ai-studio\"."
        )
        raw = _call_gemini(sys_prompt, parts, api_key, json_mode=True)
        parsed = _parse_json_safe(raw)
        return {
            "mode": "route_tool",
            "suggested_tool": parsed.get("tool_id") or "ai-studio",
            "reply": parsed.get("reason") or "",
        }

    # Default "assistant": full document writer / analyzer / editor + optional tool recommendation
    sys_prompt = (
        "You are FileCraft AI, a helpful, concise document & productivity assistant built into FileCraft.\n"
        "You can:\n"
        "1. Draft clean documents (letters, resumes, GST notices, agreements, reports, summaries) using Markdown headings (#, ##, ###), bullet points, and clear formatting so users can export them directly to PDF or Word (.docx).\n"
        "2. Read, summarize, translate (English/Hindi/Hinglish), proofread, or extract structured tables/numbers from attached PDFs, Word docs, Excel sheets, or images.\n"
        "3. When appropriate, suggest which FileCraft tool helps next.\n\n"
        f"{TOOL_CATALOG_SUMMARY}\n\n"
        "Return STRICT JSON with keys:\n"
        "{\n"
        '  "title": "short document title (e.g. Leave Application or Invoice Summary)",\n'
        '  "content": "full Markdown response / generated document ready to read or export",\n'
        '  "suggested_tool": "optional matching tool id from the list above or empty string"\n'
        "}"
    )
    raw = _call_gemini(sys_prompt, parts, api_key, json_mode=True)
    try:
        parsed = _parse_json_safe(raw)
        return {
            "mode": "assistant",
            "doc_title": parsed.get("title") or "AI Document",
            "reply": parsed.get("content") or raw,
            "suggested_tool": parsed.get("suggested_tool") or "",
        }
    except Exception:
        return {
            "mode": "assistant",
            "doc_title": "AI Document",
            "reply": raw,
            "suggested_tool": "",
        }


def ai_export_document(content: str, title: str = "AI_Document", fmt: str = "pdf") -> tuple[bytes, str, str]:
    """Export AI-generated Markdown/text into clean PDF, DOCX, or TXT."""
    text = (content or "").strip()
    if not text:
        raise ValueError("Nothing to export yet. Ask AI to generate or edit a document first.")

    safe_title = re.sub(r"[^A-Za-z0-9_-]+", "_", (title or "AI_Document").strip()).strip("_") or "AI_Document"
    fmt_clean = (fmt or "pdf").lower().strip()

    if fmt_clean == "txt":
        return text.encode("utf-8"), f"{safe_title}.txt", "text/plain"

    if fmt_clean == "docx":
        doc = DocxDocument()
        for line in text.splitlines():
            s = line.strip()
            if not s:
                continue
            if s.startswith("# "):
                doc.add_heading(s[2:].strip(), level=1)
            elif s.startswith("## "):
                doc.add_heading(s[3:].strip(), level=2)
            elif s.startswith("### "):
                doc.add_heading(s[4:].strip(), level=3)
            elif s.startswith(("- ", "* ")):
                doc.add_paragraph(s[2:].strip(), style="List Bullet")
            else:
                doc.add_paragraph(s.replace("**", ""))
        buf = io.BytesIO()
        doc.save(buf)
        return (
            buf.getvalue(),
            f"{safe_title}.docx",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

    # PDF export using existing word_to_pdf Markdown renderer
    pdf_bytes, _ = word_to_pdf(text.encode("utf-8"), f"{safe_title}.md", page_size="A4")
    return pdf_bytes, f"{safe_title}.pdf", "application/pdf"
