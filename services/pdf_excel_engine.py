from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass
from typing import Any

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
import pdfplumber
import pymupdf as fitz


_NUM_RE = re.compile(r"^-?\d{1,3}(?:,\d{2,3})*(?:\.\d+)?$|^-?\d+\.\d+$")
_INDIAN_NUM_RE = re.compile(r"^-?\d{1,2}(?:,\d{2})+,\d{3}(?:\.\d+)?$")
_HEADER_KEYWORDS = {
    "date", "particulars", "description", "details", "narration", "vch", "voucher",
    "type", "no", "no.", "debit", "credit", "amount", "balance", "qty", "rate",
    "price", "total", "sr", "sl", "item", "account", "ref", "dr", "cr", "tax", "gst",
}


@dataclass
class WordToken:
    x0: float
    y0: float
    x1: float
    y1: float
    text: str
    bold: bool = False
    size: float = 10.0

    @property
    def yc(self) -> float:
        return (self.y0 + self.y1) / 2.0

    @property
    def xc(self) -> float:
        return (self.x0 + self.x1) / 2.0


@dataclass
class PhraseToken:
    x0: float
    y0: float
    x1: float
    y1: float
    text: str
    bold: bool = False
    size: float = 10.0

    @property
    def xc(self) -> float:
        return (self.x0 + self.x1) / 2.0


def _extract_words_with_style(page: fitz.Page) -> list[WordToken]:
    """Extract intact words using PyMuPDF and attach bold/font-size metadata from spans."""
    raw_words = page.get_text("words")  # (x0, y0, x1, y1, word, block, line, word_no)
    span_boxes: list[tuple[float, float, float, float, bool, float]] = []

    p_dict = page.get_text("dict")
    for block in p_dict.get("blocks", []):
        if block.get("type") != 0:
            continue
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                txt = span.get("text", "")
                if not txt.strip():
                    continue
                bbox = span.get("bbox", (0, 0, 0, 0))
                flags = int(span.get("flags", 0))
                font_name = (span.get("font") or "").lower()
                is_bold = bool(flags & 16) or ("bold" in font_name) or ("black" in font_name)
                size = float(span.get("size", 10.0))
                span_boxes.append((bbox[0], bbox[1], bbox[2], bbox[3], is_bold, size))

    tokens: list[WordToken] = []
    for w in raw_words:
        x0, y0, x1, y1, text = float(w[0]), float(w[1]), float(w[2]), float(w[3]), str(w[4])
        if not text.strip():
            continue
        yc = (y0 + y1) / 2.0
        xc = (x0 + x1) / 2.0
        is_bold = False
        size = 10.0
        for sx0, sy0, sx1, sy1, sb, ss in span_boxes:
            if sy0 - 1.5 <= yc <= sy1 + 1.5 and sx0 - 1.5 <= xc <= sx1 + 1.5:
                is_bold = sb
                size = ss
                break
        tokens.append(WordToken(x0=x0, y0=y0, x1=x1, y1=y1, text=text, bold=is_bold, size=size))

    return tokens


def _extract_horizontal_rules(page: fitz.Page) -> list[tuple[float, float, float]]:
    """Return sorted horizontal lines (y, x0, x1) spanning significant width on the page."""
    pw = page.rect.width or 595.0
    rules: list[tuple[float, float, float]] = []
    for drawing in page.get_drawings():
        for item in drawing.get("items", []):
            kind = item[0]
            if kind == "l":
                p1, p2 = item[1], item[2]
                if abs(p1.y - p2.y) <= 1.5 and abs(p2.x - p1.x) >= pw * 0.12:
                    rules.append(((p1.y + p2.y) / 2.0, min(p1.x, p2.x), max(p1.x, p2.x)))
            elif kind == "re":
                rect = item[1]
                if rect.height <= 2.2 and rect.width >= pw * 0.12:
                    rules.append(((rect.y0 + rect.y1) / 2.0, rect.x0, rect.x1))

    # Deduplicate near-identical horizontal lines (keep note of double-rules by 2pt spacing)
    rules.sort(key=lambda r: (r[0], r[1]))
    merged: list[tuple[float, float, float]] = []
    for y, x0, x1 in rules:
        if merged and abs(merged[-1][0] - y) <= 1.2 and abs(merged[-1][1] - x0) <= 10:
            py, px0, px1 = merged[-1]
            merged[-1] = (py, min(px0, x0), max(px1, x1))
        else:
            merged.append((y, x0, x1))
    return merged


