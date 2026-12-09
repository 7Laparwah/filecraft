from __future__ import annotations

import base64
import io
from collections import defaultdict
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
    """Build a professionally styled GST Tax Invoice PDF with Qty, Rate, Taxable, GST%, and Total Balance."""
    items = payload.get("items") or []
    valid_items = [it for it in items if str(it.get("desc") or "").strip() or float(it.get("rate") or 0) > 0]
    if not valid_items:
        raise ValueError("Please enter at least one item description and rate.")

    currency = str(payload.get("currency") or "₹").strip()
    inv_no = str(payload.get("invoice_no") or "INV-001").strip()
    inv_date = str(payload.get("invoice_date") or "").strip()
    due_date = str(payload.get("due_date") or "").strip()
    from_name = str(payload.get("from_name") or "Seller / Business").strip()
    from_gstin = str(payload.get("from_gstin") or "").strip()
    from_addr = str(payload.get("from_address") or "").strip()
    to_name = str(payload.get("to_name") or "Customer").strip()
    to_gstin = str(payload.get("to_gstin") or "").strip()
    to_addr = str(payload.get("to_address") or "").strip()
    notes = str(payload.get("notes") or "").strip()
    default_tax_pct = max(0.0, float(payload.get("tax_percent") or 0.0))
    discount_pct = max(0.0, min(100.0, float(payload.get("discount_percent") or 0.0)))
    amount_paid = max(0.0, float(payload.get("amount_paid") or 0.0))

    def fmt_amt(val: float) -> str:
        safe_cur = "Rs. " if currency == "₹" else f"{currency} "
        return f"{safe_cur}{val:,.2f}"

    out_buf = io.BytesIO()
    margin = 14 * mm
    doc = SimpleDocTemplate(
        out_buf,
        pagesize=A4,
        leftMargin=margin,
        rightMargin=margin,
        topMargin=margin,
        bottomMargin=margin,
        title=f"Tax Invoice {inv_no}",
    )
    avail_w = A4[0] - 2 * margin
    styles = getSampleStyleSheet()

    title_st = ParagraphStyle("InvTitle", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=19, textColor=colors.HexColor("#131316"), spaceAfter=2)
    h_label = ParagraphStyle("InvLbl", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8, textColor=colors.HexColor("#69685f"), spaceAfter=2)
    body_st = ParagraphStyle("InvBody", parent=styles["Normal"], fontName="Helvetica", fontSize=9, leading=13, textColor=colors.HexColor("#131316"))
    right_st = ParagraphStyle("InvRight", parent=body_st, alignment=2)
    hdr_cell = ParagraphStyle("InvHdr", parent=body_st, fontName="Helvetica-Bold", fontSize=8.5, textColor=colors.white)
    hdr_right = ParagraphStyle("InvHdrR", parent=hdr_cell, alignment=2)

    story: list[Any] = []

    meta_html = f"<b>TAX INVOICE</b><br/>Invoice #: {escape(inv_no)}"
    if inv_date:
        meta_html += f"<br/>Date: {escape(inv_date)}"
    if due_date:
        meta_html += f"<br/>Due: {escape(due_date)}"

    from_extra = ""
    if from_gstin:
        from_extra += f"<br/><b>GSTIN:</b> {escape(from_gstin)}"
    if from_addr:
        from_extra += f"<br/>{escape(from_addr).replace(chr(10), '<br/>')}"

    hdr_tbl = Table(
        [[Paragraph(f"{escape(from_name)}{from_extra}", body_st if from_extra else title_st), Paragraph(meta_html, right_st)]],
        colWidths=[avail_w * 0.62, avail_w * 0.38],
    )
    if from_extra:
        hdr_tbl = Table(
            [[Paragraph(f"<b><font size=16>{escape(from_name)}</font></b>{from_extra}", body_st), Paragraph(meta_html, right_st)]],
            colWidths=[avail_w * 0.62, avail_w * 0.38],
        )
    hdr_tbl.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    story.append(hdr_tbl)
    story.append(Spacer(1, 12))

    to_lines = [f"<b>{escape(to_name)}</b>"]
    if to_gstin:
        to_lines.append(f"GSTIN: {escape(to_gstin)}")
    if to_addr:
        to_lines.append(escape(to_addr).replace("\n", "<br/>"))

    bill_tbl = Table(
        [[Paragraph("BILL TO", h_label)], [Paragraph("<br/>".join(to_lines), body_st)]],
        colWidths=[avail_w],
    )
    bill_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f4f3ef")),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, 0), 7),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 8),
    ]))
    story.append(bill_tbl)
    story.append(Spacer(1, 14))

    # Columns: # | Description | Qty | Rate | Taxable | GST % | Total
    tbl_rows: list[list[Any]] = [[
        Paragraph("#", hdr_cell),
        Paragraph("Description", hdr_cell),
        Paragraph("Qty", hdr_right),
        Paragraph("Rate", hdr_right),
        Paragraph("Taxable", hdr_right),
        Paragraph("GST %", hdr_right),
        Paragraph("Total", hdr_right),
    ]]

    total_taxable = 0.0
    total_gst = 0.0
    gst_by_rate: dict[float, float] = defaultdict(float)

    for idx, it in enumerate(valid_items, start=1):
        desc = str(it.get("desc") or "Item").strip()
        qty = max(0.0, float(it.get("qty") or 0.0))
        rate = max(0.0, float(it.get("rate") or 0.0))
        item_gst_pct = float(it["gst_percent"]) if it.get("gst_percent") is not None else default_tax_pct
        item_gst_pct = max(0.0, item_gst_pct)

        taxable = qty * rate
        if discount_pct > 0:
            taxable_after_disc = taxable * (1.0 - discount_pct / 100.0)
        else:
            taxable_after_disc = taxable

        gst_amt = taxable_after_disc * (item_gst_pct / 100.0)
        row_total = taxable_after_disc + gst_amt

        total_taxable += taxable
        total_gst += gst_amt
        if item_gst_pct > 0:
            gst_by_rate[item_gst_pct] += gst_amt

        qty_s = str(int(qty)) if qty.is_integer() else f"{qty:.2f}"
        gst_s = f"{int(item_gst_pct)}%" if float(item_gst_pct).is_integer() else f"{item_gst_pct:.2f}%"
        tbl_rows.append([
            Paragraph(str(idx), body_st),
            Paragraph(escape(desc).replace("\n", "<br/>"), body_st),
            Paragraph(qty_s, right_st),
            Paragraph(fmt_amt(rate), right_st),
            Paragraph(fmt_amt(taxable), right_st),
            Paragraph(gst_s, right_st),
            Paragraph(fmt_amt(row_total), right_st),
        ])

    col_w = [avail_w * 0.05, avail_w * 0.31, avail_w * 0.08, avail_w * 0.14, avail_w * 0.16, avail_w * 0.09, avail_w * 0.17]
    items_tbl = Table(tbl_rows, colWidths=col_w, repeatRows=1)
    items_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#131316")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#faf9f6")]),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#e3e1da")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(items_tbl)
    story.append(Spacer(1, 12))

    discount_amt = total_taxable * (discount_pct / 100.0)
    taxable_net = total_taxable - discount_amt
    grand_total = taxable_net + total_gst
    balance_due = max(0.0, grand_total - amount_paid)

    totals_rows = [[Paragraph("Taxable Amount", body_st), Paragraph(fmt_amt(total_taxable), right_st)]]
    if discount_pct > 0:
        totals_rows.append([Paragraph(f"Discount ({discount_pct:.1f}%)", body_st), Paragraph(f"- {fmt_amt(discount_amt)}", right_st)])

    for rate_k in sorted(gst_by_rate.keys()):
        r_lbl = f"{int(rate_k)}%" if float(rate_k).is_integer() else f"{rate_k:.2f}%"
        totals_rows.append([Paragraph(f"GST @ {r_lbl}", body_st), Paragraph(fmt_amt(gst_by_rate[rate_k]), right_st)])

    totals_rows.append([
        Paragraph("<b>Grand Total</b>", ParagraphStyle("GT", parent=body_st, fontSize=10)),
        Paragraph(f"<b>{fmt_amt(grand_total)}</b>", ParagraphStyle("GTR", parent=right_st, fontSize=10)),
    ])
    if amount_paid > 0:
        totals_rows.append([Paragraph("Amount Paid", body_st), Paragraph(f"- {fmt_amt(amount_paid)}", right_st)])
    totals_rows.append([
        Paragraph("<b>Total Balance</b>", ParagraphStyle("TB", parent=body_st, fontSize=11, textColor=colors.HexColor("#3a3fe6"))),
        Paragraph(f"<b>{fmt_amt(balance_due)}</b>", ParagraphStyle("TBR", parent=right_st, fontSize=11, textColor=colors.HexColor("#3a3fe6"))),
    ])

    tot_tbl = Table(
        [[Paragraph("", body_st), Table(totals_rows, colWidths=[avail_w * 0.24, avail_w * 0.20])]],
        colWidths=[avail_w * 0.56, avail_w * 0.44],
    )
    tot_tbl.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    story.append(tot_tbl)

    if notes:
        story.append(Spacer(1, 18))
        story.append(Paragraph("NOTES & TERMS", h_label))
        story.append(Paragraph(escape(notes).replace("\n", "<br/>"), body_st))

    doc.build(story)
    safe_no = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in inv_no) or "invoice"
    return out_buf.getvalue(), f"Invoice_{safe_no}.pdf", {
        "invoice_no": inv_no,
        "items": len(valid_items),
        "taxable_total": round(taxable_net, 2),
        "total_gst": round(total_gst, 2),
        "grand_total": round(grand_total, 2),
        "total_balance": round(balance_due, 2),
    }
