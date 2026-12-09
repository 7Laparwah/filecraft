from __future__ import annotations

import base64
import io
import os
import zipfile
from typing import Any

import cv2
import numpy as np
import pymupdf as fitz  # PyMuPDF
from PIL import Image, ImageOps


PAGE_DIMENSIONS = {
    "A4": (595.28, 841.89),
    "LETTER": (612.0, 792.0),
}

MARGINS = {
    "none": 0.0,
    "small": 20.0,
    "medium": 42.0,
}


def _flatten_rgb(img: Image.Image) -> Image.Image:
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        bg = Image.new("RGB", rgba.size, (255, 255, 255))
        bg.paste(rgba, mask=rgba.split()[3])
        return bg
    if img.mode != "RGB":
        return img.convert("RGB")
    return img


def _make_preview(img: Image.Image, label: str) -> dict[str, str]:
    thumb = _flatten_rgb(img.copy())
    thumb.thumbnail((360, 360), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    thumb.save(buf, format="JPEG", quality=78)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return {"label": label, "data_url": f"data:image/jpeg;base64,{b64}"}


def _open_image_safe(data: bytes, filename: str) -> Image.Image:
    try:
        pil = Image.open(io.BytesIO(data))
        return ImageOps.exif_transpose(pil)
    except Exception as exc:
        raise ValueError(f"Could not read image '{filename}'. Please upload a valid JPG, PNG, WEBP, BMP, or TIFF file.") from exc


def images_to_pdf(
    image_files: list[tuple[str, bytes]],
    page_size: str = "A4",
    orientation: str = "auto",
    margin: str = "small",
) -> tuple[bytes, dict[str, Any]]:
    """Combine one or more images into a PDF with proper orientation and scaling."""
    if not image_files:
        raise ValueError("Please upload at least one image.")

    doc = fitz.open()
    margin_pt = MARGINS.get(margin.lower(), 20.0)
    size_key = page_size.upper()

    try:
        for fname, data in image_files:
            pil = _open_image_safe(data, fname)
            pil = _flatten_rgb(pil)

            img_w, img_h = pil.size
            img_buf = io.BytesIO()
            pil.save(img_buf, format="JPEG", quality=92, optimize=True)
            img_stream = img_buf.getvalue()

            if size_key == "FIT":
                pw = float(img_w) * 0.75 + 2 * margin_pt
                ph = float(img_h) * 0.75 + 2 * margin_pt
            else:
                base_w, base_h = PAGE_DIMENSIONS.get(size_key, PAGE_DIMENSIONS["A4"])
                if orientation == "landscape":
                    pw, ph = base_h, base_w
                elif orientation == "portrait":
                    pw, ph = base_w, base_h
                else:
                    if img_w > img_h:
                        pw, ph = base_h, base_w
                    else:
                        pw, ph = base_w, base_h

            page = doc.new_page(width=pw, height=ph)
            box_w = max(10.0, pw - 2 * margin_pt)
            box_h = max(10.0, ph - 2 * margin_pt)
            scale = min(box_w / img_w, box_h / img_h)
            draw_w = img_w * scale
            draw_h = img_h * scale
            x0 = (pw - draw_w) / 2
            y0 = (ph - draw_h) / 2
            rect = fitz.Rect(x0, y0, x0 + draw_w, y0 + draw_h)
            page.insert_image(rect, stream=img_stream)

        out_bytes = doc.tobytes(garbage=3, deflate=True)
        pages = doc.page_count
    finally:
        doc.close()

    return out_bytes, {
        "images_count": len(image_files),
        "pages": pages,
        "page_size": page_size.upper(),
    }


def _encode_image(img: Image.Image, fmt: str, quality: int) -> bytes:
    buf = io.BytesIO()
    fmt_up = fmt.upper()
    if fmt_up in ("JPG", "JPEG"):
        rgb = _flatten_rgb(img)
        rgb.save(buf, format="JPEG", quality=quality, optimize=True, progressive=True)
    elif fmt_up == "WEBP":
        save_img = img if img.mode in ("RGB", "RGBA") else _flatten_rgb(img)
        save_img.save(buf, format="WEBP", quality=quality, method=6)
    elif fmt_up == "PNG":
        work = img
        if quality < 85:
            colors_n = max(16, min(256, int((quality / 85) * 256)))
            if work.mode in ("RGBA", "LA"):
                work = work.quantize(colors=colors_n, method=Image.Quantize.FASTOCTREE)
            else:
                work = _flatten_rgb(work).quantize(colors=colors_n, method=Image.Quantize.MEDIANCUT)
        work.save(buf, format="PNG", optimize=True, compress_level=9)
    else:
        rgb = _flatten_rgb(img)
        rgb.save(buf, format="JPEG", quality=quality, optimize=True)
    return buf.getvalue()


def _compress_to_target_kb(img: Image.Image, fmt: str, target_kb: int) -> tuple[bytes, int, tuple[int, int]]:
    target_bytes = max(5, target_kb) * 1024
    working = img.copy()

    # If PNG requested with strict target KB, fall back to JPEG/WEBP only if PNG cannot fit,
    # or resize progressively.
    for scale_step in range(5):
        low, high = 12, 94
        best_data: bytes | None = None
        best_q = 12

        if fmt.upper() in ("JPG", "JPEG", "WEBP"):
            while low <= high:
                mid = (low + high) // 2
                candidate = _encode_image(working, fmt, mid)
                if len(candidate) <= target_bytes:
                    best_data = candidate
                    best_q = mid
                    low = mid + 1
                else:
                    high = mid - 1
            if best_data is not None:
                return best_data, best_q, working.size
        else:
            for q in (80, 60, 40, 20):
                candidate = _encode_image(working, fmt, q)
                if len(candidate) <= target_bytes:
                    return candidate, q, working.size

        # Downscale by 20% and retry if still above target_kb
        new_w = max(120, int(working.width * 0.8))
        new_h = max(120, int(working.height * 0.8))
        if (new_w, new_h) == working.size:
            break
        working = working.resize((new_w, new_h), Image.Resampling.LANCZOS)

    fallback = _encode_image(working, fmt, 18)
    return fallback, 18, working.size


def compress_images(
    image_files: list[tuple[str, bytes]],
    quality: int = 75,
    max_width: int = 0,
    target_kb: int = 0,
    output_format: str = "auto",
) -> tuple[bytes, str, str, dict[str, Any], list[dict[str, str]]]:
    """Compress one or more images with quality, optional max width, or target KB."""
    if not image_files:
        raise ValueError("Please upload at least one image.")

    quality = max(10, min(95, quality))
    outputs: list[tuple[str, bytes]] = []
    previews: list[dict[str, str]] = []
    dims_summary: list[str] = []

    for fname, raw in image_files:
        pil = _open_image_safe(raw, fname)

        stem = os.path.splitext(os.path.basename(fname))[0] or "image"
        orig_ext = os.path.splitext(fname)[1].lower().lstrip(".")
        if output_format.lower() == "auto":
            fmt = orig_ext if orig_ext in ("jpg", "jpeg", "png", "webp") else "jpg"
        else:
            fmt = output_format.lower()
        ext = "jpg" if fmt in ("jpg", "jpeg") else fmt

        if max_width and max_width > 0 and pil.width > max_width:
            ratio = max_width / float(pil.width)
            new_h = max(1, int(pil.height * ratio))
            pil = pil.resize((max_width, new_h), Image.Resampling.LANCZOS)

        if target_kb and target_kb > 0:
            out_bytes, used_q, final_size = _compress_to_target_kb(pil, ext, target_kb)
            dims_summary.append(f"{final_size[0]}x{final_size[1]} (q={used_q})")
        else:
            out_bytes = _encode_image(pil, ext, quality)
            # If auto-format lossless/already compressed image grew slightly, keep original if smaller and same format
            if output_format.lower() == "auto" and not max_width and len(out_bytes) > len(raw) and ext == (
                "jpg" if orig_ext in ("jpg", "jpeg") else orig_ext
            ):
                out_bytes = raw
            dims_summary.append(f"{pil.width}x{pil.height}")

        out_name = f"{stem}_compressed.{ext}"
        outputs.append((out_name, out_bytes))

        if len(previews) < 6:
            prev_img = Image.open(io.BytesIO(out_bytes))
            kb = len(out_bytes) / 1024
            previews.append(_make_preview(prev_img, f"{out_name} ({kb:.1f} KB)"))

    stats = {
        "files_processed": len(outputs),
        "quality": quality,
        "target_kb": target_kb if target_kb > 0 else None,
        "dimensions": dims_summary[0] if len(dims_summary) == 1 else f"{len(dims_summary)} images",
    }

    if len(outputs) == 1:
        name, data = outputs[0]
        ext = os.path.splitext(name)[1].lower().lstrip(".")
        mime = {
            "jpg": "image/jpeg",
            "png": "image/png",
            "webp": "image/webp",
        }.get(ext, "application/octet-stream")
        return data, name, mime, stats, previews

    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data in outputs:
            zf.writestr(name, data)
    return zip_buf.getvalue(), "compressed_images.zip", "application/zip", stats, previews


def convert_images(
    image_files: list[tuple[str, bytes]],
    target_format: str = "png",
    quality: int = 92,
) -> tuple[bytes, str, str, dict[str, Any], list[dict[str, str]]]:
    """Batch convert images between JPG, PNG, WEBP, BMP, TIFF, and ICO."""
    if not image_files:
        raise ValueError("Please upload at least one image.")

    fmt = target_format.lower().strip()
    pil_map = {
        "jpg": ("JPEG", "jpg", "image/jpeg"),
        "jpeg": ("JPEG", "jpg", "image/jpeg"),
        "png": ("PNG", "png", "image/png"),
        "webp": ("WEBP", "webp", "image/webp"),
        "bmp": ("BMP", "bmp", "image/bmp"),
        "tiff": ("TIFF", "tiff", "image/tiff"),
        "ico": ("ICO", "ico", "image/x-icon"),
    }
    if fmt not in pil_map:
        raise ValueError(f"Unsupported target format: {target_format}")

    pil_fmt, ext, mime = pil_map[fmt]
    outputs: list[tuple[str, bytes]] = []
    previews: list[dict[str, str]] = []

    for fname, raw in image_files:
        pil = _open_image_safe(raw, fname)
        stem = os.path.splitext(os.path.basename(fname))[0] or "image"

        buf = io.BytesIO()
        if pil_fmt in ("JPEG", "BMP"):
            _flatten_rgb(pil).save(buf, format=pil_fmt, **({"quality": quality, "optimize": True} if pil_fmt == "JPEG" else {}))
        elif pil_fmt == "WEBP":
            work = pil if pil.mode in ("RGB", "RGBA") else _flatten_rgb(pil)
            work.save(buf, format="WEBP", quality=quality)
        elif pil_fmt == "ICO":
            work = pil.convert("RGBA")
            work.thumbnail((256, 256), Image.Resampling.LANCZOS)
            work.save(buf, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (32, 32)])
        else:
            pil.save(buf, format=pil_fmt)

        out_bytes = buf.getvalue()
        out_name = f"{stem}.{ext}"
        outputs.append((out_name, out_bytes))

        if len(previews) < 6 and pil_fmt != "ICO":
            previews.append(_make_preview(pil, f"{out_name} ({pil.width}x{pil.height})"))

    stats = {
        "files_converted": len(outputs),
        "target_format": ext.upper(),
    }

    if len(outputs) == 1:
        name, data = outputs[0]
        return data, name, mime, stats, previews

    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data in outputs:
            zf.writestr(name, data)
    return zip_buf.getvalue(), f"converted_{ext}.zip", "application/zip", stats, previews


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return (255, 255, 255)
    try:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    except ValueError:
        return (255, 255, 255)


