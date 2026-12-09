from __future__ import annotations

import base64
import io
from typing import Any
from xml.sax.saxutils import escape

import qrcode
import qrcode.image.svg
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_qr_code(
    content: str,
    fill_color: str = "#131316",
    back_color: str = "#ffffff",
    box_size: int = 10,
    fmt: str = "png",
) -> tuple[bytes, str, str, str]:
    """Generate a crisp QR code as PNG or SVG and return (bytes, filename, mime, preview_data_url)."""
    text = (content or "").strip()
    if not text:
        raise ValueError("Please enter text, a URL, or UPI details to generate a QR code.")

    box_size = max(4, min(20, int(box_size)))
    fmt_clean = (fmt or "png").lower().strip()

    if fmt_clean == "svg":
        factory = qrcode.image.svg.SvgPathImage
        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=box_size,
            border=3,
            image_factory=factory,
        )
        qr.add_data(text)
        qr.make(fit=True)
        img = qr.make_image(fill_color=fill_color, back_color=back_color)
        buf = io.BytesIO()
        img.save(buf)
        svg_bytes = buf.getvalue()
        b64 = base64.b64encode(svg_bytes).decode("ascii")
        return svg_bytes, "qrcode.svg", "image/svg+xml", f"data:image/svg+xml;base64,{b64}"

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=box_size,
        border=3,
    )
    qr.add_data(text)
    qr.make(fit=True)
    pil_img = qr.make_image(fill_color=fill_color, back_color=back_color).convert("RGB")
    buf = io.BytesIO()
    pil_img.save(buf, format="PNG", optimize=True)
    png_bytes = buf.getvalue()
    b64 = base64.b64encode(png_bytes).decode("ascii")
    return png_bytes, "qrcode.png", "image/png", f"data:image/png;base64,{b64}"


