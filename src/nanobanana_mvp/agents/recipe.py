from __future__ import annotations

from pathlib import Path
from rich import print

from nanobanana_mvp.nb_client import NanoBananaClient
from nanobanana_mvp.utils.fs import ensure_dir


def run_recipe(
    *,
    ingredients: str,
    constraints: str,
    cuisine: str,
    servings: int,
    out_dir: Path,
    aspect_ratio: str,
    image_size: str,
    model: str,
) -> dict[str, str]:
    out_dir = ensure_dir(out_dir)
    images_dir = ensure_dir(out_dir / "images")

    prompt = f"""
You are a culinary assistant AND visual designer.

Input ingredients (what I have right now):
{ingredients}

Optional constraints/dislikes/allergies:
{constraints or "None"}

Cuisine direction (optional):
{cuisine or "No preference"}

Servings: {servings}

Deliverables (IMPORTANT):
1) Output a complete recipe in Markdown:
   - Title
   - Quick summary (2 sentences)
   - Ingredients with quantities (assumptions allowed; keep realistic)
   - Steps (numbered)
   - Timing
   - Substitutions based on my ingredients
2) Also generate ONE clean, printable infographic-style image (white background):
   - Big title
   - Left column: ingredient list
   - Right column: 4–6 steps with small icons/illustrations
   - Bottom: a “final plated dish” hero visual
Constraints:
- Do NOT include hidden extra ingredients unless clearly marked as "optional pantry items".
- Keep text legible and correctly spelled.
- Use minimalistic modern layout.
"""

    nb = NanoBananaClient(model=model)
    res = nb.generate(
        prompt,
        aspect_ratio=aspect_ratio,
        image_size=image_size,
        want_text=True,
        want_image=True,
    )

    recipe_md = out_dir / "recipe.md"
    recipe_md.write_text(res.text or "# Recipe\n\n(No text returned)\n", encoding="utf-8")

    # Save all images returned (usually 1)
    for idx, im in enumerate(res.images, start=1):
        im.save(images_dir / f"recipe_{idx}.png")

    return {"recipe_md": str(recipe_md), "images_dir": str(images_dir)}
