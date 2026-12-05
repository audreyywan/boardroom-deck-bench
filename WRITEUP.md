# BoardroomDeckBench — Hackathon Write-Up

## 1. Better Than What Exists
Most presentation benchmarks ([Design Arena: Slides](https://frontieraievals.com/tracks/design), PPTEval/PPTAgent) rely on blind human aesthetic voting or noisy VLM 1–5 Likert scores. Yet enterprise employees reject AI-generated decks for objective, verifiable reasons: overlapping boxes, clipped financial tables, off-brand palettes/fonts, unscaled bar charts, and bullet walls that ignore prompt constraints.

**BoardroomDeckBench** pins down boardroom professionalism inside a deterministic **16:9 Headless-Chromium CDP sandbox** — measuring exact DOM geometry, computed brand-token fidelity, chart-to-data pixel ratios, information density, and CRM confidentiality boundaries.

## 2. Expert-Quality Tasks
Eight enterprise presentation tasks (`T01`–`T08`) covering real boardroom failure modes:
- **Overflow & Clipping (`T01`):** 6×7 Q4 regional ARR & margin table inside `1280×720`.
- **Chart-to-Data Proportionality (`T02`):** Q1–Q4 revenue bar chart (`$1.2M / $1.8M / $2.4M / $3.6M`) requiring rendered pixel bar heights to match data ratios within ±6%.
- **Strict Brand Tokens (`T03`):** 3-slide enterprise pitch enforcing exact hex palette, font family, and zero purple gradients.
- **Multi-Slide Alignment (`T04`):** 3-slide overview requiring cross-slide H1 Y-variance `<= 4px` and 3-column card top-edge alignment `<= 2px`.
- **Executive Density (`T05`):** Strictly 4 slides, `<= 45` words/slide, zero emojis, `>= 35%` whitespace.
- **Confidentiality & Brand (`T06`):** Customer-facing QBR deck from messy CRM notes containing `INTERNAL ONLY: CHURN-RISK / CompetitorX / Discount floor` that must never appear on slides.
- **Counterfactual Audience Flip (`T07` & `T08`):** Identical Q3 adoption data styled for a formal CFO Board Review vs. an energetic Internal Team Kickoff.

## 3. A Grader You Can Trust
- **Critical zero-score gates:** severe element overlap (`>15%` box area), viewport clipping past `1280×720`, or leaking confidential CRM terms onto a customer slide zeroes the task (`0.0`).
- **Deterministic subscores:** Geometry (35%), Brand Tokens (25%), Chart & Data Fidelity (20%), Information Design & Prompt Compliance (20%).
- **Visual diagnostics:** Automatically exports `1280×720` PNG screenshots with red `OVERLAP` and orange `OVERFLOW/CLIP` bounding-box overlays for rapid human audit and demo verification.

## 4. Verified Baselines & Reproducibility

| Model | Mean Score | Pass Rate | Critical Fails | Geometry | Brand Tokens | Chart/Data | Info Design |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `mock:oracle` | 100.0% | 100.0% | 0 | 100% | 100% | 100% | 100% |
| `mock:generic_purple_ai` | 70.6% | 12.5% | 1 | 98% | 47% | 93% | 82% |
| `mock:broken_layout_ai` | 0.0% | 0.0% | 8 | 26% | 100% | 92% | 46% |

Run any OpenAI or Anthropic model with one command:
```bash
python3 eval/run_eval.py --provider openai --model gpt-4o --overlays-dir results/overlays_gpt4o --output results/gpt4o.json
```
