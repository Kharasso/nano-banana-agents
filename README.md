# Nano Banana Agentic MVP (CLI)

This repo exposes 3 simple CLI “agents” backed by Nano Banana Pro (Gemini 3 Pro Image preview):

1) `recipe`: text -> recipe markdown + generated visual (infographic/hero image)
2) `pdf-layout`: PDF -> image -> rearranged multilingual text layout (image, optional PDF)
3) `heatmap`: image with text -> overlay heatmap highlighting content relevant to a topic (+ JSON if available)

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # (Windows: .venv\Scripts\activate)
pip install -U pip
pip install -e .
