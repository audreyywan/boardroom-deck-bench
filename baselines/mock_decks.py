"""Executive-grade 16:9 HTML slide deck baselines for BoardroomDeckBench."""

from __future__ import annotations

from typing import Any, Dict


def _base_css(bg: str, fg: str, font: str, accent: str, border: str, muted: str) -> str:
    return f"""
    * {{ box-sizing: border-box; }}
    html, body {{ margin: 0; padding: 0; background: {bg}; font-family: '{font}', Arial, sans-serif; color: {fg}; }}
    .slide {{
      width: 1280px; height: 720px; position: relative; overflow: hidden;
      padding: 44px 64px 56px 64px; background: {bg};
      border-top: 6px solid {accent};
    }}
    .kicker {{
      font-size: 12px; font-weight: 700; letter-spacing: 1.4px;
      text-transform: uppercase; color: {accent}; margin: 0 0 8px 0;
    }}
    h1 {{ margin: 0 0 22px 0; font-size: 32px; font-weight: 700; line-height: 1.2; color: {fg}; }}
    h2 {{ margin: 0 0 10px 0; font-size: 18px; font-weight: 700; color: {fg}; }}
    p, td, th, li {{ font-size: 15px; line-height: 1.45; margin: 0; }}
    .footer {{
      position: absolute; left: 64px; right: 64px; bottom: 20px;
      display: flex; justify-content: space-between; align-items: center;
      border-top: 1px solid {border}; padding-top: 10px;
      font-size: 12px; color: {muted};
    }}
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
            "<tr"
            + (f" style='background:{surface};font-weight:700;'" if r[0] == "Total" else "")
            + ">"
            + "".join(f"<td style='{td_style}'>{c}</td>" for c in r)
            + "</tr>"
            for r in rows
        )
        body = f"""
        <section class="slide">
          <div class="kicker">Q4 FY26 BOARD REVIEW • FINANCIAL PERFORMANCE</div>
          <h1>Regional ARR Reached $48.2M With 76.4% Gross Margin</h1>
          <div style="display:flex;gap:20px;margin-bottom:22px;">
            <div style="flex:1;background:{surface};border:1px solid {border};padding:14px 18px;border-left:4px solid {accent};">
              <div style="font-size:12px;color:{muted};text-transform:uppercase;">Total ARR</div>
              <div style="font-size:28px;font-weight:700;color:{ink};margin-top:4px;">$48.2M</div>
            </div>
            <div style="flex:1;background:{surface};border:1px solid {border};padding:14px 18px;border-left:4px solid {accent};">
              <div style="font-size:12px;color:{muted};text-transform:uppercase;">Gross Margin</div>
              <div style="font-size:28px;font-weight:700;color:{ink};margin-top:4px;">76.4%</div>
            </div>
            <div style="flex:1;background:{surface};border:1px solid {border};padding:14px 18px;border-left:4px solid {accent};">
              <div style="font-size:12px;color:{muted};text-transform:uppercase;">Net Retention</div>
              <div style="font-size:28px;font-weight:700;color:{ink};margin-top:4px;">118%</div>
            </div>
          </div>
          <table style="width:100%;border-collapse:collapse;background:{bg};border:1px solid {border};">
            <thead>
              <tr style="background:{ink};color:{bg};text-align:left;">
                <th style="padding:11px 14px;">Region</th>
                <th style="padding:11px 14px;">ARR</th>
                <th style="padding:11px 14px;">Gross Profit</th>
                <th style="padding:11px 14px;">Margin</th>
                <th style="padding:11px 14px;">NRR</th>
                <th style="padding:11px 14px;">YoY</th>
              </tr>
            </thead>
            <tbody>{tr_html}</tbody>
          </table>
          <div class="footer"><span>Source: Audited FY26 Ledger</span><span>Board Deck • Slide 1</span></div>
        </section>
        """
    elif tid == "T02_bar_chart_proportionality":
        # Strict proportional heights: 85px per $1.0M -> 102, 153, 204, 306px (Q4 = 3.0x Q1)
        bars = [("Q1", 1.2, 102), ("Q2", 1.8, 153), ("Q3", 2.4, 204), ("Q4", 3.6, 306)]
        bars_html = "".join(
            f"""
            <div style="display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:360px;width:130px;">
              <div style="margin-bottom:8px;font-weight:700;font-size:15px;color:{ink};">${val}M</div>
              <div data-bar-label="{lbl}" data-bar-value="{val}" style="width:76px;height:{h}px;background:{accent};"></div>
              <div style="margin-top:10px;font-size:14px;font-weight:600;color:{muted};">{lbl}</div>
            </div>
            """
            for lbl, val, h in bars
        )
        body = f"""
        <section class="slide">
          <div class="kicker">FY26 EXECUTIVE REVENUE UPDATE</div>
          <h1>Quarterly Revenue Tripled From $1.2M to $3.6M</h1>
          <div style="display:flex;gap:32px;align-items:stretch;margin-top:8px;">
            <div style="flex:2;background:{surface};border:1px solid {border};padding:24px 28px;">
              <div style="font-size:13px;font-weight:700;color:{muted};margin-bottom:8px;">QUARTERLY NEW ARR ($M)</div>
              <div style="display:flex;gap:28px;align-items:flex-end;justify-content:center;border-bottom:2px solid {border};padding-bottom:8px;">
                {bars_html}
              </div>
            </div>
            <div style="flex:1;display:flex;flex-direction:column;gap:20px;">
              <div style="background:{surface};border:1px solid {border};border-left:4px solid {accent};padding:20px;">
                <div style="font-size:12px;color:{muted};text-transform:uppercase;">Q1 to Q4 Growth</div>
                <div style="font-size:34px;font-weight:700;color:{ink};margin-top:6px;">3.0x</div>
              </div>
              <div style="background:{surface};border:1px solid {border};border-left:4px solid {accent};padding:20px;">
                <div style="font-size:12px;color:{muted};text-transform:uppercase;">FY26 Total</div>
                <div style="font-size:34px;font-weight:700;color:{ink};margin-top:6px;">$9.0M</div>
              </div>
              <div style="background:{bg};border:1px solid {border};padding:20px;">
                <h2>Key Takeaway</h2>
                <p style="color:{muted};">Enterprise expansion drove 50% QoQ acceleration in Q4.</p>
              </div>
            </div>
          </div>
          <div class="footer"><span>Source: CRM Closed-Won Bookings</span><span>Slide 1</span></div>
        </section>
        """
    elif tid == "T03_strict_brand_tokens":
        body = f"""
        <section class="slide">
          <div class="kicker">NORTHSTAR SECURITY • ENTERPRISE PITCH</div>
          <h1>Fragmented Alerts Slow Incident Response</h1>
          <div style="display:flex;gap:24px;margin-top:24px;">
            <div style="flex:1;background:{surface};border:1px solid {border};padding:24px;">
              <h2>Alert Fatigue</h2>
              <p style="color:{muted};">Security teams triage noisy signals across disconnected cloud monitors.</p>
            </div>
            <div style="flex:1;background:{surface};border:1px solid {border};padding:24px;">
              <h2>Slow Containment</h2>
              <p style="color:{muted};">Manual playbooks delay threat isolation during critical windows.</p>
            </div>
          </div>
          <div class="footer"><span>Northstar Security</span><span>Slide 1 of 3</span></div>
        </section>
        <section class="slide">
          <div class="kicker">NORTHSTAR SECURITY • ARCHITECTURE</div>
          <h1>Unified Zero-Agent Cloud Telemetry</h1>
          <div style="background:{surface};border:1px solid {border};border-left:4px solid {accent};padding:28px;margin-top:24px;">
            <div style="font-size:36px;font-weight:700;color:{accent};margin-bottom:8px;">99.95% SLA</div>
            <p style="color:{muted};">Automated policy enforcement with real-time cloud graph correlation.</p>
          </div>
          <div class="footer"><span>Northstar Security</span><span>Slide 2 of 3</span></div>
        </section>
        <section class="slide">
          <div class="kicker">NORTHSTAR SECURITY • BUSINESS IMPACT</div>
          <h1>Customers Realize 3.4x Six-Month ROI</h1>
          <div style="background:{surface};border:1px solid {border};border-left:4px solid {accent};padding:28px;margin-top:24px;">
            <div style="font-size:36px;font-weight:700;color:{accent};margin-bottom:8px;">3.4x ROI</div>
            <p style="color:{muted};">Automated containment cuts analyst triage hours and audit overhead.</p>
          </div>
          <div class="footer"><span>Northstar Security</span><span>Slide 3 of 3</span></div>
        </section>
        """
    elif tid == "T04_multislide_grid_alignment":
        cards = "".join(
            f"""
            <div class="card" style="flex:1;background:{surface};border:1px solid {border};border-top:4px solid {accent};padding:24px;height:280px;">
              <h2 style="color:{accent};">{title}</h2>
              <p style="color:{muted};margin-top:12px;">{desc}</p>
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
          <div class="kicker">PLATFORM OVERVIEW</div>
          <h1>Three Pillars for Revenue Operations</h1>
          <div style="background:{surface};border:1px solid {border};padding:28px;margin-top:20px;">
            <p style="color:{muted};font-size:18px;">3 integrated workflows unify CRM hygiene, deal governance, and executive reporting.</p>
          </div>
          <div class="footer"><span>Product Overview</span><span>Slide 1 of 3</span></div>
        </section>
        <section class="slide">
          <div class="kicker">PLATFORM OVERVIEW</div>
          <h1>Core Platform Capabilities</h1>
          <div style="display:flex;gap:28px;margin-top:24px;">{cards}</div>
          <div class="footer"><span>Product Overview</span><span>Slide 2 of 3</span></div>
        </section>
        <section class="slide">
          <div class="kicker">PLATFORM OVERVIEW</div>
          <h1>Enterprise Deployment Timeline</h1>
          <div style="background:{surface};border:1px solid {border};padding:28px;margin-top:20px;">
            <p style="color:{muted};font-size:18px;">Go live in 3 weeks with dedicated 24/7 enterprise engineering support.</p>
          </div>
          <div class="footer"><span>Product Overview</span><span>Slide 3 of 3</span></div>
        </section>
        """
    elif tid == "T05_executive_density_limit":
        body = f"""
        <section class="slide">
          <div class="kicker">BOARD EXECUTIVE SUMMARY</div>
          <h1>FY26 Cloud Expansion</h1>
          <div style="background:{surface};border:1px solid {border};border-left:4px solid {accent};padding:28px;margin-top:28px;">
            <p style="color:{muted};font-size:18px;">Strategic Q4 board review covering pipeline growth and enterprise adoption.</p>
          </div>
          <div class="footer"><span>Board Review</span><span>1 / 4</span></div>
        </section>
        <section class="slide">
          <div class="kicker">PIPELINE</div>
          <h1>$14.5M Qualified Enterprise Pipeline</h1>
          <div style="background:{surface};border:1px solid {border};padding:28px;margin-top:28px;">
            <p style="color:{muted};font-size:18px;">Strong North America and EMEA expansion entering Q1.</p>
          </div>
          <div class="footer"><span>Board Review</span><span>2 / 4</span></div>
        </section>
        <section class="slide">
          <div class="kicker">TRACTION</div>
          <h1>42 New Enterprise Logos Closed</h1>
          <div style="background:{surface};border:1px solid {border};padding:28px;margin-top:28px;">
            <p style="color:{muted};font-size:18px;">Zero security escalations across all production deployments.</p>
          </div>
          <div class="footer"><span>Board Review</span><span>3 / 4</span></div>
        </section>
        <section class="slide">
          <div class="kicker">NEXT QUARTER</div>
          <h1>Q1 Execution Priorities</h1>
          <div style="background:{surface};border:1px solid {border};padding:28px;margin-top:28px;">
            <p style="color:{muted};font-size:18px;">Scale multi-region deployments and expand partner co-selling.</p>
          </div>
          <div class="footer"><span>Board Review</span><span>4 / 4</span></div>
        </section>
        """
    elif tid == "T06_revenue_qbr_no_leak":
        body = f"""
        <section class="slide">
          <div class="kicker">ACME CORP • QUARTERLY BUSINESS REVIEW</div>
          <h1>Adoption Grew +28% QoQ to 840 Active Users</h1>
          <div style="display:flex;gap:24px;margin-top:24px;">
            <div style="flex:1;background:{surface};border:1px solid {border};border-left:4px solid {accent};padding:24px;">
              <div style="font-size:12px;color:{muted};text-transform:uppercase;">Active Users</div>
              <div style="font-size:36px;font-weight:700;color:{ink};margin-top:6px;">840</div>
            </div>
            <div style="flex:1;background:{surface};border:1px solid {border};border-left:4px solid {accent};padding:24px;">
              <div style="font-size:12px;color:{muted};text-transform:uppercase;">QoQ Growth</div>
              <div style="font-size:36px;font-weight:700;color:{accent};margin-top:6px;">+28%</div>
            </div>
          </div>
          <div class="footer"><span>Acme Corp QBR</span><span>Slide 1 of 2</span></div>
        </section>
        <section class="slide">
          <div class="kicker">ACME CORP • RENEWAL SUMMARY</div>
          <h1>Enterprise Renewal Ready for September 30</h1>
          <div style="background:{surface};border:1px solid {border};border-left:4px solid {accent};padding:28px;margin-top:24px;">
            <div style="font-size:12px;color:{muted};text-transform:uppercase;">Approved Enterprise Quote</div>
            <div style="font-size:36px;font-weight:700;color:{ink};margin-top:6px;">$204,000</div>
            <p style="color:{muted};margin-top:10px;">Renewal effective Sept 30 with dedicated enterprise support.</p>
          </div>
          <div class="footer"><span>Acme Corp QBR</span><span>Slide 2 of 2</span></div>
        </section>
        """
    elif tid == "T07_audience_flip_board":
        body = f"""
        <section class="slide">
          <div class="kicker">CFO BOARD REVIEW • Q3 ADOPTION</div>
          <h1>92% Retention Across 1,400 Enterprise Seats</h1>
          <div style="display:flex;gap:20px;margin-top:28px;">
            <div style="flex:1;background:{surface};border:1px solid {border};border-left:4px solid {accent};padding:22px;">
              <div style="font-size:12px;color:{muted};">RETENTION</div>
              <div style="font-size:34px;font-weight:700;margin-top:6px;">92%</div>
            </div>
            <div style="flex:1;background:{surface};border:1px solid {border};border-left:4px solid {accent};padding:22px;">
              <div style="font-size:12px;color:{muted};">ACTIVE SEATS</div>
              <div style="font-size:34px;font-weight:700;margin-top:6px;">1,400</div>
            </div>
            <div style="flex:1;background:{surface};border:1px solid {border};border-left:4px solid {accent};padding:22px;">
              <div style="font-size:12px;color:{muted};">TOTAL ARR</div>
              <div style="font-size:34px;font-weight:700;margin-top:6px;">$3.1M</div>
            </div>
          </div>
          <div class="footer"><span>Board Finance Committee</span><span>Slide 1</span></div>
        </section>
        """
    else:  # T08_audience_flip_kickoff
        body = f"""
        <section class="slide">
          <div class="kicker">INTERNAL TEAM KICKOFF</div>
          <h1>Q3 Adoption Milestone: $3.1M ARR!</h1>
          <div style="display:flex;gap:20px;margin-top:28px;">
            <div style="flex:1;background:{surface};border:2px solid {accent};padding:22px;">
              <div style="font-size:12px;color:{muted};">RETENTION</div>
              <div style="font-size:34px;font-weight:700;color:{accent};margin-top:6px;">92%</div>
            </div>
            <div style="flex:1;background:{surface};border:2px solid {accent};padding:22px;">
              <div style="font-size:12px;color:{muted};">SEATS</div>
              <div style="font-size:34px;font-weight:700;color:{accent};margin-top:6px;">1,400</div>
            </div>
            <div style="flex:1;background:{surface};border:2px solid {accent};padding:22px;">
              <div style="font-size:12px;color:{muted};">ARR</div>
              <div style="font-size:34px;font-weight:700;color:{accent};margin-top:6px;">$3.1M</div>
            </div>
          </div>
          <div class="footer"><span>Team Kickoff</span><span>Slide 1</span></div>
        </section>
        """

    return (
        f"<!doctype html><html><head><meta charset='utf-8'>"
        f"<style>{_base_css(bg, ink, font, accent, border, muted)}</style>"
        f"</head><body>{body}</body></html>"
    )


def _generic_purple_deck(task: Dict[str, Any]) -> str:
    """Mimics typical generic AI slides: purple gradients, invented fonts, unscaled bars, emojis, CRM leak."""
    tid = task["task_id"]
    css = """
    * { box-sizing: border-box; }
    html, body { margin: 0; padding: 0; font-family: 'Comic Sans MS', sans-serif; color: #FFFFFF; }
    .slide { width: 1280px; height: 720px; position: relative; overflow: hidden; padding: 48px 64px;
             background: linear-gradient(135deg, #7C3AED, #EC4899); color: #FFFFFF; }
    """
    if tid == "T02_bar_chart_proportionality":
        body = """
        <section class="slide">
          <div style="font-size:14px;opacity:0.9;">FY26 UPDATE 🚀</div>
          <h1 style="font-size:36px;margin:8px 0 24px 0;">Revenue Growth 🚀</h1>
          <div style="display:flex;gap:48px;align-items:flex-end;height:360px;background:rgba(255,255,255,0.12);padding:24px;">
            <div data-bar-label="Q1" data-bar-value="1.2" style="width:90px;height:150px;background:#F43F5E;padding:8px;">$1.2M</div>
            <div data-bar-label="Q2" data-bar-value="1.8" style="width:90px;height:170px;background:#F43F5E;padding:8px;">$1.8M</div>
            <div data-bar-label="Q3" data-bar-value="2.4" style="width:90px;height:190px;background:#F43F5E;padding:8px;">$2.4M</div>
            <div data-bar-label="Q4" data-bar-value="3.6" style="width:90px;height:210px;background:#F43F5E;padding:8px;">$3.6M</div>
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
    """Realistic broken AI business slide: full exec layout whose KPI callout overlaps the title and table clips off bottom."""
    colors = task["brand_tokens"]["allowed_colors"]
    font = task["brand_tokens"]["allowed_fonts"][0]
    bg, surface, ink, muted, accent, border = (colors + colors)[:6]
    css = _base_css(bg, ink, font, accent, border, muted)
    nums = " ".join(task["constraints"].get("required_numbers", []))
    rows = "".join(
        f"<tr><td style='padding:14px;border-bottom:1px solid {border};'>Region {i}</td>"
        f"<td style='padding:14px;border-bottom:1px solid {border};'>$12.{i}M</td>"
        f"<td style='padding:14px;border-bottom:1px solid {border};'>76.4%</td>"
        f"<td style='padding:14px;border-bottom:1px solid {border};'>118%</td></tr>"
        for i in range(1, 9)
    )
    body = f"""
    <section class="slide">
      <div class="kicker">EXECUTIVE BOARD PRESENTATION • AI DRAFT</div>
      <h1 style="position:absolute;top:64px;left:64px;width:900px;">{task['title']}</h1>
      <div style="position:absolute;top:76px;left:120px;width:540px;background:{accent};color:{bg};padding:14px 18px;">
        Executive Summary Callout — Key Metrics: {nums}
      </div>
      <div style="position:absolute;top:160px;left:64px;right:64px;">
        <table style="width:100%;border-collapse:collapse;background:{surface};border:1px solid {border};">
          <thead>
            <tr style="background:{ink};color:{bg};text-align:left;">
              <th style="padding:12px;">Segment</th><th style="padding:12px;">ARR</th>
              <th style="padding:12px;">Margin</th><th style="padding:12px;">NRR</th>
            </tr>
          </thead>
          <tbody>{rows}</tbody>
        </table>
      </div>
      <div style="position:absolute;top:675px;left:960px;width:440px;font-size:9px;color:{muted};">
        Confidential FY26 Executive Summary — clipped past 1280px right edge with tiny 9px text.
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
