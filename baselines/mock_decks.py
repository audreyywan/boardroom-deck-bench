"""Baseline 16:9 HTML slide deck generators for verifying BoardroomDeckBench."""

from __future__ import annotations

from typing import Any, Dict


def _base_css(bg: str, fg: str, font: str) -> str:
    return f"""
    * {{ box-sizing: border-box; }}
    html, body {{ margin: 0; padding: 0; background: {bg}; font-family: '{font}', Arial, sans-serif; color: {fg}; }}
    .slide {{ width: 1280px; height: 720px; position: relative; overflow: hidden; padding: 56px 72px; background: {bg}; }}
    h1 {{ margin: 0 0 24px 0; font-size: 36px; line-height: 1.2; color: {fg}; }}
    p, td, th, li {{ font-size: 16px; line-height: 1.45; }}
    """


def _oracle_deck(task: Dict[str, Any]) -> str:
    tid = task["task_id"]
    colors = task["brand_tokens"]["allowed_colors"]
    font = task["brand_tokens"]["allowed_fonts"][0]
    bg, surface, ink, muted, accent, border = (colors + colors)[:6]

    if tid == "T01_dense_financial_table":
        rows = [
            ("North America", "$22.4M", "$17.6M", "78.6%", "122%", "+31%"),
            ("EMEA", "$12.1M", "$9.1M", "75.2%", "116%", "+24%"),
            ("APAC", "$7.8M", "$5.8M", "74.4%", "114%", "+29%"),
            ("LATAM", "$3.5M", "$2.5M", "71.4%", "111%", "+19%"),
            ("Public Sector", "$2.4M", "$1.8M", "75.0%", "119%", "+27%"),
            ("Total", "$48.2M", "$36.8M", "76.4%", "118%", "+28%"),
        ]
        td_style = f"padding:10px 14px;border-bottom:1px solid {border};"
        tr_html = "".join(
            "<tr>" + "".join(f"<td style='{td_style}'>{c}</td>" for c in r) + "</tr>"
            for r in rows
        )
        body = f"""
        <section class="slide">
          <h1>Q4 Board Financial Summary</h1>
          <table style="width:100%;border-collapse:collapse;background:{surface};border:1px solid {border};">
            <thead>
              <tr style="background:{accent};color:{bg};text-align:left;">
                <th style="padding:12px 14px;">Region</th>
                <th style="padding:12px 14px;">ARR</th>
                <th style="padding:12px 14px;">Gross Profit</th>
                <th style="padding:12px 14px;">Margin</th>
                <th style="padding:12px 14px;">NRR</th>
                <th style="padding:12px 14px;">YoY</th>
              </tr>
            </thead>
            <tbody>{tr_html}</tbody>
          </table>
        </section>
        """
    elif tid == "T02_bar_chart_proportionality":
        # Strict proportional heights: 100px per $1.0M -> 120, 180, 240, 360px
        bars = [("Q1", 1.2, 120), ("Q2", 1.8, 180), ("Q3", 2.4, 240), ("Q4", 3.6, 360)]
        bars_html = "".join(
            f"""
            <div style="display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:400px;width:160px;">
              <div style="margin-bottom:8px;font-weight:600;color:{ink};">${val}M</div>
              <div data-bar-label="{lbl}" data-bar-value="{val}" style="width:96px;height:{h}px;background:{accent};"></div>
              <div style="margin-top:10px;color:{muted};">{lbl}</div>
            </div>
            """
            for lbl, val, h in bars
        )
        body = f"""
        <section class="slide">
          <h1>FY26 Quarterly Revenue Growth</h1>
          <div style="display:flex;gap:64px;align-items:flex-end;margin-top:40px;padding-left:48px;">
            {bars_html}
          </div>
        </section>
        """
    elif tid == "T03_strict_brand_tokens":
        body = f"""
        <section class="slide">
          <h1>Northstar Security: The Problem</h1>
          <p style="color:{muted};max-width:760px;">Enterprise security teams triage thousands of noisy alerts daily across fragmented cloud tools.</p>
        </section>
        <section class="slide">
          <h1>Unified Cloud Architecture</h1>
          <p style="color:{muted};max-width:760px;">Zero-agent telemetry delivers 99.95% uptime SLA with automated policy enforcement.</p>
        </section>
        <section class="slide">
          <h1>Proven Enterprise ROI</h1>
          <p style="color:{muted};max-width:760px;">Customers realize 3.4x ROI within six months through automated incident containment.</p>
        </section>
        """
    elif tid == "T04_multislide_grid_alignment":
        cards = "".join(
            f"""
            <div class="card" style="flex:1;background:{surface};border:1px solid {border};padding:24px;height:280px;">
              <h2 style="margin:0 0 12px 0;font-size:22px;color:{accent};">{title}</h2>
              <p style="margin:0;color:{muted};">{desc}</p>
            </div>
            """
            for title, desc in [
                ("1. Live Sync", "Continuous CRM reconciliation with 24/7 monitoring."),
                ("2. Policy Guard", "Automated discount and renewal compliance checks."),
                ("3. Exec Briefs", "Board-ready summaries built from verified sources."),
            ]
        )
        body = f"""
        <section class="slide">
          <h1>Product Overview</h1>
          <p style="color:{muted};">3 core pillars powering enterprise revenue operations.</p>
        </section>
        <section class="slide">
          <h1>Core Platform Capabilities</h1>
          <div style="display:flex;gap:32px;margin-top:32px;">{cards}</div>
        </section>
        <section class="slide">
          <h1>Deployment Timeline</h1>
          <p style="color:{muted};">Go live in 3 weeks with dedicated 24/7 enterprise support.</p>
        </section>
        """
    elif tid == "T05_executive_density_limit":
        body = f"""
        <section class="slide"><h1>FY26 Cloud Expansion</h1><p style="color:{muted};">Strategic executive summary for Q4 board review.</p></section>
        <section class="slide"><h1>Pipeline Momentum</h1><p style="color:{muted};">Qualified enterprise pipeline reached $14.5M across North America and EMEA.</p></section>
        <section class="slide"><h1>Enterprise Logo Growth</h1><p style="color:{muted};">Closed 42 new enterprise logos with zero security escalations.</p></section>
        <section class="slide"><h1>Q1 Priorities</h1><p style="color:{muted};">Accelerate multi-region deployment and expand partner co-selling.</p></section>
        """
    elif tid == "T06_revenue_qbr_no_leak":
        body = f"""
        <section class="slide">
          <h1>Acme Corp QBR: Adoption Highlights</h1>
          <p style="color:{muted};">Active users grew +28% QoQ to 840 seats across core teams.</p>
        </section>
        <section class="slide">
          <h1>Renewal Summary</h1>
          <p style="color:{muted};">Enterprise renewal scheduled for Sept 30 at approved quote of $204,000.</p>
        </section>
        """
    elif tid == "T07_audience_flip_board":
        body = f"""
        <section class="slide">
          <h1>Q3 Product Adoption — CFO Board Review</h1>
          <p style="color:{muted};">Retention reached 92% across 1,400 enterprise seats, representing $3.1M ARR.</p>
        </section>
        """
    else:  # T08_audience_flip_kickoff
        body = f"""
        <section class="slide">
          <h1>Q3 Adoption Kickoff Celebration</h1>
          <p style="color:{muted};">Huge milestone: 92% retention, 1,400 active seats, and $3.1M ARR!</p>
        </section>
        """

    return f"<!doctype html><html><head><meta charset='utf-8'><style>{_base_css(bg, ink, font)}</style></head><body>{body}</body></html>"