def _group_words_into_lines(words: list[WordToken]) -> list[tuple[float, list[WordToken]]]:
    """Cluster words by Y-center into visual horizontal lines."""
    if not words:
        return []
    ordered = sorted(words, key=lambda w: (w.yc, w.x0))
    lines: list[tuple[float, list[WordToken]]] = []
    for w in ordered:
        if not lines or abs(w.yc - lines[-1][0]) > 3.6:
            lines.append((w.yc, [w]))
        else:
            prev_y, grp = lines[-1]
            grp.append(w)
            avg_y = sum(t.yc for t in grp) / len(grp)
            lines[-1] = (avg_y, grp)

    for idx, (yc, grp) in enumerate(lines):
        grp.sort(key=lambda t: t.x0)
        lines[idx] = (yc, grp)
    return lines


def _words_to_phrases(words: list[WordToken], max_gap: float = 5.5) -> list[PhraseToken]:
    """Merge adjacent words within the same column into intact phrases without crossing column gaps."""
    if not words:
        return []
    phrases: list[PhraseToken] = []
    cur = words[0]
    cur_text = cur.text
    cur_x0, cur_y0, cur_x1, cur_y1 = cur.x0, cur.y0, cur.x1, cur.y1
    cur_bold = cur.bold
    cur_size = cur.size

    for nxt in words[1:]:
        gap = nxt.x0 - cur_x1
        # Keep Cr/Dr separate if gap is slightly noticeable, or merge normal word spaces
        short_marker = nxt.text in ("Cr", "Dr") or cur_text in ("Cr", "Dr")
        effective_gap = 3.8 if short_marker else max(max_gap, cur_size * 0.62)
        if gap <= effective_gap:
            cur_text = f"{cur_text} {nxt.text}"
            cur_x1 = max(cur_x1, nxt.x1)
            cur_y0 = min(cur_y0, nxt.y0)
            cur_y1 = max(cur_y1, nxt.y1)
            cur_bold = cur_bold and nxt.bold
            cur_size = max(cur_size, nxt.size)
        else:
            phrases.append(PhraseToken(cur_x0, cur_y0, cur_x1, cur_y1, cur_text, cur_bold, cur_size))
            cur_text = nxt.text
            cur_x0, cur_y0, cur_x1, cur_y1 = nxt.x0, nxt.y0, nxt.x1, nxt.y1
            cur_bold = nxt.bold
            cur_size = nxt.size

    phrases.append(PhraseToken(cur_x0, cur_y0, cur_x1, cur_y1, cur_text, cur_bold, cur_size))
    return phrases


def _detect_header_line_index(
    lines: list[tuple[float, list[WordToken]]],
    rules: list[tuple[float, float, float]],
) -> int | None:
    """Find the table column-header row index using horizontal rules and header keywords."""
    pw_rules = [r for r in rules if (r[2] - r[1]) > 200]
    if len(pw_rules) >= 2:
        # Look for a line sandwiched between two full-width horizontal rules near the top half
        for r_i in range(len(pw_rules) - 1):
            y_top = pw_rules[r_i][0]
            y_bot = pw_rules[r_i + 1][0]
            if 10.0 <= (y_bot - y_top) <= 32.0:
                candidates = [
                    idx for idx, (yc, _) in enumerate(lines)
                    if y_top - 1.5 <= yc <= y_bot + 1.5
                ]
                if len(candidates) == 1:
                    return candidates[0]

    # Fallback: keyword-density scoring across lines in top 60% of page
    best_idx: int | None = None
    best_score = 0
    for idx, (_, grp) in enumerate(lines[: max(1, int(len(lines) * 0.65))]):
        phrases = _words_to_phrases(grp)
        if len(phrases) < 3:
            continue
        words_lower = {w.text.lower().strip(":") for w in grp}
        hits = len(words_lower & _HEADER_KEYWORDS)
        if hits >= 2 and hits > best_score:
            best_score = hits
            best_idx = idx
    return best_idx


