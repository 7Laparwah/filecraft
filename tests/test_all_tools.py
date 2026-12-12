from __future__ import annotations

import io
import sys
import zipfile
from pathlib import Path

import pymupdf as fitz
import openpyxl
from docx import Document as DocxDocument
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from services.ai_ops import ai_export_document, extract_document_parts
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


def make_sample_excel() -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sales"
    ws.append(["Item", "Qty", "Price", "Total"])
    ws.append(["Laptop", 2, 55000, 110000])
    ws.append(["Mouse", 5, 650, 3250])
    ws.append(["Keyboard", 3, 1400, 4200])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def make_sample_image(width: int = 1200, height: int = 800, fmt: str = "PNG") -> bytes:
    img = Image.new("RGB", (width, height), (240, 245, 255))
    draw = ImageDraw.Draw(img)
    for x in range(0, width, 40):
        draw.line([(x, 0), (x, height)], fill=(180, 200, 240), width=2)
    draw.rectangle([100, 100, width - 100, height - 100], outline=(30, 64, 175), width=8)
    draw.ellipse([250, 200, 550, 500], fill=(59, 130, 246))
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


def make_sample_docx() -> bytes:
    doc = DocxDocument()
    doc.add_heading("Project Report", level=1)
    doc.add_paragraph("This is a sample Word document generated for automated PDF conversion testing.")
    tbl = doc.add_table(rows=2, cols=2)
    tbl.cell(0, 0).text = "Metric"
    tbl.cell(0, 1).text = "Value"
    tbl.cell(1, 0).text = "Status"
    tbl.cell(1, 1).text = "Passed"
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def make_tally_ledger_pdf() -> bytes:
    """Create a realistic 2-page Tally ledger PDF (horizontal rules, no vertical grid lines)."""
    doc = fitz.open()
    p1 = doc.new_page(width=595, height=842)
    p1.insert_text((240, 42), "RAHUL LOGISTICS", fontname="hebo", fontsize=12)
    p1.insert_text((210, 58), "INDRA JYOTI COLANY DWARKA CITY", fontname="helv", fontsize=9)
    p1.insert_text((280, 72), "KATNI", fontname="helv", fontsize=9)
    p1.insert_text((185, 100), "Saurashtra Enviro Projects Private Limited 24", fontname="hebo", fontsize=11)
    p1.insert_text((265, 114), "Ledger Account", fontname="helv", fontsize=9)
    p1.insert_text((255, 146), "1-Apr-25 to 31-Mar-26", fontname="helv", fontsize=8.5)
    p1.insert_text((530, 162), "Page 1", fontname="helv", fontsize=8.5)

    p1.draw_line((36, 166), (565, 166), width=0.6)
    p1.insert_text((55, 178), "Date", fontname="helv", fontsize=9)
    p1.insert_text((118, 178), "Particulars", fontname="hebo", fontsize=9)
    p1.insert_text((240, 178), "Vch Type", fontname="helv", fontsize=9)
    p1.insert_text((360, 178), "Vch No.", fontname="helv", fontsize=9)
    p1.insert_text((455, 178), "Debit", fontname="hebo", fontsize=9)
    p1.insert_text((530, 178), "Credit", fontname="hebo", fontsize=9)
    p1.draw_line((36, 183), (565, 183), width=0.6)

    p1.insert_text((44, 198), "1-Apr-25", fontname="helv", fontsize=9)
    p1.insert_text((96, 198), "Cr", fontname="helv", fontsize=9)
    p1.insert_text((118, 198), "Opening Balance", fontname="hebo", fontsize=9)
    p1.insert_text((430, 198), "14,57,302.91", fontname="hebo", fontsize=9)

    p1.insert_text((44, 214), "12-Apr-25", fontname="helv", fontsize=9)
    p1.insert_text((96, 214), "Cr", fontname="helv", fontsize=9)
    p1.insert_text((118, 214), "Transportation Recd", fontname="hebo", fontsize=9)
    p1.insert_text((240, 214), "Sales", fontname="hebo", fontsize=9)
    p1.insert_text((352, 214), "RL/25-26/17", fontname="helv", fontsize=9)
    p1.insert_text((430, 214), "10,51,542.00", fontname="helv", fontsize=9)

    p1.insert_text((44, 230), "19-May-25", fontname="helv", fontsize=9)
    p1.insert_text((96, 230), "Dr", fontname="helv", fontsize=9)
    p1.insert_text((118, 230), "AU BANK CC A/C", fontname="hebo", fontsize=9)
    p1.insert_text((240, 230), "Receipt", fontname="hebo", fontsize=9)
    p1.insert_text((385, 230), "30", fontname="helv", fontsize=9)
    p1.insert_text((512, 230), "6,61,742.00", fontname="helv", fontsize=9)
    p1.insert_text((118, 241), "-2306232849481712", fontname="hebo", fontsize=9)

    p1.draw_line((415, 252), (565, 252), width=0.6)
    p1.insert_text((130, 265), "Carried Over", fontname="helv", fontsize=9)
    p1.insert_text((425, 265), "2,30,52,431.91", fontname="helv", fontsize=9)
    p1.insert_text((502, 265), "1,26,91,410.00", fontname="helv", fontsize=9)
    p1.draw_line((36, 271), (565, 271), width=0.6)
    p1.insert_text((510, 284), "continued ...", fontname="helv", fontsize=8.5)

    out = doc.tobytes()
    doc.close()
    return out


