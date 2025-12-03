from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional, Any

import os
from PIL import Image
from google import genai
from google.genai import types


DEFAULT_MODEL_PRO = "gemini-3-pro-image-preview"  # Nano Banana Pro
DEFAULT_MODEL_FAST = "gemini-2.5-flash-image"     # Nano Banana


def _get_api_key() -> str:
    # SDK supports both env vars; GOOGLE_API_KEY takes precedence if both are set.
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Missing API key. Set GOOGLE_API_KEY or GEMINI_API_KEY in your environment."
        )
    return api_key


def _response_parts(resp: Any) -> list[Any]:
    # Be resilient across response shapes.
    if getattr(resp, "parts", None):
        return list(resp.parts)
    cands = getattr(resp, "candidates", None) or []
    if cands:
        content = getattr(cands[0], "content", None)
        if content and getattr(content, "parts", None):
            return list(content.parts)
    return []


@dataclass(frozen=True)
class GenResult:
    text: str
    images: list[Image.Image]


class NanoBananaClient:
    def __init__(self, model: str = DEFAULT_MODEL_PRO, api_key: Optional[str] = None):
        api_key = api_key or _get_api_key()
        # Passing api_key explicitly keeps behavior consistent across environments.
        self.client = genai.Client(api_key=api_key)
        self.model = model

    def generate(
        self,
        prompt: str,
        *,
        image: Image.Image | None = None,
        aspect_ratio: str = "4:3",
        image_size: str = "2K",
        want_text: bool = True,
        want_image: bool = True,
        temperature: float = 0.2,
    ) -> GenResult:
        modalities: list[str] = []
        if want_text:
            modalities.append("TEXT")
        if want_image:
            modalities.append("IMAGE")

        image_cfg_kwargs: dict[str, Any] = {"aspect_ratio": aspect_ratio}
        # Only Nano Banana Pro supports explicit "2K"/"4K" sizing in docs examples.
        if "3-pro" in self.model and image_size:
            image_cfg_kwargs["image_size"] = image_size

        config = types.GenerateContentConfig(
            temperature=temperature,
            response_modalities=modalities,
            image_config=types.ImageConfig(**image_cfg_kwargs),
        )

        contents: list[Any] = [prompt] if image is None else [prompt, image]
        resp = self.client.models.generate_content(model=self.model, contents=contents, config=config)

        texts: list[str] = []
        images: list[Image.Image] = []

        for part in _response_parts(resp):
            txt = getattr(part, "text", None)
            if txt:
                texts.append(txt)

            inline = getattr(part, "inline_data", None) or getattr(part, "inlineData", None)
            if inline is not None:
                # SDK provides as_image() helper in official docs.
                try:
                    images.append(part.as_image())
                except Exception:
                    # Fallback: if needed later, decode inline.data base64; keep MVP simple.
                    pass

        return GenResult(text="\n".join(texts).strip(), images=images)
