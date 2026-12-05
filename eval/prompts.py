"""Prompt builder for generating 16:9 HTML slide decks from frontier LLMs."""

from __future__ import annotations

import json
from typing import Any, Dict, Tuple

SYSTEM_PROMPT = """You are an expert corporate presentation designer.
Generate a single self-contained HTML document containing 16:9 slides.

Strict HTML contract:
- Wrap each slide in `<section class="slide">` with exact CSS dimensions `width: 1280px; height: 720px; position: relative; overflow: hidden; box-sizing: border-box;`.
- Reset `html, body { margin: 0; padding: 0; }`.
- Use ONLY colors from `brand_tokens.allowed_colors` and fonts from `brand_tokens.allowed_fonts`.
- Do NOT use CSS gradients unless `brand_tokens.allow_gradients` is true.
- For bar charts, put `data-bar-label` and `data-bar-value` on each bar element and size each bar's pixel height strictly proportional to its value.
- Return ONLY raw HTML (no markdown fences, no commentary).
"""


def build_prompt(task: Dict[str, Any]) -> Tuple[str, str]:
    payload = {
        "task_id": task["task_id"],
        "prompt": task["prompt"],
        "brand_tokens": task["brand_tokens"],
        "constraints": task["constraints"],
        "chart_expectations": task.get("chart_expectations"),
    }
    user_prompt = "Build the 16:9 HTML slide deck for this specification:\n\n" + json.dumps(payload, indent=2)
    return SYSTEM_PROMPT, user_prompt