def run_tests() -> None:
    print("1. Testing Excel to PDF...")
    xlsx_bytes = make_sample_excel()
    pdf_from_excel, stats = excel_to_pdf(xlsx_bytes, "sales.xlsx")
    assert pdf_from_excel.startswith(b"%PDF"), "Excel to PDF did not produce valid PDF"
    assert stats["sheets_converted"] == 1
    print("   PASS:", stats)

    print("2. Testing PDF to Excel (bordered + Tally ledger layout)...")
    extracted_xlsx, stats = pdf_to_excel(pdf_from_excel, output_format="xlsx")
    wb = openpyxl.load_workbook(io.BytesIO(extracted_xlsx))
    assert len(wb.sheetnames) >= 1
    rows = list(wb.active.iter_rows(values_only=True))
    flat_text = " ".join(str(c) for r in rows for c in r if c)
    assert "Laptop" in flat_text and "110000" in flat_text, f"Unexpected extracted content: {flat_text}"

    tally_pdf = make_tally_ledger_pdf()
    tally_xlsx, tstats = pdf_to_excel(tally_pdf, output_format="xlsx")
    twb = openpyxl.load_workbook(io.BytesIO(tally_xlsx))
    trows = list(twb.active.iter_rows(values_only=True))
    tally_flat = "\n".join(" | ".join(str(c) if c is not None else "" for c in r) for r in trows)
    assert "RAHUL LOGISTICS" in tally_flat, f"Missing banner: {tally_flat}"
    assert "Particulars" in tally_flat and "P | articulars" not in tally_flat, f"Header split: {tally_flat}"
    assert "Credit" in tally_flat, f"Credit header clipped: {tally_flat}"
    assert any(
        any(isinstance(c, str) and "AU BANK CC A/C" in c and "-2306232849481712" in c for c in r)
        for r in trows
    ), f"Multi-line particulars not merged cleanly:\n{tally_flat}"
    assert any(
        any(isinstance(c, (int, float)) and abs(float(c) - 1457302.91) < 0.01 for c in r)
        for r in trows
    ), f"Numeric amount not parsed cleanly:\n{tally_flat}"
    print("   PASS:", stats, "| Tally PASS:", tstats)

    print("3. Testing Image to PDF...")
    img1 = make_sample_image(1200, 800, "PNG")
    img2 = make_sample_image(900, 1100, "JPEG")
    pdf_from_imgs, stats = images_to_pdf([("a.png", img1), ("b.jpg", img2)])
    doc = fitz.open(stream=pdf_from_imgs, filetype="pdf")
    assert doc.page_count == 2
    doc.close()
    print("   PASS:", stats)

    print("4. Testing PDF to JPG...")
    zip_imgs, fname, mime, stats, previews = pdf_to_images(pdf_from_imgs, fmt="jpg", dpi=120)
    assert mime == "application/zip" and len(previews) == 2
    with zipfile.ZipFile(io.BytesIO(zip_imgs)) as zf:
        assert len(zf.namelist()) == 2
    print("   PASS:", stats)

    print("5. Testing Image Compressor (Quality + Target KB)...")
    big_jpg = make_sample_image(1800, 1200, "JPEG")
    comp_bytes, cname, cmime, stats, _ = compress_images([("photo.jpg", big_jpg)], quality=60, target_kb=25)
    assert len(comp_bytes) <= 25 * 1024, f"Target KB exceeded: {len(comp_bytes)} bytes"
    print("   PASS:", stats, f"orig={len(big_jpg)}B -> out={len(comp_bytes)}B")

    print("6. Testing PDF Compressor...")
    uncompressed_doc = fitz.open()
    page = uncompressed_doc.new_page()
    page.insert_image(page.rect, stream=make_sample_image(2000, 2000, "PNG"))
    heavy_pdf = uncompressed_doc.tobytes()
    uncompressed_doc.close()
    comp_pdf, stats = compress_pdf(heavy_pdf, level="extreme")
    assert len(comp_pdf) < len(heavy_pdf), f"PDF did not shrink: {len(heavy_pdf)} -> {len(comp_pdf)}"
    print("   PASS:", stats, f"orig={len(heavy_pdf)}B -> out={len(comp_pdf)}B")

    print("7. Testing Merge PDF...")
    merged_pdf, stats = merge_pdfs([pdf_from_excel, pdf_from_imgs])
    doc = fitz.open(stream=merged_pdf, filetype="pdf")
    assert doc.page_count == 3
    doc.close()
    print("   PASS:", stats)

    print("8. Testing Split PDF...")
    split_zip, sname, smime, stats = split_pdf(merged_pdf, mode="each")
    with zipfile.ZipFile(io.BytesIO(split_zip)) as zf:
        assert len(zf.namelist()) == 3
    print("   PASS:", stats)

    print("9. Testing Rotate & Delete Pages...")
    edited_pdf, stats = organize_pdf(merged_pdf, rotation=90, rotate_pages="1", delete_pages="3")
    doc = fitz.open(stream=edited_pdf, filetype="pdf")
    assert doc.page_count == 2 and doc[0].rotation == 90
    doc.close()
    print("   PASS:", stats)

    print("10. Testing Watermark & Password Protect + Unlock...")
    locked_pdf, stats = watermark_and_protect_pdf(pdf_from_excel, watermark_text="CONFIDENTIAL", user_password="secret")
    doc = fitz.open(stream=locked_pdf, filetype="pdf")
    assert doc.needs_pass
    assert doc.authenticate("secret")
    doc.close()
    unlocked_pdf, ustats = watermark_and_protect_pdf(locked_pdf, unlock_password="secret")
    doc2 = fitz.open(stream=unlocked_pdf, filetype="pdf")
    assert not doc2.needs_pass
    doc2.close()
    print("   PASS:", stats, ustats)

    print("11. Testing Word (DOCX) to PDF...")
    docx_bytes = make_sample_docx()
    pdf_from_docx, stats = word_to_pdf(docx_bytes, "report.docx")
    assert pdf_from_docx.startswith(b"%PDF")
    print("   PASS:", stats)

    print("12. Testing PDF to Word (DOCX)...")
    docx_out, stats = pdf_to_word(pdf_from_docx, output_format="docx")
    d = DocxDocument(io.BytesIO(docx_out))
    full_txt = "\n".join(p.text for p in d.paragraphs)
    assert "Project Report" in full_txt
    print("   PASS:", stats)

    print("13. Testing Image Format Converter...")
    webp_bytes, wname, wmime, stats, _ = convert_images([("icon.png", img1)], target_format="webp")
    assert wmime == "image/webp" and Image.open(io.BytesIO(webp_bytes)).format == "WEBP"
    print("   PASS:", stats)

    print("14. Testing Remove Background...")
    nobg_bytes, nbname, nbmime, nbstats, nbprev = remove_background(img1, "sample.png", mode="auto", bg_color="transparent")
    nb_img = Image.open(io.BytesIO(nobg_bytes))
    assert nbmime == "image/png" and nb_img.mode == "RGBA" and len(nbprev) == 1
    print("   PASS:", nbstats)

    print("15. Testing QR Code Generator (PNG & SVG)...")
    qr_png, qname, qmime, qurl = generate_qr_code("https://docforge.local", fmt="png")
    assert qmime == "image/png" and Image.open(io.BytesIO(qr_png)).size[0] > 100
    qr_svg, sname, smime, _ = generate_qr_code("upi://pay?pa=test@upi", fmt="svg")
    assert smime == "image/svg+xml" and b"<svg" in qr_svg
    print("   PASS: PNG + SVG generated")

    print("16. Testing GST Invoice PDF Generator...")
    inv_pdf, inv_name, inv_stats = generate_invoice_pdf({
        "invoice_no": "INV-101",
        "from_name": "Apex Business",
        "to_name": "Client Ltd",
        "currency": "₹",
        "amount_paid": 2000,
        "items": [
            {"desc": "Consulting", "qty": 2, "rate": 5000, "gst_percent": 18},
            {"desc": "Goods", "qty": 1, "rate": 1000, "gst_percent": 3},
        ],
    })
    assert inv_pdf.startswith(b"%PDF")
    assert inv_stats["taxable_total"] == 11000.0
    assert inv_stats["total_gst"] == 1830.0
    assert inv_stats["grand_total"] == 12830.0
    assert inv_stats["total_balance"] == 10830.0
    print("   PASS:", inv_stats)

    print("17. Testing AI Document Export & Context Extraction...")
    ai_pdf, ap_name, ap_mime = ai_export_document("# Experience Letter\n\n- Employee: Amit\n- Role: Analyst", "Letter", "pdf")
    assert ai_pdf.startswith(b"%PDF") and ap_mime == "application/pdf"
    ai_docx, ad_name, ad_mime = ai_export_document("# Notice\n\nSample text", "Notice", "docx")
    assert DocxDocument(io.BytesIO(ai_docx)).paragraphs[0].text == "Notice"
    parts = extract_document_parts(ai_pdf, "Letter.pdf")
    assert len(parts) >= 1 and "Experience Letter" in parts[0]["text"]
    print("   PASS: PDF + DOCX export & context extraction verified")

    print("\nALL BACKEND TOOLS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    run_tests()
