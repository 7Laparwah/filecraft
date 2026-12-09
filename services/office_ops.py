from __future__ import annotations

import csv
import io
from typing import Any
from xml.sax.saxutils import escape

import openpyxl
from docx import Document as DocxDocument
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table as DocxTable
from docx.text.paragraph import Paragraph as DocxParagraph
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, LETTER, landscape, portrait
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def _format_cell_value(val: Any) -> str:
    if val is None:
        return ""
    if isinstance(val, float):
        if val.is_integer():
            return str(int(val))
        return f"{val:.4f}".rstrip("0").rstrip(".")
    return str(val).strip()


def _read_spreadsheet_sheets(file_bytes: bytes, filename: str) -> list[tuple[str, list[list[str]]]]:
    lower = filename.lower()
    if lower.endswith(".xls"):
        raise ValueError("Legacy .xls files are not supported directly. Please save as .xlsx or .csv and try again.")
    if lower.endswith(".csv"):
        text = file_bytes.decode("utf-8-sig", errors="replace")
        reader = csv.reader(io.StringIO(text))
        rows = [[_format_cell_value(c) for c in row] for row in reader]
        rows = [r for r in rows if any(c != "" for c in r)]
        return [("CSV Data", rows)]

    try:
        wb = openpyxl.load_workbook(io.BytesIO(file_bytes), data_only=True)
    except Exception as exc:
        raise ValueError("Could not read this spreadsheet. Please upload a valid .xlsx, .xlsm, or .csv file.") from exc
    sheets: list[tuple[str, list[list[str]]]] = []
    for name in wb.sheetnames:
        ws = wb[name]
        rows: list[list[str]] = []
        for row in ws.iter_rows(values_only=True):
            formatted = [_format_cell_value(c) for c in row]
            if any(c != "" for c in formatted):
                rows.append(formatted)
        if rows:
            sheets.append((name, rows))
    return sheets


def excel_to_pdf(
    file_bytes: bytes,
    filename: str,
    page_size: str = "A4",
    orientation: str = "auto",
) -> tuple[bytes, dict[str, Any]]:
    """Convert XLSX or CSV into a cleanly formatted, paginated PDF."""
    sheets = _read_spreadsheet_sheets(file_bytes, filename)
    if not sheets:
        raise ValueError("The uploaded spreadsheet appears to be empty.")

    base_size = LETTER if page_size.upper() == "LETTER" else A4
    max_cols_overall = max(max((len(r) for r in rows), default=1) for _, rows in sheets)

    if orientation == "landscape":
        pagesize = landscape(base_size)
        used_orientation = "Landscape"
    elif orientation == "portrait":
        pagesize = portrait(base_size)
        used_orientation = "Portrait"
    else:
        if max_cols_overall >= 6:
            pagesize = landscape(base_size)
            used_orientation = "Landscape (Auto)"
        else:
            pagesize = portrait(base_size)
            used_orientation = "Portrait (Auto)"

    margin = 14 * mm
    avail_width = pagesize[0] - (2 * margin)

    out_buf = io.BytesIO()
    doc = SimpleDocTemplate(
        out_buf,
        pagesize=pagesize,
        leftMargin=margin,
        rightMargin=margin,
        topMargin=margin,
        bottomMargin=margin,
        title=filename,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "SheetTitle",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=6,
    )

    story: list[Any] = []
    total_rows = 0

    for s_idx, (sheet_name, raw_rows) in enumerate(sheets):
        if s_idx > 0:
            story.append(PageBreak())

        num_cols = max((len(r) for r in raw_rows), default=1)
        # Trim trailing empty columns
        last_non_empty = 0
        for r in raw_rows:
            for c_i, val in enumerate(r):
                if val:
                    last_non_empty = max(last_non_empty, c_i)
        num_cols = max(1, min(num_cols, last_non_empty + 1))

        normalized_rows = [
            (r + [""] * num_cols)[:num_cols]
            for r in raw_rows
        ]
        total_rows += len(normalized_rows)

        story.append(Paragraph(escape(sheet_name), title_style))

        font_size = 9 if num_cols <= 6 else (8 if num_cols <= 10 else 7)
        cell_style = ParagraphStyle(
            f"Cell_{s_idx}",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=font_size,
            leading=font_size + 2.5,
            textColor=colors.HexColor("#0F172A"),
            wordWrap="CJK",
        )
        hdr_style = ParagraphStyle(
            f"Hdr_{s_idx}",
            parent=cell_style,
            fontName="Helvetica-Bold",
            textColor=colors.white,
        )

        # Estimate proportional column widths
        col_weights = []
        for c_i in range(num_cols):
            max_ch = max(
                (len(row[c_i]) for row in normalized_rows[:120]),
                default=4,
            )
            col_weights.append(max(4, min(max_ch, 34)))
        weight_sum = sum(col_weights) or 1
        col_widths = [(w / weight_sum) * avail_width for w in col_weights]

        table_data = []
        for r_i, row in enumerate(normalized_rows):
            st = hdr_style if r_i == 0 else cell_style
            table_data.append([
                Paragraph(escape(c).replace("\n", "<br/>") or "&nbsp;", st)
                for c in row
            ])

        tbl = Table(table_data, colWidths=col_widths, repeatRows=1)
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(tbl)
        story.append(Spacer(1, 8))

    doc.build(story)
    return out_buf.getvalue(), {
        "sheets_converted": len(sheets),
        "total_rows": total_rows,
        "max_columns": max_cols_overall,
        "orientation": used_orientation,
        "page_size": page_size.upper(),
    }


