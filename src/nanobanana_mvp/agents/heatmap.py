from __future__ import annotations

from pathlib import Path
import json
from PIL import Image

from nanobanana_mvp.nb_client import NanoBananaClient
from nanobanana_mvp.utils.fs import ensure_dir
from nanobanana_mvp.utils.parsing import extract_fenced_json


def run_heatmap(
    *,
    image_path: Path,
    topic: str,
    out_dir: Path,
    aspect_ratio: str,
    image_size: str,
    model: str,
) -> dict[str, str]:
    out_dir = ensure_dir(out_dir)
    images_dir = ensure_dir(out_dir / "images")

    img = Image.open(image_path)

    prompt = f"""
You are an information retrieval visualizer.

Task:
- Identify the words/phrases/sections in the provided image that are MOST relevant to this topic:
  TOPIC: {topic}

Deliverables:
1) Generate an edited version of the image with a *heatmap overlay*:
   - Use semi-transparent highlights: red = highest relevance, yellow = medium.
   - Do not fully obscure the underlying text; keep it readable.
   - Prefer highlighting *specific* clauses/phrases, not entire page.
2) Also output JSON in a fenced block (```json ... ```). Schema:

{{
  "topic": "...",
  "highlights": [
    {{
      "quote": "exact text snippet from the image (best effort)",
      "reason": "why it matters for the topic",
      "score": 0.0-1.0,
      "bbox_norm": [x0, y0, x1, y1]  // normalized to 0..1 relative to image width/height, best effort
    }}
  ]
}}

Rules:
- The JSON must be valid.
- The quote should match what’s visible (best effort).
- bbox_norm can be approximate; it's fine.
"""

    nb = NanoBananaClient(model=model)
    res = nb.generate(
        prompt,
        image=img,
        aspect_ratio=aspect_ratio,
        image_size=image_size,
        want_text=True,
        want_image=True,
        temperature=0.1,
    )

    # Save overlay image(s)
    for idx, im in enumerate(res.images, start=1):
        im.save(images_dir / f"heatmap_{idx}.png")

    highlights_json_path = None
    parsed = extract_fenced_json(res.text or "")
    if parsed:
        highlights_json_path = out_dir / "highlights.json"
        highlights_json_path.write_text(json.dumps(parsed, ensure_ascii=False, indent=2), encoding="utf-8")
    else:
        # Save raw text for debugging
        (out_dir / "model_output.txt").write_text(res.text or "", encoding="utf-8")

    result: dict[str, str] = {"images_dir": str(images_dir)}
    if highlights_json_path:
        result["highlights_json"] = str(highlights_json_path)
    return result
