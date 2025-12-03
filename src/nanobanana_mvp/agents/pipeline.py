from __future__ import annotations

from pathlib import Path

from nanobanana_mvp.agents.pdf_layout import run_pdf_layout
from nanobanana_mvp.agents.heatmap import run_heatmap
from nanobanana_mvp.utils.fs import ensure_dir


def run_layout_then_heatmap(
    *,
    pdf_path: Path,
    pages_spec: str,
    dpi_scale: float,
    layout_spec: str,
    topic: str,
    out_dir: Path,
    aspect_ratio: str,
    image_size: str,
    model: str,
    also_write_pdf: bool,
) -> dict[str, str]:
    out_dir = ensure_dir(out_dir)
    layout_out = out_dir / "layout"
    heatmap_out = out_dir / "heatmap"

    # Step 1: PDF -> layout (images)
    layout_res = run_pdf_layout(
        pdf_path=pdf_path,
        layout_spec=layout_spec,
        out_dir=layout_out,
        pages_spec=pages_spec,
        dpi_scale=dpi_scale,
        aspect_ratio=aspect_ratio,
        image_size=image_size,
        model=model,
        also_write_pdf=also_write_pdf,
    )

    image_paths = [Path(p) for p in layout_res.get("image_paths", [])]
    if not image_paths:
        # fallback: scan the images dir
        images_dir = Path(layout_res["images_dir"])
        image_paths = sorted(images_dir.glob("*.png"))

    # Step 2: layout image(s) -> heatmap overlay per image
    for img_path in image_paths:
        per_image_out = heatmap_out / img_path.stem
        run_heatmap(
            image_path=img_path,
            topic=topic,
            out_dir=per_image_out,
            aspect_ratio=aspect_ratio,
            image_size=image_size,
            model=model,
        )

    result: dict[str, str] = {
        "layout_images_dir": str(layout_res["images_dir"]),
        "heatmap_dir": str(heatmap_out),
    }
    if layout_res.get("pdf_out"):
        result["layout_pdf"] = str(layout_res["pdf_out"])
    return result