def _paragraph_to_markup(para: DocxParagraph) -> str:
    if not para.runs:
        return escape(para.text or "")
    parts: list[str] = []
    for run in para.runs:
        txt = escape(run.text or "").replace("\n", "<br/>")
        if not txt:
            continue
        if run.bold:
            txt = f"<b>{txt}</b>"
        if run.italic:
            txt = f"<i>{txt}</i>"
        parts.append(txt)
    return "".join(parts)


def word_to_pdf(
    file_bytes: bytes,
    filename: str,
    page_size: str = "A4",
) -> tuple[bytes, dict[str, Any]]:
    """Convert DOCX or TXT/MD file into a cleanly styled PDF."""
    pagesize = LETTER if page_size.upper() == "LETTER" else A4
    margin = 18 * mm
    avail_width = pagesize[0] - (2 * margin)

    out_buf = io.BytesIO()
    doc = SimpleDocTemplate(
        out_buf,
        pagesize=pagesize,
        leftMargin=margin,
        rightMargin=margin,
        topMargin=margin,
        bottomMargin=margin,
        title=filename,
    )

    styles = getSampleStyleSheet()
    h1_style = ParagraphStyle("DocH1", parent=styles["Heading1"], fontSize=17, leading=21, spaceAfter=8, textColor=colors.HexColor("#0F172A"))
    h2_style = ParagraphStyle("DocH2", parent=styles["Heading2"], fontSize=13.5, leading=17, spaceAfter=6, textColor=colors.HexColor("#1E293B"))
    h3_style = ParagraphStyle("DocH3", parent=styles["Heading3"], fontSize=11.5, leading=15, spaceAfter=5, textColor=colors.HexColor("#334155"))
    body_style = ParagraphStyle("DocBody", parent=styles["Normal"], fontSize=10.5, leading=15, spaceAfter=6, textColor=colors.HexColor("#1E293B"))
    cell_style = ParagraphStyle("DocCell", parent=styles["Normal"], fontSize=9, leading=12, textColor=colors.HexColor("#0F172A"))

    story: list[Any] = []
    para_count = 0
    table_count = 0

    lower = filename.lower()
    if lower.endswith((".txt", ".md")):
        text = file_bytes.decode("utf-8-sig", errors="replace")
        for line in text.splitlines():
            stripped = line.strip()
            if not stripped:
                story.append(Spacer(1, 5))
                continue
            if stripped.startswith("# "):
                story.append(Paragraph(escape(stripped[2:]), h1_style))
            elif stripped.startswith("## "):
                story.append(Paragraph(escape(stripped[3:]), h2_style))
            elif stripped.startswith("### "):
                story.append(Paragraph(escape(stripped[4:]), h3_style))
            else:
                story.append(Paragraph(escape(stripped), body_style))
            para_count += 1
    else:
        if lower.endswith(".doc"):
            raise ValueError("Legacy .doc files are not supported directly. Please save as .docx or .txt and try again.")
        try:
            docx_doc = DocxDocument(io.BytesIO(file_bytes))
        except Exception as exc:
            raise ValueError("Could not read this Word file. Please upload a valid .docx, .txt, or .md file.") from exc
        body = docx_doc.element.body
        for child in body.iterchildren():
            if isinstance(child, CT_P):
                p = DocxParagraph(child, docx_doc)
                markup = _paragraph_to_markup(p).strip()
                if not markup:
                    story.append(Spacer(1, 4))
                    continue
                st_name = (p.style.name or "").lower() if p.style else ""
                if "heading 1" in st_name or st_name == "title":
                    story.append(Paragraph(markup, h1_style))
                elif "heading 2" in st_name or "subtitle" in st_name:
                    story.append(Paragraph(markup, h2_style))
                elif "heading 3" in st_name:
                    story.append(Paragraph(markup, h3_style))
                else:
                    story.append(Paragraph(markup, body_style))
                para_count += 1
            elif isinstance(child, CT_Tbl):
                tbl = DocxTable(child, docx_doc)
                rows_data = []
                for row in tbl.rows:
                    rows_data.append([
                        Paragraph(escape(cell.text.strip()).replace("\n", "<br/>") or "&nbsp;", cell_style)
                        for cell in row.cells
                    ])
                if rows_data:
                    num_cols = max(len(r) for r in rows_data)
                    col_w = [avail_width / max(1, num_cols)] * num_cols
                    rl_tbl = Table(rows_data, colWidths=col_w, repeatRows=1)
                    rl_tbl.setStyle(TableStyle([
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("LEFTPADDING", (0, 0), (-1, -1), 5),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                        ("TOPPADDING", (0, 0), (-1, -1), 4),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ]))
                    story.append(rl_tbl)
                    story.append(Spacer(1, 8))
                    table_count += 1

    if not story:
        raise ValueError("The uploaded document contains no readable text or tables.")

    doc.build(story)
    return out_buf.getvalue(), {
        "paragraphs": para_count,
        "tables": table_count,
        "page_size": page_size.upper(),
    }
