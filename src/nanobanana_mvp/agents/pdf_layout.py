from __future__ import annotations

from pathlib import Path
from rich import print

from nanobanana_mvp.nb_client import NanoBananaClient
from nanobanana_mvp.utils.fs import ensure_dir
from nanobanana_mvp.utils.pdf import render_pdf_pages, images_to_pdf


def run_pdf_layout(
    *,
    pdf_path: Path,
    layout_spec: str,
    out_dir: Path,
    pages_spec: str,
    dpi_scale: float,
    aspect_ratio: str,
    image_size: str,
    model: str,
    also_write_pdf: bool,
) -> dict[str, str]:
    out_dir = ensure_dir(out_dir)
    images_dir = ensure_dir(out_dir / "images")
    rendered_dir = ensure_dir(out_dir / "rendered_pages")

    pages = render_pdf_pages(pdf_path, pages_spec=pages_spec, scale=dpi_scale)
    if not pages:
        raise ValueError("No pages rendered. Check --pages and the PDF length.")

    nb = NanoBananaClient(model=model)
    output_images = []

    for page_num, page_img in pages:
        # Save rendered source (debug)
        src_path = rendered_dir / f"page_{page_num:03d}.png"
        page_img.save(src_path)

        prompt = f"""
You are a “photoshop-like” layout engine specialized in multilingual text layout.

Goal:
- Take the provided page image and produce a new layout image.
- Keep ALL original text content UNCHANGED (no translation, no paraphrase).
- Preserve meaning and as much wording as possible; if something is unreadable, keep it as-is.
- Re-layout text blocks by language/script according to the user's layout spec below.

User's new layout spec:
{layout_spec}

Hard constraints:
- Output should be a clean design (prefer white background unless spec says otherwise).
- Maintain legibility: avoid overlapping blocks.
- Keep the page roughly the same aspect ratio; add margins if needed.
- Do NOT introduce new text beyond what exists on the page (titles ok only if already present).

Nice-to-have:
- Output a brief text summary of what you changed.
"""

        res = nb.generate(
            prompt,
            image=page_img,
            aspect_ratio=aspect_ratio,
            image_size=image_size,
            want_text=True,
            want_image=True,
        )

        # Save the edited images (usually 1)
        if not res.images:
            # If no image returned, still save the page so user has something.
            out_img = images_dir / f"layout_page_{page_num:03d}_FAILED.png"
            page_img.save(out_img)
            continue

        for idx, im in enumerate(res.images, start=1):
            out_img = images_dir / f"layout_page_{page_num:03d}_{idx}.png"
            im.save(out_img)
            output_images.append(im)

        if res.text:
            (out_dir / f"layout_page_{page_num:03d}.txt").write_text(res.text, encoding="utf-8")

    pdf_out = None
    if also_write_pdf and output_images:
        pdf_out = out_dir / "layout.pdf"
        images_to_pdf(output_images, pdf_out)

    result: dict[str, str] = {"images_dir": str(images_dir)}
    if pdf_out:
        result["pdf_out"] = str(pdf_out)
    return result
