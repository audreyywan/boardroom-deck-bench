#!/usr/bin/env python3
"""CLI runner for BoardroomDeckBench using the 16:9 Headless-Chromium CDP sandbox."""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from baselines.mock_decks import generate_mock_deck
from eval.grader import DeckGrade, aggregate_deck_grades, grade_deck
from eval.prompts import build_prompt
from sandbox.chrome_sandbox import ChromeSlideSandbox


def load_tasks(tasks_dir: Path) -> List[Dict[str, Any]]:
    return [json.loads(Path(fp).read_text(encoding="utf-8")) for fp in sorted(glob.glob(str(tasks_dir / "*.json")))]


def _strip_html_fences(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\n?", "", text)
        text = re.sub(r"\n?```$", "", text).strip()
    return text


def _call_openai(model: str, sys_p: str, usr_p: str, base_url: str, api_key: str) -> str:
    url = base_url.rstrip("/") + "/chat/completions"
    body = {
        "model": model,
        "temperature": 0,
        "messages": [
            {"role": "system", "content": sys_p},
            {"role": "user", "content": usr_p},
        ],
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return _strip_html_fences(data["choices"][0]["message"]["content"])


def _call_anthropic(model: str, sys_p: str, usr_p: str, api_key: str) -> str:
    url = "https://api.anthropic.com/v1/messages"
    body = {
        "model": model,
        "max_tokens": 4096,
        "temperature": 0,
        "system": sys_p,
        "messages": [{"role": "user", "content": usr_p}],
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    content = "".join(b.get("text", "") for b in data.get("content", []))
    return _strip_html_fences(content)


def evaluate_model(
    provider: str,
    model: str,
    tasks: List[Dict[str, Any]],
    sandbox: ChromeSlideSandbox,
    base_url: str = "https://api.openai.com/v1",
    overlays_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    grades: List[DeckGrade] = []
    records: List[Dict[str, Any]] = []

    for task in tasks:
        if provider == "mock":
            html = generate_mock_deck(model, task)
        elif provider == "openai":
            key = os.environ.get("OPENAI_API_KEY", "")
            if not key:
                raise RuntimeError("OPENAI_API_KEY is required for provider=openai")
            sys_p, usr_p = build_prompt(task)
            html = _call_openai(model, sys_p, usr_p, base_url=base_url, api_key=key)
        elif provider == "anthropic":
            key = os.environ.get("ANTHROPIC_API_KEY", "")
            if not key:
                raise RuntimeError("ANTHROPIC_API_KEY is required for provider=anthropic")
            sys_p, usr_p = build_prompt(task)
            html = _call_anthropic(model, sys_p, usr_p, api_key=key)
        else:
            raise ValueError(f"Unsupported provider: {provider}")

        audits, overlay_paths = sandbox.audit_deck(
            html,
            capture_overlays_dir=overlays_dir,
            overlay_prefix=f"{model}_{task['task_id']}",
        )
        grade = grade_deck(task, audits)
        grades.append(grade)
        records.append({"grade": grade.to_dict(), "overlays": overlay_paths})

    return {
        "provider": provider,
        "model": model,
        "summary": aggregate_deck_grades(grades),
        "results": records,
    }


def format_markdown_table(reports: List[Dict[str, Any]]) -> str:
    lines = [
        "| Model | Mean Score | Pass Rate | Critical Fails | Geometry | Brand Tokens | Chart/Data | Info Design |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in reports:
        s = r["summary"]
        lines.append(
            f"| `{r['provider']}:{r['model']}` | {s['mean_score']*100:.1f}% | {s['pass_rate']*100:.1f}% "
            f"| {s['critical_failure_count']} | {s['mean_geometry']*100:.0f}% | {s['mean_brand_tokens']*100:.0f}% "
            f"| {s['mean_chart_and_data']*100:.0f}% | {s['mean_info_design']*100:.0f}% |"
        )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run BoardroomDeckBench")
    parser.add_argument("--provider", default="mock", choices=["mock", "openai", "anthropic"])
    parser.add_argument("--model", default="all", help="Model name or 'all' for mock baselines")
    parser.add_argument("--tasks-dir", default=str(REPO_ROOT / "tasks"))
    parser.add_argument("--base-url", default=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"))
    parser.add_argument("--overlays-dir", default=None, help="Directory to save annotated slide PNGs")
    parser.add_argument("--output", default=None, help="Optional JSON results path")
    args = parser.parse_args()

    tasks = load_tasks(Path(args.tasks_dir))
    overlays = Path(args.overlays_dir) if args.overlays_dir else None

    with ChromeSlideSandbox() as sandbox:
        if args.provider == "mock" and args.model == "all":
            models = ["oracle", "generic_purple_ai", "broken_layout_ai"]
            reports = [evaluate_model("mock", m, tasks, sandbox, overlays_dir=overlays) for m in models]
        else:
            reports = [
                evaluate_model(args.provider, args.model, tasks, sandbox, base_url=args.base_url, overlays_dir=overlays)
            ]

    print(format_markdown_table(reports))

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(reports if len(reports) > 1 else reports[0], indent=2), encoding="utf-8")
        print(f"\nSaved results to {out_path}")


if __name__ == "__main__":
    main()
