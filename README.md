# BoardroomDeckBench

**A deterministic 16:9 Headless-Chromium slide evaluation sandbox for AI presentation agents.**

Built for the **Frontier AI Evals Hackathon (Design Track)** to measure what blind aesthetic voting (Design Arena: Slides) and noisy VLM Likert scores (PPTEval) miss: **exact layout geometry, brand-token fidelity, chart-to-data proportionality, visual density, and CRM confidentiality.**

## Why 16:9 Headless Chrome Instead of `.pptx` + LibreOffice?

| Pipeline | How it works | Tradeoffs |
| --- | --- | --- |
| **`.pptx` + `python-pptx` + LibreOffice** | Generate `.pptx` XML -> `soffice --headless --convert-to pdf` -> `pdftoppm` -> PNG -> vision/OCR checks | Native PowerPoint format, **but** `python-pptx` cannot compute wrapped text height (misses text overflow unless you add OCR/vision), and LibreOffice font substitution shifts line breaks across machines. |
| **16:9 Headless Chrome CDP Sandbox (this repo)** | Render fixed `1280x720` HTML/CSS/SVG slides in headless Chrome -> query exact `getBoundingClientRect()`, `scrollHeight > clientHeight`, `getComputedStyle()`, and rendered bar heights -> draw red diagnostic overlays on PNGs | Runs in <1s per deck, zero font-substitution ambiguity, catches every single overlap/overflow/invented hex color deterministically, and produces red-box visual overlays for demos & RL self-repair. |

## Quickstart

Requirements: Python 3.10+, Chrome/Chromium, `websockets`, `Pillow`.

Run all built-in baselines and generate red-overlay diagnostic PNGs:

```bash
python3 eval/run_eval.py --provider mock --model all \
  --overlays-dir results/overlays \
  --output results/baseline_summary.json
```

Run a frontier model:

```bash
export OPENAI_API_KEY="sk-..."
python3 eval/run_eval.py --provider openai --model gpt-4o \
  --overlays-dir results/overlays_gpt4o \
  --output results/gpt4o.json

export ANTHROPIC_API_KEY="sk-ant-..."
python3 eval/run_eval.py --provider anthropic --model claude-sonnet-4-20250514 \
  --overlays-dir results/overlays_sonnet \
  --output results/sonnet.json
```

Run end-to-end sandbox tests:

```bash
python3 -m unittest discover -s tests -v
```

## Baseline Results (Verified in Headless Chrome)

| Model | Mean Score | Pass Rate | Critical Fails | Geometry | Brand Tokens | Chart/Data | Info Design |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `mock:oracle` | 100.0% | 100.0% | 0 | 100% | 100% | 100% | 100% |
| `mock:generic_purple_ai` | 70.6% | 12.5% | 1 | 98% | 47% | 93% | 82% |
| `mock:broken_layout_ai` | 0.0% | 0.0% | 8 | 26% | 100% | 92% | 85% |

## Repo Layout

- `sandbox/chrome_sandbox.py` — 16:9 Headless Chrome CDP renderer, DOM geometry/token/chart auditor, and PIL red-overlay visualizer
- `tasks/` — 8 boardroom presentation tasks (`T01`–`T08`)
- `eval/grader.py` — Deterministic grader with critical zero-score gates (`severe_overlap`, `viewport_clipping`, `confidential_leak`)
- `eval/run_eval.py` — CLI runner for `mock`, `openai`, and `anthropic`
- `baselines/mock_decks.py` — `oracle`, `generic_purple_ai`, and `broken_layout_ai` baselines
- `tests/test_sandbox.py` — End-to-end headless Chrome test suite
