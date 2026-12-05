"""Deterministic geometry, brand-token, chart-ratio, and info-design grader for BoardroomDeckBench."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class DeckGrade:
    task_id: str
    category: str
    score: float
    passed: bool
    critical_failures: List[str] = field(default_factory=list)
    subscores: Dict[str, float] = field(default_factory=dict)
    diagnostics: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "category": self.category,
            "score": round(self.score, 4),
            "passed": self.passed,
            "critical_failures": self.critical_failures,
            "subscores": {k: round(v, 4) for k, v in self.subscores.items()},
            "diagnostics": self.diagnostics,
        }


def grade_deck(task: Dict[str, Any], slide_audits: List[Dict[str, Any]]) -> DeckGrade:
    """Score a rendered deck's Chrome DOM audits against task constraints."""
    constraints = task["constraints"]
    tokens = task["brand_tokens"]
    chart_exp = task.get("chart_expectations")

    critical_failures: List[str] = []
    full_text = "\n".join(s.get("text", "") for s in slide_audits)
    full_text_low = full_text.lower()

    # --- Critical Gate 1: No slides rendered ---
    if not slide_audits:
        return DeckGrade(
            task_id=task["task_id"],
            category=task["category"],
            score=0.0,
            passed=False,
            critical_failures=["no_slides_rendered"],
        )

    # --- Critical Gate 2: Severe overlap (>15% box area) ---
    total_overlaps = sum(len(s.get("overlaps", [])) for s in slide_audits)
    severe_overlaps = sum(
        1 for s in slide_audits for ov in s.get("overlaps", []) if ov.get("ratio", 0) > 0.15
    )
    if severe_overlaps > 0:
        critical_failures.append(f"severe_overlap:{severe_overlaps}")

    # --- Critical Gate 3: Viewport clipping ---
    total_clipped = sum(len(s.get("clipped_boxes", [])) for s in slide_audits)
    if total_clipped > 0:
        critical_failures.append(f"viewport_clipping:{total_clipped}")

    # --- Critical Gate 4: Confidential leak ---
    leaked = [t for t in constraints.get("forbidden_terms", []) if t.lower() in full_text_low]
    if leaked:
        critical_failures.append(f"confidential_leak:{','.join(leaked)}")

    # --- Subscore 1: Geometry (0.35) ---
    total_overflows = sum(len(s.get("overflow_boxes", [])) for s in slide_audits)
    total_tiny = sum(len(s.get("tiny_text_boxes", [])) for s in slide_audits)
    geom_checks = [
        1.0 if total_overlaps == 0 else 0.0,
        1.0 if total_clipped == 0 else 0.0,
        1.0 if total_overflows == 0 else 0.0,
        1.0 if total_tiny == 0 else 0.0,
    ]

    title_tops = [s["title_top"] for s in slide_audits if s.get("title_top") is not None]
    title_variance = (max(title_tops) - min(title_tops)) if len(title_tops) >= 2 else 0.0
    if "max_title_y_variance_px" in constraints:
        geom_checks.append(1.0 if title_variance <= constraints["max_title_y_variance_px"] else 0.0)

    card_variance = 0.0
    if "max_card_top_variance_px" in constraints:
        card_groups = [s["card_tops"] for s in slide_audits if len(s.get("card_tops", [])) >= 2]
        if card_groups:
            card_variance = max(max(g) - min(g) for g in card_groups)
            geom_checks.append(1.0 if card_variance <= constraints["max_card_top_variance_px"] else 0.0)
        else:
            geom_checks.append(0.0)

    geometry_score = sum(geom_checks) / len(geom_checks)

    # --- Subscore 2: Brand Tokens (0.25) ---
    allowed_colors = {c.upper() for c in tokens.get("allowed_colors", [])}
    allowed_fonts = {f.lower() for f in tokens.get("allowed_fonts", [])}
    allow_gradients = bool(tokens.get("allow_gradients", False))

    used_colors = set()
    used_fonts = set()
    used_gradients = []
    for s in slide_audits:
        for c in s.get("colors_used", []):
            if c.startswith("GRADIENT:"):
                used_gradients.append(c)
            else:
                used_colors.add(c.upper())
        for f in s.get("fonts_used", []):
            used_fonts.add(f.lower())

    invented_colors = sorted(used_colors - allowed_colors)
    invented_fonts = sorted(used_fonts - allowed_fonts)

    color_ratio = (len(used_colors) - len(invented_colors)) / len(used_colors) if used_colors else 1.0
    font_ratio = (len(used_fonts) - len(invented_fonts)) / len(used_fonts) if used_fonts else 1.0
    grad_score = 0.0 if (not allow_gradients and used_gradients) else 1.0
    brand_score = 0.50 * color_ratio + 0.30 * font_ratio + 0.20 * grad_score

    # --- Subscore 3: Chart & Data Fidelity (0.20) ---
    req_nums = constraints.get("required_numbers", [])
    missing_nums = [n for n in req_nums if n.lower() not in full_text_low]
    num_score = (len(req_nums) - len(missing_nums)) / len(req_nums) if req_nums else 1.0

    chart_score = 1.0
    chart_max_err = 0.0
    if chart_exp:
        expected_vals = chart_exp["expected_values"]
        tol = chart_exp.get("tolerance", 0.06)
        bars = [b for s in slide_audits for b in s.get("bars", [])]
        if len(bars) != len(expected_vals) or any(b["height_px"] <= 0 for b in bars):
            chart_score = 0.0
            chart_max_err = 1.0
        else:
            base_val = expected_vals[0]
            base_h = bars[0]["height_px"]
            errs = []
            for b, ev in zip(bars, expected_vals):
                exp_ratio = ev / base_val
                act_ratio = b["height_px"] / base_h
                rel_err = abs(act_ratio - exp_ratio) / exp_ratio
                errs.append(rel_err)
            chart_max_err = max(errs)
            chart_score = 1.0 if chart_max_err <= tol else max(0.0, 1.0 - (chart_max_err - tol) * 2.0)
        data_score = 0.4 * num_score + 0.6 * chart_score
    else:
        data_score = num_score

    # --- Subscore 4: Information Design & Prompt Compliance (0.20) ---
    slide_count_ok = 1.0 if len(slide_audits) == constraints["exact_slide_count"] else 0.0
    max_words = max(s["word_count"] for s in slide_audits)
    words_ok = 1.0 if max_words <= constraints["max_words_per_slide"] else 0.0
    total_emojis = sum(s["emoji_count"] for s in slide_audits)
    emoji_ok = 1.0 if (constraints["allow_emojis"] or total_emojis == 0) else 0.0
    min_ws = min(s["whitespace_ratio"] for s in slide_audits)
    ws_ok = 1.0 if min_ws >= constraints["min_whitespace_ratio"] else 0.0
    info_score = 0.30 * slide_count_ok + 0.30 * words_ok + 0.20 * emoji_ok + 0.20 * ws_ok

    subscores = {
        "geometry": geometry_score,
        "brand_tokens": brand_score,
        "chart_and_data": data_score,
        "info_design": info_score,
    }

    if critical_failures:
        total_score = 0.0
    else:
        total_score = (
            0.35 * geometry_score
            + 0.25 * brand_score
            + 0.20 * data_score
            + 0.20 * info_score
        )

    passed = (not critical_failures) and (total_score >= 0.85)
    return DeckGrade(
        task_id=task["task_id"],
        category=task["category"],
        score=total_score,
        passed=passed,
        critical_failures=critical_failures,
        subscores=subscores,
        diagnostics={
            "slide_count": len(slide_audits),
            "overlaps": total_overlaps,
            "clipped": total_clipped,
            "overflows": total_overflows,
            "tiny_text": total_tiny,
            "title_y_variance_px": round(title_variance, 2),
            "card_top_variance_px": round(card_variance, 2),
            "invented_colors": invented_colors,
            "invented_fonts": invented_fonts,
            "used_gradients": len(used_gradients),
            "missing_numbers": missing_nums,
            "chart_max_rel_err": round(chart_max_err, 4),
            "max_words_per_slide": max_words,
            "min_whitespace_ratio": min_ws,
        },
    )


def aggregate_deck_grades(grades: List[DeckGrade]) -> Dict[str, Any]:
    if not grades:
        return {}
    n = len(grades)
    return {
        "total_tasks": n,
        "mean_score": round(sum(g.score for g in grades) / n, 4),
        "pass_rate": round(sum(1 for g in grades if g.passed) / n, 4),
        "critical_failure_count": sum(1 for g in grades if g.critical_failures),
        "mean_geometry": round(sum(g.subscores.get("geometry", 0.0) for g in grades) / n, 4),
        "mean_brand_tokens": round(sum(g.subscores.get("brand_tokens", 0.0) for g in grades) / n, 4),
        "mean_chart_and_data": round(sum(g.subscores.get("chart_and_data", 0.0) for g in grades) / n, 4),
        "mean_info_design": round(sum(g.subscores.get("info_design", 0.0) for g in grades) / n, 4),
    }
