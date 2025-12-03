from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any


def extract_fenced_json(text: str) -> dict[str, Any] | None:
    """
    Looks for a ```json ... ``` fenced block and parses it.
    Returns None if not found or invalid.
    """
    if not text:
        return None
    m = re.search(r"```json\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except Exception:
        return None


def parse_pages_spec(spec: str, max_pages: int) -> list[int]:
    """
    spec: "1" or "1,3-5" (1-indexed). Returns sorted unique 1-indexed page numbers within bounds.
    """
    chosen: set[int] = set()
    for chunk in (s.strip() for s in spec.split(",") if s.strip()):
        if "-" in chunk:
            a, b = chunk.split("-", 1)
            start = int(a.strip())
            end = int(b.strip())
            if end < start:
                start, end = end, start
            for p in range(start, end + 1):
                chosen.add(p)
        else:
            chosen.add(int(chunk))
    return sorted(p for p in chosen if 1 <= p <= max_pages)