def generate_invoice_pdf(payload: dict[str, Any]) -> tuple[bytes, str, dict[str, Any]]:
    """Build a professionally styled PDF invoice from structured JSON data."""
    items = payload.get("items") or []
    if not items:
        raise ValueError("Please add at least one invoice line item.")

    currency = str(payload.get("currency") or "₹").strip()
    inv_no = str(payload.get("invoice_no") or "INV-001").strip()
    inv_date = str(payload.get("invoice_date") or "").strip()
    due_date = str(payload.get("due_date") or "").strip()
    from_name = str(payload.get("from_name") or "Your Business").strip()
    from_addr = str(payload.get("from_address") or "").strip()
    to_name = str(payload.get("to_name") or "Client").strip()
    to_addr = str(payload.get("to_address") or "").strip()
    notes = str(payload.get("notes") or "").strip()
    tax_pct = max(0.0, float(payload.get("tax_percent") or 0.0))
    discount_pct = max(0.0, min(100.0, float(payload.get("discount_percent") or 0.0)))

    def fmt_amt(val: float) -> str:
        # Use ASCII-safe currency label for Helvetica if symbol isn't Latin-1 (e.g. ₹ -> Rs.)
        safe_cur = "Rs. " if currency == "₹" else f"{currency} "
        return f"{safe_cur}{val:,.2f}"

    out_buf = io.BytesIO()
    margin = 16 * mm
    doc = SimpleDocTemplate(
        out_buf,
        pagesize=A4,
        leftMargin=margin,
        rightMargin=margin,
        topMargin=margin,
        bottomMargin=margin,
        title=f"Invoice {inv_no}",
    )
    avail_w = A4[0] - 2 * margin
    styles = getSampleStyleSheet()

    title_st = ParagraphStyle("InvTitle", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=22, textColor=colors.HexColor("#131316"), spaceAfter=2)
    h_label = ParagraphStyle("InvLbl", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.5, textColor=colors.HexColor("#69685f"), spaceAfter=2)
    body_st = ParagraphStyle("InvBody", parent=styles["Normal"], fontName="Helvetica", fontSize=9.5, leading=13.5, textColor=colors.HexColor("#131316"))
    right_st = ParagraphStyle("InvRight", parent=body_st, alignment=2)
    hdr_cell = ParagraphStyle("InvHdr", parent=body_st, fontName="Helvetica-Bold", textColor=colors.white)
    hdr_right = ParagraphStyle("InvHdrR", parent=hdr_cell, alignment=2)

    story: list[Any] = []

    # Header block
    meta_html = f"<b>INVOICE</b><br/>#{escape(inv_no)}"
    if inv_date:
        meta_html += f"<br/>Date: {escape(inv_date)}"
    if due_date:
        meta_html += f"<br/>Due: {escape(due_date)}"

    hdr_tbl = Table(
        [[Paragraph(escape(from_name), title_st), Paragraph(meta_html, right_st)]],
        colWidths=[avail_w * 0.62, avail_w * 0.38],
    )
    hdr_tbl.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    story.append(hdr_tbl)
    if from_addr:
        story.append(Paragraph(escape(from_addr).replace("\n", "<br/>"), body_st))
    story.append(Spacer(1, 14))

    # Bill To box
    bill_tbl = Table(
        [[Paragraph("BILL TO", h_label), Paragraph("", h_label)],
         [Paragraph(f"<b>{escape(to_name)}</b><br/>{escape(to_addr).replace(chr(10), '<br/>')}", body_st), Paragraph("", body_st)]],
        colWidths=[avail_w * 0.65, avail_w * 0.35],
    )
    bill_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f4f3ef")),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, 0), 8),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 8),
    ]))
    story.append(bill_tbl)
    story.append(Spacer(1, 16))

    # Line items table
    tbl_rows: list[list[Any]] = [[
        Paragraph("#", hdr_cell),
        Paragraph("Description", hdr_cell),
        Paragraph("Qty", hdr_right),
        Paragraph("Rate", hdr_right),
        Paragraph("Amount", hdr_right),
    ]]

    subtotal = 0.0
    for idx, it in enumerate(items, start=1):
        desc = str(it.get("desc") or "Item").strip()
        qty = max(0.0, float(it.get("qty") or 0.0))
        rate = max(0.0, float(it.get("rate") or 0.0))
        amt = qty * rate
        subtotal += amt
        qty_s = str(int(qty)) if qty.is_integer() else f"{qty:.2f}"
        tbl_rows.append([
            Paragraph(str(idx), body_st),
            Paragraph(escape(desc).replace("\n", "<br/>"), body_st),
            Paragraph(qty_s, right_st),
            Paragraph(fmt_amt(rate), right_st),
            Paragraph(fmt_amt(amt), right_st),
        ])

    col_w = [avail_w * 0.07, avail_w * 0.45, avail_w * 0.11, avail_w * 0.18, avail_w * 0.19]
    items_tbl = Table(tbl_rows, colWidths=col_w, repeatRows=1)
    items_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#131316")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#faf9f6")]),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#e3e1da")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(items_tbl)
    story.append(Spacer(1, 14))

    discount_amt = subtotal * (discount_pct / 100.0)
    taxable = subtotal - discount_amt
    tax_amt = taxable * (tax_pct / 100.0)
    grand_total = taxable + tax_amt

    totals_rows = [[Paragraph("Subtotal", body_st), Paragraph(fmt_amt(subtotal), right_st)]]
    if discount_pct > 0:
        totals_rows.append([Paragraph(f"Discount ({discount_pct:.1f}%)", body_st), Paragraph(f"- {fmt_amt(discount_amt)}", right_st)])
    if tax_pct > 0:
        totals_rows.append([Paragraph(f"Tax / GST ({tax_pct:.1f}%)", body_st), Paragraph(fmt_amt(tax_amt), right_st)])
    totals_rows.append([
        Paragraph("<b>Grand Total</b>", ParagraphStyle("GT", parent=body_st, fontSize=11)),
        Paragraph(f"<b>{fmt_amt(grand_total)}</b>", ParagraphStyle("GTR", parent=right_st, fontSize=11, textColor=colors.HexColor("#3a3fe6"))),
    ])

    tot_tbl = Table([[Paragraph("", body_st), Table(totals_rows, colWidths=[avail_w * 0.22, avail_w * 0.20])]], colWidths=[avail_w * 0.58, avail_w * 0.42])
    tot_tbl.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    story.append(tot_tbl)

    if notes:
        story.append(Spacer(1, 20))
        story.append(Paragraph("NOTES & TERMS", h_label))
        story.append(Paragraph(escape(notes).replace("\n", "<br/>"), body_st))

    doc.build(story)
    safe_no = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in inv_no) or "invoice"
    return out_buf.getvalue(), f"Invoice_{safe_no}.pdf", {
        "invoice_no": inv_no,
        "items": len(items),
        "grand_total": round(grand_total, 2),
    }
