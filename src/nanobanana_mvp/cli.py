from __future__ import annotations

from pathlib import Path
import typer
from rich import print

from nanobanana_mvp.agents.recipe import run_recipe
from nanobanana_mvp.agents.pdf_layout import run_pdf_layout
from nanobanana_mvp.agents.heatmap import run_heatmap
from nanobanana_mvp.agents.pipeline import run_layout_then_heatmap


app = typer.Typer(
    name="nb",
    help="Agentic MVP CLI using Nano Banana Pro: recipes, PDF text layout, heatmaps.",
    add_completion=False,
)


@app.command("recipe")
def recipe_cmd(
    ingredients: str = typer.Option(..., "--ingredients", "-i", help="What you have on-hand."),
    constraints: str = typer.Option("", "--constraints", "-c", help="Dietary constraints, dislikes, etc."),
    cuisine: str = typer.Option("", "--cuisine", help="Optional cuisine direction."),
    servings: int = typer.Option(2, "--servings", min=1),
    out: Path = typer.Option(Path("out/recipe"), "--out", "-o", help="Output folder."),
    aspect: str = typer.Option("4:3", "--aspect", help='e.g. "1:1", "4:3", "16:9"'),
    image_size: str = typer.Option("2K", "--image-size", help='Nano Banana Pro sizes, e.g. "2K" or "4K".'),
    model: str = typer.Option("gemini-3-pro-image-preview", "--model", help="Image model id."),
):
    """
    Generate a recipe + a visual (infographic/hero image) from your ingredients.
    """
    out_dir = out
    result = run_recipe(
        ingredients=ingredients,
        constraints=constraints,
        cuisine=cuisine,
        servings=servings,
        out_dir=out_dir,
        aspect_ratio=aspect,
        image_size=image_size,
        model=model,
    )
    print(f"[green]Done.[/green] Wrote:\n- {result['recipe_md']}\n- {result['images_dir']}")


@app.command("pdf-layout")
def pdf_layout_cmd(
    pdf: Path = typer.Argument(..., exists=True, dir_okay=False, help="Input PDF"),
    layout: str = typer.Option(..., "--layout", "-l", help="Describe the desired new layout."),
    out: Path = typer.Option(Path("out/layout"), "--out", "-o", help="Output folder."),
    pages: str = typer.Option("1", "--pages", help='Pages spec like "1" or "1,3-5".'),
    dpi_scale: float = typer.Option(2.0, "--scale", help="Render scale for PDF->image (quality vs speed)."),
    to_pdf: bool = typer.Option(False, "--pdf", help="Also write a PDF made from the generated images."),
    aspect: str = typer.Option("4:3", "--aspect", help='e.g. "1:1", "4:3", "16:9"'),
    image_size: str = typer.Option("2K", "--image-size", help='Nano Banana Pro sizes, e.g. "2K" or "4K".'),
    model: str = typer.Option("gemini-3-pro-image-preview", "--model", help="Image model id."),
):
    """
    Render PDF pages -> edit images by rearranging multilingual text blocks per your layout instructions.
    """
    result = run_pdf_layout(
        pdf_path=pdf,
        layout_spec=layout,
        out_dir=out,
        pages_spec=pages,
        dpi_scale=dpi_scale,
        aspect_ratio=aspect,
        image_size=image_size,
        model=model,
        also_write_pdf=to_pdf,
    )
    print(f"[green]Done.[/green] Wrote:\n- {result['images_dir']}")
    if result.get("pdf_out"):
        print(f"- {result['pdf_out']}")


@app.command("heatmap")
def heatmap_cmd(
    image: Path = typer.Argument(..., exists=True, dir_okay=False, help="Input image"),
    topic: str = typer.Option(..., "--topic", "-t", help="What to highlight relevance for."),
    out: Path = typer.Option(Path("out/heatmap"), "--out", "-o", help="Output folder."),
    aspect: str = typer.Option("4:3", "--aspect", help='e.g. "1:1", "4:3", "16:9"'),
    image_size: str = typer.Option("2K", "--image-size", help='Nano Banana Pro sizes, e.g. "2K" or "4K".'),
    model: str = typer.Option("gemini-3-pro-image-preview", "--model", help="Image model id."),
):
    """
    Overlay a heatmap on an image-with-text to highlight what’s most relevant to a topic.
    """
    result = run_heatmap(
        image_path=image,
        topic=topic,
        out_dir=out,
        aspect_ratio=aspect,
        image_size=image_size,
        model=model,
    )
    print(f"[green]Done.[/green] Wrote:\n- {result['images_dir']}")
    if result.get("highlights_json"):
        print(f"- {result['highlights_json']}")


@app.command("layout-heatmap")
def layout_heatmap_cmd(
    pdf: Path = typer.Argument(..., exists=True, dir_okay=False, help="Input PDF"),
    layout: str = typer.Option(..., "--layout", "-l", help="Describe the desired new layout."),
    topic: str = typer.Option(..., "--topic", "-t", help="Topic to highlight after layout."),
    out: Path = typer.Option(Path("out/pipeline"), "--out", "-o", help="Output folder."),
    pages: str = typer.Option("1", "--pages", help='Pages spec like "1" or "1,3-5".'),
    dpi_scale: float = typer.Option(2.0, "--scale", help="Render scale for PDF->image (quality vs speed)."),
    to_pdf: bool = typer.Option(False, "--pdf", help="Also write a PDF made from the layout images."),
    aspect: str = typer.Option("4:3", "--aspect", help='e.g. "1:1", "4:3", "16:9"'),
    image_size: str = typer.Option("2K", "--image-size", help='Nano Banana Pro sizes, e.g. "2K" or "4K".'),
    model: str = typer.Option("gemini-3-pro-image-preview", "--model", help="Image model id."),
):
    """
    Pipeline: PDF -> (photoshop layout) -> (heatmap overlay).
    """
    result = run_layout_then_heatmap(
        pdf_path=pdf,
        pages_spec=pages,
        dpi_scale=dpi_scale,
        layout_spec=layout,
        topic=topic,
        out_dir=out,
        aspect_ratio=aspect,
        image_size=image_size,
        model=model,
        also_write_pdf=to_pdf,
    )
    print("[green]Done.[/green]")
    print(f"- Layout images: {result['layout_images_dir']}")
    print(f"- Heatmap outputs: {result['heatmap_dir']}")
    if result.get("layout_pdf"):
        print(f"- Layout PDF: {result['layout_pdf']}")


if __name__ == "__main__":
    app()