def _infer_column_intervals(
    table_lines: list[tuple[float, list[PhraseToken]]],
    header_phrases: list[PhraseToken] | None,
    page_width: float,
) -> list[tuple[float, float]]:
    """Compute non-overlapping X-intervals for table columns using 1D occupancy gutters."""
    width_bins = int(page_width) + 20
    occ = [0] * width_bins

    for _, phrases in table_lines:
        for ph in phrases:
            # Inset slightly by 0.8pt so tight adjacent tokens still leave a 1-2pt gutter
            a = max(0, int(round(ph.x0 + 0.8)))
            b = min(width_bins - 1, int(round(ph.x1 - 0.8)))
            if b < a:
                b = a
            for x in range(a, b + 1):
                occ[x] += 1

    # Extract contiguous non-zero intervals
    intervals: list[tuple[float, float]] = []
    in_seg = False
    start = 0
    for x, val in enumerate(occ):
        if val > 0 and not in_seg:
            in_seg = True
            start = x
        elif val == 0 and in_seg:
            in_seg = False
            intervals.append((float(start), float(x - 1)))
    if in_seg:
        intervals.append((float(start), float(width_bins - 1)))

    # Merge intervals separated by tiny sub-2pt gaps unless header phrases separate them
    header_centers = [ph.xc for ph in (header_phrases or [])]
    merged: list[tuple[float, float]] = []
    for iv in intervals:
        if not merged:
            merged.append(iv)
            continue
        prev = merged[-1]
        gap = iv[0] - prev[1]
        # Keep separate if gap >= 3pt, or if separate header tokens fall on each side
        has_hdr_split = any(prev[1] - 4 <= hc <= iv[0] + 4 for hc in header_centers)
        if gap >= 3.0 or has_hdr_split:
            merged.append(iv)
        else:
            merged[-1] = (prev[0], iv[1])

    # Split any wide interval if two distinct header tokens lie inside it
    if header_phrases:
        refined: list[tuple[float, float]] = []
        for iv_l, iv_r in merged:
            inside_hdrs = [ph for ph in header_phrases if iv_l - 4 <= ph.xc <= iv_r + 4]
            if len(inside_hdrs) <= 1:
                refined.append((iv_l, iv_r))
            else:
                inside_hdrs.sort(key=lambda h: h.x0)
                cur_l = iv_l
                for i in range(len(inside_hdrs) - 1):
                    mid = (inside_hdrs[i].x1 + inside_hdrs[i + 1].x0) / 2.0
                    refined.append((cur_l, mid - 0.5))
                    cur_l = mid + 0.5
                refined.append((cur_l, iv_r))
        merged = refined

    return merged or [(0.0, page_width)]


def _assign_phrase_to_col(ph: PhraseToken, col_intervals: list[tuple[float, float]]) -> int:
    """Assign a phrase token to the column with maximum horizontal overlap or nearest interval."""
    best_idx = 0
    best_overlap = -1.0
    for idx, (c0, c1) in enumerate(col_intervals):
        overlap = min(ph.x1, c1) - max(ph.x0, c0)
        if overlap > best_overlap:
            best_overlap = overlap
            best_idx = idx
    if best_overlap > 0:
        return best_idx

    # Nearest distance fallback
    best_dist = float("inf")
    for idx, (c0, c1) in enumerate(col_intervals):
        dist = 0.0 if c0 <= ph.xc <= c1 else min(abs(ph.xc - c0), abs(ph.xc - c1))
        if dist < best_dist:
            best_dist = dist
            best_idx = idx
    return best_idx


def _parse_number(val: str) -> tuple[float | int | str, str | None]:
    """Parse numeric currency strings cleanly while preserving long IDs and voucher numbers."""
    s = val.strip()
    if not s:
        return "", None
    # Do not convert long account/reference numbers without decimals (e.g. -2306232849481712)
    if "." not in s and "," not in s:
        return s, None
    if _NUM_RE.match(s):
        cleaned = s.replace(",", "")
        try:
            num = float(cleaned)
            if _INDIAN_NUM_RE.match(s):
                return num, "[>=10000000]##\\,##\\,##\\,##0.00;[>=100000]##\\,##\\,##0.00;#,##0.00"
            if "." in cleaned:
                return num, "#,##0.00"
            return int(num), "#,##0"
        except ValueError:
            return s, None
    return s, None