def remove_background(
    image_bytes: bytes,
    filename: str = "image.png",
    mode: str = "auto",
    bg_color: str = "transparent",
    sensitivity: int = 45,
) -> tuple[bytes, str, str, dict[str, Any], list[dict[str, str]]]:
    """Remove or replace image background locally using GrabCut / floodfill alpha matting."""
    pil = _open_image_safe(image_bytes, filename)
    orig_w, orig_h = pil.size
    rgb = _flatten_rgb(pil)

    # Downscale working copy for fast GrabCut if massive (> 1400px), then upscale alpha cleanly
    max_side = max(orig_w, orig_h)
    scale = min(1.0, 1200.0 / max_side) if max_side > 1200 else 1.0
    work_w = max(8, int(orig_w * scale))
    work_h = max(8, int(orig_h * scale))
    work_rgb = np.array(rgb.resize((work_w, work_h), Image.Resampling.LANCZOS))
    work_bgr = cv2.cvtColor(work_rgb, cv2.COLOR_RGB2BGR)

    sens = max(10, min(95, int(sensitivity)))

    # Sample border pixels to check if background is uniform solid/white
    border_pixels = np.vstack([
        work_bgr[0, :],
        work_bgr[-1, :],
        work_bgr[:, 0],
        work_bgr[:, -1],
    ])
    border_median = np.median(border_pixels, axis=0)
    border_std = float(np.mean(np.std(border_pixels, axis=0)))

    use_backdrop = mode == "backdrop" or (mode == "auto" and border_std < 18.0)

    if use_backdrop:
        # Edge-connected color floodfill from all 4 corners + border seeds
        lab = cv2.cvtColor(work_bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
        b_lab = cv2.cvtColor(np.uint8([[border_median]]), cv2.COLOR_BGR2LAB).astype(np.float32)[0, 0]
        dist = np.linalg.norm(lab - b_lab, axis=2)

        thresh = 10.0 + (sens / 100.0) * 48.0
        bg_candidate = (dist < thresh).astype(np.uint8)

        # Keep only background regions connected to the image edges
        num_labels, labels = cv2.connectedComponents(bg_candidate, connectivity=8)
        edge_labels = set(labels[0, :].tolist()) | set(labels[-1, :].tolist()) | set(labels[:, 0].tolist()) | set(labels[:, -1].tolist())
        edge_labels.discard(0)
        bg_mask = np.isin(labels, list(edge_labels)).astype(np.float32)

        # Soft feathering on edge transition
        alpha_work = 1.0 - bg_mask
        alpha_work = cv2.GaussianBlur(alpha_work, (5, 5), 0)
    else:
        # GrabCut foreground segmentation
        mask = np.full((work_h, work_w), cv2.GC_PR_BGD, dtype=np.uint8)
        pad_x = max(2, int(work_w * 0.06))
        pad_y = max(2, int(work_h * 0.06))
        mask[pad_y : work_h - pad_y, pad_x : work_w - pad_x] = cv2.GC_PR_FGD

        # Strong foreground hint at center 38%
        cx0, cx1 = int(work_w * 0.31), int(work_w * 0.69)
        cy0, cy1 = int(work_h * 0.25), int(work_h * 0.75)
        if cx1 > cx0 and cy1 > cy0:
            mask[cy0:cy1, cx0:cx1] = cv2.GC_FGD

        # Sure background at extreme 2px frame
        mask[:2, :] = cv2.GC_BGD
        mask[-2:, :] = cv2.GC_BGD
        mask[:, :2] = cv2.GC_BGD
        mask[:, -2:] = cv2.GC_BGD

        bgd_model = np.zeros((1, 65), np.float64)
        fgd_model = np.zeros((1, 65), np.float64)
        try:
            cv2.grabCut(work_bgr, mask, None, bgd_model, fgd_model, 4, cv2.GC_INIT_WITH_MASK)
        except Exception:
            rect = (pad_x, pad_y, max(4, work_w - 2 * pad_x), max(4, work_h - 2 * pad_y))
            cv2.grabCut(work_bgr, mask, rect, bgd_model, fgd_model, 4, cv2.GC_INIT_WITH_RECT)

        fg_bin = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 1.0, 0.0).astype(np.float32)
        # Clean tiny islands & smooth edges
        kernel = np.ones((3, 3), np.uint8)
        fg_bin = cv2.morphologyEx(fg_bin, cv2.MORPH_CLOSE, kernel, iterations=1)
        blur_k = 5 if sens >= 45 else 3
        alpha_work = cv2.GaussianBlur(fg_bin, (blur_k, blur_k), 0)

    # Resize alpha back to original image resolution
    alpha_full = cv2.resize(alpha_work, (orig_w, orig_h), interpolation=cv2.INTER_LINEAR)
    alpha_u8 = np.clip(alpha_full * 255.0, 0, 255).astype(np.uint8)

    rgba_arr = np.dstack([np.array(rgb), alpha_u8])
    rgba_pil = Image.fromarray(rgba_arr, mode="RGBA")

    stem = os.path.splitext(os.path.basename(filename))[0] or "image"
    out_buf = io.BytesIO()
    if bg_color == "transparent" or not bg_color.strip():
        rgba_pil.save(out_buf, format="PNG", optimize=True)
        out_name = f"{stem}_nobg.png"
        mime = "image/png"
        preview_img = rgba_pil
    else:
        fill_rgb = _hex_to_rgb(bg_color)
        bg_canvas = Image.new("RGB", (orig_w, orig_h), fill_rgb)
        bg_canvas.paste(rgba_pil, mask=rgba_pil.split()[3])
        bg_canvas.save(out_buf, format="PNG", optimize=True)
        out_name = f"{stem}_bg_replaced.png"
        mime = "image/png"
        preview_img = bg_canvas

    # Keep PNG transparency in preview so checkerboard shows cleanly
    prev_thumb = preview_img.copy()
    prev_thumb.thumbnail((420, 420), Image.Resampling.LANCZOS)
    p_buf = io.BytesIO()
    prev_thumb.save(p_buf, format="PNG")
    b64 = base64.b64encode(p_buf.getvalue()).decode("ascii")
    previews = [{"label": f"{out_name} ({orig_w}x{orig_h})", "data_url": f"data:image/png;base64,{b64}"}]

    return out_buf.getvalue(), out_name, mime, {
        "dimensions": f"{orig_w}x{orig_h}",
        "mode": "Backdrop Key" if use_backdrop else "Subject Cutout",
        "background": "Transparent" if bg_color == "transparent" else bg_color,
    }, previews