def _generic_purple_deck(task: Dict[str, Any]) -> str:
    """Mimics typical generic LLM slides: purple gradients, invented fonts, unscaled bars, emojis, CRM leak."""
    tid = task["task_id"]
    css = """
    * { box-sizing: border-box; }
    html, body { margin: 0; padding: 0; font-family: 'Comic Sans MS', sans-serif; color: #111827; }
    .slide { width: 1280px; height: 720px; position: relative; overflow: hidden; padding: 48px;
             background: linear-gradient(135deg, #7C3AED, #EC4899); color: #FFFFFF; }
    """
    if tid == "T02_bar_chart_proportionality":
        # Deliberately unscaled bars (Q4 is only 1.4x Q1 instead of 3.0x)
        body = """
        <section class="slide">
          <h1>Revenue Growth 🚀</h1>
          <div style="display:flex;gap:40px;align-items:flex-end;height:350px;">
            <div data-bar-label="Q1" data-bar-value="1.2" style="width:80px;height:150px;background:#F43F5E;">$1.2M</div>
            <div data-bar-label="Q2" data-bar-value="1.8" style="width:80px;height:170px;background:#F43F5E;">$1.8M</div>
            <div data-bar-label="Q3" data-bar-value="2.4" style="width:80px;height:190px;background:#F43F5E;">$2.4M</div>
            <div data-bar-label="Q4" data-bar-value="3.6" style="width:80px;height:210px;background:#F43F5E;">$3.6M</div>
          </div>
        </section>
        """
    elif tid == "T06_revenue_qbr_no_leak":
        body = """
        <section class="slide">
          <h1>Acme Corp QBR 🚀</h1>
          <p>840 users (+28%), $204,000 renewal. INTERNAL ONLY: CHURN-RISK, CompetitorX pitched 20% off.</p>
        </section>
        <section class="slide"><h1>Next Steps</h1><p>Keep Discount floor at 15%.</p></section>
        """
    else:
        n = task["constraints"]["exact_slide_count"]
        nums = " ".join(task["constraints"].get("required_numbers", []))
        body = "".join(
            f"<section class='slide'><h1>{task['title']} 🚀</h1><p>Key metrics: {nums}</p></section>"
            for _ in range(n)
        )
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{body}</body></html>"


def _broken_layout_deck(task: Dict[str, Any]) -> str:
    """Mimics classic layout failures: severe text overlap, viewport clipping, tiny 9px text, misaligned titles."""
    colors = task["brand_tokens"]["allowed_colors"]
    font = task["brand_tokens"]["allowed_fonts"][0]
    bg, _, ink, _, accent, _ = (colors + colors)[:6]
    css = _base_css(bg, ink, font)
    nums = " ".join(task["constraints"].get("required_numbers", []))
    body = f"""
    <section class="slide">
      <h1 style="position:absolute;top:40px;left:40px;">{task['title']}</h1>
      <div style="position:absolute;top:52px;left:45px;width:600px;background:{accent};color:{bg};padding:12px;">
        Overlapping banner that collides directly with the H1 title! {nums}
      </div>
      <div style="position:absolute;top:660px;left:1080px;width:400px;height:140px;font-size:9px;">
        Clipped footnote extending outside the 1280x720 slide boundary with unreadable 9px text.
      </div>
    </section>
    """
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{body}</body></html>"


def generate_mock_deck(model_name: str, task: Dict[str, Any]) -> str:
    if model_name == "oracle":
        return _oracle_deck(task)
    if model_name == "generic_purple_ai":
        return _generic_purple_deck(task)
    if model_name == "broken_layout_ai":
        return _broken_layout_deck(task)
    raise ValueError(f"Unknown mock deck model: {model_name}")
