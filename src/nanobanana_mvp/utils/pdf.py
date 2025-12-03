from __future__ import annotations

from pathlib import Path
from typing import List

import pypdfium2 as pdfium
from PIL import Image

from nanobanana_mvp.utils.parsing import parse_pages_spec


def render_pdf_pages(pdf_path: Path, pages_spec: str = "1", scale: float = 2.0) -> list[tuple[int, Image.Image]]:
    """
    Renders selected PDF pages to PIL images (page numbers are 1-indexed).
    scale: higher = sharper but slower/larger.
    """
    doc = pdfium.PdfDocument(str(pdf_path))
    max_pages = len(doc)
    pages = parse_pages_spec(pages_spec, max_pages=max_pages)
    out: list[tuple[int, Image.Image]] = []

    for page_num in pages:
        page = doc.get_page(page_num - 1)
        bitmap = page.render(scale=scale)
        pil = bitmap.to_pil()
        out.append((page_num, pil))
        page.close()

    doc.close()
    return out


def images_to_pdf(images: list[Image.Image], out_pdf: Path) -> None:
    """
    Very simple image->PDF using Pillow.
    """
    if not images:
        raise ValueError("No images to write.")
    rgb = []
    for im in images:
        if im.mode != "RGB":
            rgb.append(im.convert("RGB"))
        else:
            rgb.append(im)
    first, rest = rgb[0], rgb[1:]
    first.save(str(out_pdf), save_all=True, append_images=rest)
