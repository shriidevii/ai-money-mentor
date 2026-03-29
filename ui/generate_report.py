"""
generate_report.py
Generates a downloadable Markdown financial report from all agent outputs.
Designed for judges and users who want a take-home document.
"""

from datetime import datetime


def generate_markdown_report(report: dict, user_name: str = "Investor") -> str:
    """
    Convert the full analysis report dict into a well-formatted Markdown string.
    Returns a string that can be offered as a .md download in Streamlit.
    """
    lines = []
    now = datetime.now().strftime("%d %B %Y, %I:%M %p")

    summary = report.get("summary", {})
    tax     = report.get("tax_insights", {})
    mf      = report.get("portfolio_xray", {})
    fire    = report.get("fire_plan", {})
    health  = report.get("money_health", {})
    impact  = report.get("financial_impact", {})
    radar   = report.get("opportunity_radar", {})
    opt     = report.get("portfolio_optimizer", {})
    intel   = report.get("market_intelligence", {})
    life_ev = report.get("life_event_advice")

    # ── Cover ──────────────────────────────────────────────────────────────────
    lines += [
        "#  AI Money Mentor — Personalised Financial Report",
        f"**Generated:** {now}",
        f"**For:** {user_name}",
        "",
        ">  *This report is for educational and illustrative purposes only.*"
        " *It does not constitute investment or financial advice.*"
        " *Please consult a SEBI-registered Investment Adviser (RIA) before making any financial decisions.*",
        "",
        "---",
        "",
    ]

    # ── Executive Summary ──────────────────────────────────────────────────────
    total_impact = impact.get("total_annual_impact_inr", 0)
    lines += [
        "##  Executive Summary",
        "",
        f"| Metric | Value |",
        f"|---|---|",
        f"| Annual Income | ₹{summary.get('salary', 0):,.0f} |",
        f"| Portfolio Value | ₹{summary.get('portfolio_value', 0):,.0f} |",
        f"| Financial Health Score | **{summary.get('health_score', 0)}/100** ({summary.get('health_grade', 'N/A')}) |",
        f"| Total Annual Value Identified | **₹{total_impact:,.0f}** |",
        "",
    ]

    # ── Financial Impact ───────────────────────────────────────────────────────
    if impact and "error" not in impact:
        lines += ["##  Financial Impact Summary", ""]
        lines.append(impact.get("impact_statement", ""))
        lines.append("")
        inaction = impact.get("cost_of_inaction", {})
        if inaction:
            lines += [
                f">  **Cost of Inaction:** {inaction.get('message', '')}",
                "",
            ]
        cfp = impact.get("cfp_comparison", {})
        if cfp:
            lines += [
                f"**vs Traditional CFP:** A human CFP charges ₹{cfp.get('traditional_cfp_cost', 25000):,}/yr "
                f"for similar analysis. AI Money Mentor costs ₹0 — {cfp.get('roi_multiple', 0):.1f}× ROI.",
                "",
            ]

    # ── Tax Insights ───────────────────────────────────────────────────────────
    if tax and "error" not in tax:
        old = tax.get("old_regime", {})
        new = tax.get("new_regime", {})
        rec = tax.get("recommended_regime", "new").upper()
        saving = tax.get("total_additional_savings", 0) + tax.get("regime_saving", 0)

        lines += [
            "##  Tax Insights",
            "",
            f"| | Old Regime | New Regime |",
            f"|---|---|---|",
            f"| Total Tax | ₹{old.get('total_tax', 0):,.0f} | ₹{new.get('total_tax', 0):,.0f} |",
            f"| Effective Rate | {old.get('effective_rate', 0):.1f}% | {new.get('effective_rate', 0):.1f}% |",
            f"| **Recommended** | {'✅' if rec == 'OLD' else ''} | {'✅' if rec == 'NEW' else ''} |",
            "",
            f"**{tax.get('headline', '')}**",
            "",
            f"{tax.get('regime_note', '')}",
            "",
        ]

        missed = tax.get("missed_deductions", [])
        if missed:
            lines += ["### Missed Deductions", ""]
            for m in missed:
                lines.append(
                    f"- **Section {m['section']}** — Potential saving: ₹{m['potential_savings']:,.0f} — *{m['hint']}*"
                )
            lines.append("")

    # ── Portfolio X-Ray ────────────────────────────────────────────────────────
    if mf and "error" not in mf:
        xirr    = mf.get("xirr", {})
        er      = mf.get("expense_ratio_drag", {})
        div     = mf.get("diversification", {})
        bench   = mf.get("benchmark_comparison", {})
        alloc   = mf.get("allocation", [])

        lines += [
            "##  Portfolio X-Ray",
            "",
            f"**{mf.get('headline', '')}**",
            "",
            f"| Metric | Value |",
            f"|---|---|",
            f"| Portfolio Value | ₹{mf.get('portfolio_value', 0):,.0f} |",
            f"| Portfolio XIRR | {xirr.get('portfolio_xirr_pct', 'N/A')} |",
            f"| Nifty 50 Benchmark | {bench.get('nifty50_benchmark_pct', '14.0%')} |",
            f"| Alpha vs Benchmark | {bench.get('alpha_pct', 'N/A')} |",
            f"| Diversification Score | {div.get('diversification_score', 0):.0f}/100 |",
            f"| Weighted Expense Ratio | {er.get('weighted_average_er', 0):.2f}% |",
            f"| Annual Fee Drag | ₹{er.get('total_annual_drag_inr', 0):,.0f} |",
            f"| Potential ER Saving vs Index | ₹{er.get('potential_saving_vs_index', 0):,.0f}/yr |",
            "",
        ]

        if alloc:
            lines += ["### Fund Allocation", ""]
            lines.append("| Fund | Value | Weight |")
            lines.append("|---|---|---|")
            for a in alloc:
                lines.append(f"| {a['fund_name']} | ₹{a['current_value']:,.0f} | {a['weight_pct']:.1f}% |")
            lines.append("")

        insights = mf.get("insights", [])
        if insights:
            lines += ["### Key Insights", ""]
            for ins in insights:
                emoji = "⚠️" if ins["type"] == "warning" else "✅"
                lines.append(f"- {emoji} **{ins['title']}** — {ins['detail']}")
            lines.append("")

    # ── Portfolio Optimiser ────────────────────────────────────────────────────
    if opt and "error" not in opt:
        actions = opt.get("rebalancing_actions", [])
        opt_er  = opt.get("optimized_er", {})
        warns   = opt.get("concentration_warnings", [])

        lines += ["## ⚖️ Portfolio Optimiser", ""]

        if warns:
            for w in warns:
                lines.append(f"> ⚠️ {w['message']}")
            lines.append("")

        if actions:
            lines += ["### Rebalancing Actions", ""]
            for a in actions:
                icon = " SELL" if a["action"] == "SELL" else " BUY"
                lines.append(f"**{icon} — {a['asset_class'].upper()}** (₹{a['amount_inr']:,.0f})")
                lines.append(f"  - {a['detail']}")
                if a.get("suggestion"):
                    lines.append(f"  - *Suggestion: {a['suggestion']}*")
            lines.append("")

        if opt_er.get("annual_saving_inr", 0) > 0:
            lines.append(f" **Fee optimisation:** {opt_er.get('note', '')}")
            lines.append("")

    # ── FIRE Plan ─────────────────────────────────────────────────────────────
    if fire and "error" not in fire:
        corpus = fire.get("corpus", {})
        lines += [
            "##  FIRE Retirement Plan",
            "",
            f"**{fire.get('headline', '')}**",
            "",
            f"| Metric | Value |",
            f"|---|---|",
            f"| Current Age | {fire.get('current_age', 'N/A')} |",
            f"| Target Retirement Age | {fire.get('retirement_age', 'N/A')} |",
            f"| Years to Retirement | {fire.get('years_to_retirement', 'N/A')} |",
            f"| Target Corpus | ₹{fire.get('target_corpus', 0):,.0f} ({fire.get('target_corpus', 0)/1e7:.2f} Cr) |",
            f"| Required Monthly SIP | ₹{fire.get('required_monthly_sip', 0):,.0f} |",
            f"| Assumed Return | {fire.get('assumed_return_pct', 12):.1f}% p.a. ({fire.get('risk_profile', 'moderate')}) |",
            f"| Inflation Assumption | {fire.get('inflation_rate', 6):.1f}% p.a. |",
            f"| Earliest FIRE Age | {fire.get('fire_age', 'N/A')} |",
            "",
        ]

        goals = fire.get("goal_breakdown", [])
        if goals:
            lines += ["### Goal SIP Breakdown", ""]
            lines.append("| Goal | Target | Years | Monthly SIP |")
            lines.append("|---|---|---|---|")
            for g in goals:
                lines.append(f"| {g['goal']} | ₹{g['target_amount']:,.0f} | {g['years']} | ₹{g['required_monthly_sip']:,.0f} |")
            lines.append("")

    # ── Money Health Score ─────────────────────────────────────────────────────
    if health and "error" not in health:
        dims = health.get("dimensions", {})
        recs = health.get("recommendations", [])

        lines += [
            "##  Financial Health Score",
            "",
            f"**Overall Score: {health.get('overall_score', 0)}/100 — {health.get('grade', 'N/A')}**",
            "",
            "| Dimension | Score | Status |",
            "|---|---|---|",
        ]
        for dim_key, dim_val in dims.items():
            name = dim_key.replace("_", " ").title()
            lines.append(f"| {name} | {dim_val.get('score', 0):.0f}/100 | {dim_val.get('status', '')} |")
        lines.append("")

        if recs:
            lines += ["### Top Priority Actions", ""]
            for r in recs:
                lines.append(f"- **{r['dimension']}** ({r['score']:.0f}/100) — {r['action']}")
            lines.append("")

    # ── Opportunity Radar ──────────────────────────────────────────────────────
    if radar and "error" not in radar and radar.get("opportunities"):
        lines += [
            "##  Opportunity Radar",
            "",
            f"Scanned {radar.get('total_scanned', 0)} stocks · Found {radar.get('signals_found', 0)} signals",
            "",
            "| Stock | Signal | Confidence | Suggested Allocation |",
            "|---|---|---|---|",
        ]
        for opp in radar.get("opportunities", [])[:5]:
            lines.append(
                f"| {opp['stock']} | {opp['overall_signal']} | "
                f"{opp['confidence']*100:.0f}% | {opp['suggested_allocation_pct']}% |"
            )
        lines += [
            "",
            ">  *Illustrative signals only — not buy recommendations.*"
            " *Verify independently before investing.*",
            "",
        ]

    # ── Market Intelligence ────────────────────────────────────────────────────
    if intel and "error" not in intel:
        narrative = intel.get("narrative", {})
        portfolio_impact = intel.get("portfolio_impact", {})
        watchpoints = intel.get("watchpoints", [])

        lines += [
            "##  Market Intelligence",
            "",
            f"**Market Mood:** {narrative.get('market_mood', 'N/A')}",
            "",
            narrative.get("summary", ""),
            "",
        ]
        if watchpoints:
            lines += ["### Watch For Tomorrow", ""]
            for wp in watchpoints:
                lines.append(f"- {wp}")
            lines.append("")

    # ── Life Event Advice ──────────────────────────────────────────────────────
    if life_ev and "error" not in life_ev:
        advice = life_ev.get("advice", {})
        lines += [
            "##  Life Event Advisory",
            "",
            f"**Event:** {life_ev.get('event_description', '')}",
            f"**Source:** {life_ev.get('source', '')}",
            "",
        ]
        if isinstance(advice, dict):
            if "immediate_actions" in advice:
                lines += ["### Immediate Actions", ""]
                for a in advice.get("immediate_actions", []):
                    lines.append(f"- {a}")
                lines.append("")
            if "short_term_plan" in advice:
                lines.append(f"**Short-term:** {advice['short_term_plan']}")
                lines.append("")
            if "long_term_plan" in advice:
                lines.append(f"**Long-term:** {advice['long_term_plan']}")
                lines.append("")
            if "risks" in advice:
                lines += ["**Risks to watch:**"]
                for r in advice.get("risks", []):
                    lines.append(f"- {r}")
                lines.append("")
            disc = advice.get("disclaimer", "")
            if disc:
                lines.append(f">  *{disc}*")
                lines.append("")

    # ── Audit highlights ───────────────────────────────────────────────────────
    audit = report.get("audit_trail", [])
    if audit:
        lines += [
            "## 🔍 Audit Trail (Key Calculations)",
            "",
            "| Agent | Action | Formula | Source |",
            "|---|---|---|---|",
        ]
        for entry in audit[:15]:  # show first 15 entries
            formula = entry.get("formula", "")[:60]
            source  = entry.get("data_source", "")[:40]
            lines.append(
                f"| {entry.get('agent','')} | {entry.get('action','')} | `{formula}` | {source} |"
            )
        lines.append("")

    # ── Footer ─────────────────────────────────────────────────────────────────
    lines += [
        "---",
        "",
        "##  SEBI Disclaimer",
        "",
        "This report is generated by AI Money Mentor, an educational AI tool. "
        "All outputs are illustrative only and do not constitute investment, tax, or financial advice. "
        "Past returns are not indicative of future performance. "
        "Calculations use assumptions that may not match your actual situation. "
        "Please consult a **SEBI-registered Investment Adviser (RIA)** and a **Chartered Accountant** "
        "before making any financial or tax decisions. "
        "PII data is not stored or shared.",
        "",
        f"*Generated by AI Money Mentor v2.0 · {now}*",
    ]

    return "\n".join(lines)