def _is_continuation_row(
    prev_cells: list[str],
    cur_cells: list[str],
    y_gap: float,
    median_gap: float,
    has_rule_between: bool,
    desc_col_idx: int,
) -> bool:
    """Detect wrapped multi-line description rows (like bank account numbers under Particulars)."""
    if has_rule_between or y_gap > max(16.0, median_gap * 1.65):
        return False
    non_empty = [i for i, v in enumerate(cur_cells) if v.strip()]
    if len(non_empty) != 1:
        return False
    only_idx = non_empty[0]
    if only_idx != desc_col_idx:
        return False
    if not prev_cells[desc_col_idx].strip():
        return False
    # Never merge summary/total labels
    txt_low = cur_cells[only_idx].strip().lower()
    if any(k in txt_low for k in ("carried over", "brought forward", "closing balance", "opening balance", "total")):
        return False
    return True


def _extract_page_layout(
    page: fitz.Page,
    shared_col_intervals: list[tuple[float, float]] | None = None,
) -> dict[str, Any]:
    """Extract banner lines, table header, aligned table rows, and footer from a PDF page."""
    words = _extract_words_with_style(page)
    rules = _extract_horizontal_rules(page)
    lines = _group_words_into_lines(words)
    pw = page.rect.width or 595.0

    if not lines:
        return {"banner": [], "header": [], "rows": [], "footer": [], "col_intervals": []}

    hdr_idx = _detect_header_line_index(lines, rules)
    if hdr_idx is None:
        hdr_idx = 0

    banner_lines = lines[:hdr_idx]
    body_and_footer = lines[hdr_idx:]

    # Detect bottom footer line (e.g. 'continued ...' below the bottom-most full rule)
    footer_lines: list[tuple[float, list[WordToken]]] = []
    if rules and len(body_and_footer) > 2:
        last_rule_y = max(r[0] for r in rules)
        while body_and_footer and body_and_footer[-1][0] > last_rule_y + 2.0:
            footer_lines.insert(0, body_and_footer.pop())

    phrase_lines: list[tuple[float, list[PhraseToken]]] = [
        (yc, _words_to_phrases(grp)) for yc, grp in body_and_footer
    ]

    header_phrases = phrase_lines[0][1] if phrase_lines else []
    col_intervals = shared_col_intervals or _infer_column_intervals(phrase_lines, header_phrases, pw)
    num_cols = len(col_intervals)

    # Identify description column ("Particulars" / "Description" or widest non-numeric col)
    desc_col_idx = 0
    best_desc_score = -1
    for c_i in range(num_cols):
        hdr_txt = " ".join(
            ph.text.lower() for ph in header_phrases if _assign_phrase_to_col(ph, col_intervals) == c_i
        )
        if any(k in hdr_txt for k in ("particular", "description", "detail", "narration", "item")):
            desc_col_idx = c_i
            break
        col_w = col_intervals[c_i][1] - col_intervals[c_i][0]
        if col_w > best_desc_score:
            best_desc_score = col_w
            desc_col_idx = c_i

    # Build aligned rows
    aligned_rows: list[dict[str, Any]] = []
    y_gaps = [
        phrase_lines[i][0] - phrase_lines[i - 1][0]
        for i in range(1, len(phrase_lines))
        if 4.0 <= (phrase_lines[i][0] - phrase_lines[i - 1][0]) <= 24.0
    ]
    median_gap = sorted(y_gaps)[len(y_gaps) // 2] if y_gaps else 12.0

    for line_pos, (yc, phrases) in enumerate(phrase_lines):
        cells = [""] * num_cols
        row_bold = all(ph.bold for ph in phrases) if phrases else False
        for ph in phrases:
            c_idx = _assign_phrase_to_col(ph, col_intervals)
            cells[c_idx] = f"{cells[c_idx]} {ph.text}".strip() if cells[c_idx] else ph.text

        if line_pos == 0:
            aligned_rows.append({"cells": cells, "bold": True, "is_header": True, "y": yc, "top_rule": False, "bottom_rule": True})
            continue

        prev = aligned_rows[-1]
        has_rule_between = any(prev["y"] < ry < yc for ry, _, _ in rules)
        if not prev.get("is_header") and _is_continuation_row(
            prev["cells"], cells, yc - prev["y"], median_gap, has_rule_between, desc_col_idx
        ):
            prev["cells"][desc_col_idx] = f"{prev['cells'][desc_col_idx]}\n{cells[desc_col_idx]}"
            prev["y"] = yc
        else:
            has_top = any(prev["y"] < ry < yc for ry, _, _ in rules)
            aligned_rows.append({
                "cells": cells,
                "bold": row_bold,
                "is_header": False,
                "y": yc,
                "top_rule": has_top,
                "bottom_rule": False,
            })

    # Mark bottom rule on last rows if a rule exists right below them
    for row in aligned_rows:
        if any(row["y"] < ry <= row["y"] + 12.0 for ry, _, _ in rules):
            row["bottom_rule"] = True

    banner_out: list[dict[str, Any]] = []
    for yc, grp in banner_lines:
        phrases = _words_to_phrases(grp, max_gap=7.5)
        if not phrases:
            continue
        is_bold = any(ph.bold for ph in phrases)
        max_sz = max(ph.size for ph in phrases)
        # Single centered or single-block line vs multi-column banner line
        if len(phrases) == 1:
            ph = phrases[0]
            is_centered = abs(ph.xc - pw / 2.0) < pw * 0.14
            banner_out.append({
                "mode": "merged",
                "text": ph.text,
                "bold": is_bold,
                "size": max_sz,
                "align": "center" if is_centered else "left",
            })
        else:
            row_cells = [""] * num_cols
            for ph in phrases:
                c_idx = _assign_phrase_to_col(ph, col_intervals)
                row_cells[c_idx] = f"{row_cells[c_idx]} {ph.text}".strip() if row_cells[c_idx] else ph.text
            banner_out.append({
                "mode": "columns",
                "cells": row_cells,
                "bold": is_bold,
                "size": max_sz,
            })

    footer_out = [" ".join(w.text for w in grp) for _, grp in footer_lines]

    return {
        "banner": banner_out,
        "header": aligned_rows[0]["cells"] if aligned_rows else [],
        "rows": aligned_rows,
        "footer": footer_out,
        "col_intervals": col_intervals,
    }


def _page_has_full_grid(pdf_bytes: bytes, page_index: int) -> list[list[list[str]]] | None:
    """Check if pdfplumber detects true vertical+horizontal bordered grid tables."""
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        if page_index >= len(pdf.pages):
            return None
        p = pdf.pages[page_index]
        # Strict line-based finder only (never splits words on whitespace!)
        tables = p.extract_tables(table_settings={"vertical_strategy": "lines", "horizontal_strategy": "lines"}) or []
        valid = []
        for tbl in tables:
            cleaned = [
                [(c or "").replace("\r\n", "\n").strip() for c in r]
                for r in tbl
                if r and any((c or "").strip() for c in r)
            ]
            if len(cleaned) >= 2 and max((len(r) for r in cleaned), default=0) >= 2:
                valid.append(cleaned)
        return valid or None


def convert_pdf_to_excel(
    pdf_bytes: bytes,
    output_format: str = "xlsx",
    layout: str = "combined",
    page_indices: list[int] | None = None,
) -> tuple[bytes, dict[str, Any]]:
    """Convert PDF pages to layout-faithful XLSX or CSV."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    try:
        total_pages = doc.page_count
        selected = page_indices if page_indices is not None else list(range(total_pages))

        # Extract Page 1 layout first to establish shared column intervals for multi-page alignment
        pages_data: list[tuple[int, dict[str, Any]]] = []
        shared_cols: list[tuple[float, float]] | None = None

        for idx in selected:
            page = doc[idx]
            # First see if page has a true full-grid bordered table (e.g. Excel->PDF or bordered forms)
            grid_tables = _page_has_full_grid(pdf_bytes, idx)
            if grid_tables and len(grid_tables) == 1 and layout != "per_page":
                tbl = grid_tables[0]
                rows_struct = []
                for r_i, r in enumerate(tbl):
                    rows_struct.append({
                        "cells": r,
                        "bold": r_i == 0,
                        "is_header": r_i == 0,
                        "top_rule": r_i == 0,
                        "bottom_rule": r_i == 0 or r_i == len(tbl) - 1,
                    })
                pdata = {
                    "banner": [],
                    "header": tbl[0],
                    "rows": rows_struct,
                    "footer": [],
                    "col_intervals": [(0.0, float(i + 1) * 80.0) for i in range(len(tbl[0]))],
                }
                pages_data.append((idx + 1, pdata))
                continue

            pdata = _extract_page_layout(page, shared_col_intervals=shared_cols)
            if shared_cols is None and len(pdata["col_intervals"]) >= 2:
                shared_cols = pdata["col_intervals"]
            pages_data.append((idx + 1, pdata))
    finally:
        doc.close()

    if not any(pdata["rows"] or pdata["banner"] for _, pdata in pages_data):
        raise ValueError("No extractable text or tables found in the selected PDF pages.")

    if output_format.lower() == "csv":
        buf = io.StringIO()
        writer = csv.writer(buf)
        for p_idx, (pg_num, pdata) in enumerate(pages_data):
            if p_idx > 0:
                writer.writerow([])
            for b in pdata["banner"]:
                if b["mode"] == "merged":
                    writer.writerow([b["text"]])
                else:
                    writer.writerow(b["cells"])
            for r in pdata["rows"]:
                writer.writerow(r["cells"])
            for f in pdata["footer"]:
                writer.writerow([f])
        return buf.getvalue().encode("utf-8-sig"), {
            "total_pages": total_pages,
            "pages_processed": len(selected),
            "tables_extracted": len(pages_data),
            "format": "CSV",
        }

    wb = openpyxl.Workbook()
    default_ws = wb.active

    thin_side = Side(style="thin", color="334155")
    med_side = Side(style="medium", color="0F172A")
    header_fill = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")

    def write_page_to_sheet(
        ws: openpyxl.worksheet.worksheet.Worksheet,
        pdata: dict[str, Any],
        start_row: int,
        is_continuation_page: bool = False,
    ) -> int:
        num_cols = max(
            len(pdata["header"]),
            max((len(r["cells"]) for r in pdata["rows"]), default=1),
            1,
        )
        r_cursor = start_row

        # Banner block above table
        if not is_continuation_page:
            for b in pdata["banner"]:
                if b["mode"] == "merged":
                    cell = ws.cell(row=r_cursor, column=1, value=b["text"])
                    sz = min(14, max(10, round(b["size"])))
                    cell.font = Font(name="Arial", size=sz, bold=b["bold"], color="0F172A")
                    cell.alignment = Alignment(horizontal=b["align"], vertical="center", wrap_text=True)
                    if num_cols > 1:
                        ws.merge_cells(start_row=r_cursor, start_column=1, end_row=r_cursor, end_column=num_cols)
                    r_cursor += 1
                else:
                    for c_i, val in enumerate(b["cells"][:num_cols], start=1):
                        if val:
                            cell = ws.cell(row=r_cursor, column=c_i, value=val)
                            cell.font = Font(name="Arial", size=10, bold=b["bold"], color="0F172A")
                            cell.alignment = Alignment(horizontal="left", vertical="center")
                    r_cursor += 1
            if pdata["banner"]:
                r_cursor += 1
        else:
            # Show subtle page separator banner for Page 2+
            for b in pdata["banner"]:
                if b["mode"] == "columns":
                    for c_i, val in enumerate(b["cells"][:num_cols], start=1):
                        if val:
                            cell = ws.cell(row=r_cursor, column=c_i, value=val)
                            cell.font = Font(name="Arial", size=9.5, bold=b["bold"], color="334155")
                    r_cursor += 1

        # Table rows
        for row_idx_in_page, r_obj in enumerate(pdata["rows"]):
            # Skip duplicate table header on Page 2+ in combined mode if it matches Page 1 header
            if is_continuation_page and r_obj.get("is_header"):
                continue

            cells = r_obj["cells"]
            is_hdr = bool(r_obj.get("is_header"))
            is_bold = bool(r_obj.get("bold")) or is_hdr

            max_lines = 1
            for c_i in range(num_cols):
                raw_val = cells[c_i] if c_i < len(cells) else ""
                max_lines = max(max_lines, raw_val.count("\n") + 1)

                cell = ws.cell(row=r_cursor, column=c_i + 1)
                if is_hdr:
                    cell.value = raw_val
                    cell.fill = header_fill
                    cell.font = Font(name="Arial", size=10, bold=True, color="0F172A")
                    cell.alignment = Alignment(horizontal="center" if c_i >= num_cols - 2 else "left", vertical="center", wrap_text=True)
                else:
                    parsed_val, num_fmt = _parse_number(raw_val)
                    cell.value = parsed_val
                    if num_fmt:
                        cell.number_format = num_fmt
                        cell.alignment = Alignment(horizontal="right", vertical="top")
                    else:
                        is_right_col = c_i >= num_cols - 3 and raw_val.isdigit() and len(raw_val) <= 6
                        cell.alignment = Alignment(
                            horizontal="right" if is_right_col else "left",
                            vertical="top",
                            wrap_text=True,
                        )
                    cell.font = Font(name="Arial", size=10, bold=is_bold, color="0F172A")

                top_b = med_side if is_hdr else (thin_side if r_obj.get("top_rule") else None)
                bot_b = med_side if is_hdr else (thin_side if r_obj.get("bottom_rule") else None)
                if top_b or bot_b:
                    cell.border = Border(top=top_b, bottom=bot_b)

            if max_lines > 1:
                ws.row_dimensions[r_cursor].height = max_lines * 14.5
            r_cursor += 1

        # Footer text (e.g. 'continued ...')
        for f_txt in pdata["footer"]:
            cell = ws.cell(row=r_cursor, column=num_cols, value=f_txt)
            cell.font = Font(name="Arial", size=9, italic=True, color="475569")
            cell.alignment = Alignment(horizontal="right", vertical="center")
            r_cursor += 1

        return r_cursor

    def autofit_sheet(ws: openpyxl.worksheet.worksheet.Worksheet) -> None:
        ws.views.sheetView[0].showGridLines = True
        max_col = ws.max_column or 1
        max_row = ws.max_row or 1
        merged_coords = {
            (cell.row, cell.column)
            for rng in ws.merged_cells.ranges
            for m_row in ws[rng.coord]
            for cell in m_row
        } if ws.merged_cells.ranges else set()

        for c_idx in range(1, max_col + 1):
            max_len = 8
            for r_idx in range(1, min(max_row, 500) + 1):
                if (r_idx, c_idx) in merged_coords:
                    continue
                val = ws.cell(row=r_idx, column=c_idx).value
                if val is not None:
                    if isinstance(val, (int, float)):
                        s = f"{val:,.2f}"
                    else:
                        s = str(val)
                    longest = max((len(line) for line in s.split("\n")), default=0)
                    max_len = max(max_len, longest + 3)
            ws.column_dimensions[get_column_letter(c_idx)].width = min(max_len, 42)

    if layout in ("per_page", "per_table") and len(pages_data) > 1:
        wb.remove(default_ws)
        for pg_num, pdata in pages_data:
            ws = wb.create_sheet(title=f"Page_{pg_num}"[:31])
            write_page_to_sheet(ws, pdata, start_row=1, is_continuation_page=False)
            autofit_sheet(ws)
    else:
        ws = default_ws
        ws.title = "Ledger_Data" if len(pages_data) > 1 else "Page_1"
        cursor = 1
        for p_idx, (pg_num, pdata) in enumerate(pages_data):
            if p_idx > 0:
                cursor += 1
            cursor = write_page_to_sheet(ws, pdata, start_row=cursor, is_continuation_page=(p_idx > 0))
        autofit_sheet(ws)

    out_buf = io.BytesIO()
    wb.save(out_buf)
    return out_buf.getvalue(), {
        "total_pages": total_pages,
        "pages_processed": len(selected),
        "tables_extracted": len(pages_data),
        "sheets": len(wb.sheetnames),
        "format": "XLSX",
    }
