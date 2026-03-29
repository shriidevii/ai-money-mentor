"""
advanced_panels.py
Dashboard panels for the 4 advanced agents:
  - Financial Impact Analyzer
  - Opportunity Radar
  - Portfolio Optimizer
  - Market Intelligence
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


# ─── Financial Impact Panel ────────────────────────────────────────────────────

def render_financial_impact(impact: dict):
    """Show the total quantified financial impact summary."""
    if not impact or "error" in impact:
        st.info("Run analysis to see your financial impact summary.")
        return

    total = impact.get("total_annual_impact_inr", 0)
    scorecard = impact.get("scorecard", [])
    components = impact.get("components", [])
    cfp = impact.get("cfp_comparison", {})
    inaction = impact.get("cost_of_inaction", {})

    st.markdown('<div class="section-header">💎 Total Financial Impact</div>', unsafe_allow_html=True)

    # Hero metric
    st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #0f3460 0%, #16213e 100%);
            border: 2px solid #00b4d8;
            border-radius: 20px;
            padding: 32px;
            text-align: center;
            margin: 16px 0 24px 0;
        ">
            <div style="font-size:0.9rem;color:#94a3b8;margin-bottom:8px;">
                TOTAL ESTIMATED ANNUAL VALUE IDENTIFIED
            </div>
            <div style="font-size:3.5rem;font-weight:700;color:#00b4d8;">
                ₹{total:,.0f}
            </div>
            <div style="font-size:0.85rem;color:#64748b;margin-top:8px;">
                vs ₹{cfp.get('traditional_cfp_cost',25000):,}/yr for a human CFP
                &nbsp;·&nbsp; {cfp.get('roi_multiple',0):.1f}× ROI
            </div>
        </div>
    """, unsafe_allow_html=True)

    # Waterfall chart of components
    if scorecard:
        labels = [c["category"] for c in scorecard] + ["Total Impact"]
        values = [c["value"] for c in scorecard]
        bar_colors = ["#00b4d8", "#22c55e", "#f0a500", "#a78bfa", "#fb923c"]

        fig = go.Figure(go.Bar(
            x=labels,
            y=values + [total],
            marker_color=bar_colors[:len(labels)],
            text=[f"₹{v:,.0f}" for v in values] + [f"₹{total:,.0f}"],
            textposition="outside",
            textfont=dict(size=11, color="#e2e8f0"),
        ))
        fig.update_layout(
            title="Annual Value by Category",
            paper_bgcolor="#0d1117",
            plot_bgcolor="#0d1117",
            font={"color": "#e2e8f0"},
            xaxis=dict(gridcolor="#1a2035"),
            yaxis=dict(gridcolor="#1a2035", title="Annual Value (₹)"),
            height=360,
            margin=dict(l=0, r=0, t=40, b=0),
            showlegend=False,
        )
        st.plotly_chart(fig, use_container_width=True)

    # Component cards
    col1, col2 = st.columns(2)
    for i, comp in enumerate(components):
        with (col1 if i % 2 == 0 else col2):
            val = comp.get("annual_value_inr", 0)
            conf = comp.get("confidence", "medium")
            conf_color = "#22c55e" if conf == "high" else "#f0a500" if conf == "medium" else "#94a3b8"
            st.markdown(f"""
                <div style="
                    background:#1a1f2e;border:1px solid #2d3748;
                    border-radius:12px;padding:16px;margin:6px 0;
                ">
                    <div style="display:flex;justify-content:space-between;align-items:center;">
                        <span style="font-size:1rem;font-weight:600;color:#e2e8f0;">
                            {comp.get('icon','')} {comp.get('category','')}
                        </span>
                        <span style="font-size:1.2rem;font-weight:700;color:#00b4d8;">
                            ₹{val:,.0f}/yr
                        </span>
                    </div>
                    <div style="font-size:0.75rem;color:{conf_color};margin-top:4px;">
                        Confidence: {conf}
                    </div>
                    {''.join(f'<div style="font-size:0.78rem;color:#94a3b8;margin-top:4px;">• {line}</div>' for line in comp.get('detail_lines', [])[:3])}
                </div>
            """, unsafe_allow_html=True)

    # Cost of inaction warning
    if inaction.get("annual_loss_inr", 0) > 0:
        st.markdown(f"""
            <div style="
                background:#2d1f0f;border:1px solid #f0a500;
                border-radius:12px;padding:16px;margin:16px 0;
                border-left:4px solid #f0a500;
            ">
                <strong> Cost of Inaction</strong><br>
                <span style="font-size:0.9rem;color:#cbd5e1;">
                    {inaction.get('message','')}
                </span>
            </div>
        """, unsafe_allow_html=True)

    # Impact statement
    stmt = impact.get("impact_statement", "")
    if stmt:
        with st.expander(" Full Impact Statement"):
            st.markdown(f"```\n{stmt}\n```")


# ─── Opportunity Radar Panel ───────────────────────────────────────────────────

def render_opportunity_radar(radar: dict):
    """Show investment opportunity signals."""
    if not radar or "error" in radar:
        st.info("Opportunity radar results will appear here after analysis.")
        return

    st.markdown('<div class="section-header"> Opportunity Radar</div>', unsafe_allow_html=True)

    market_ctx = radar.get("market_context", {})
    opportunities = radar.get("opportunities", [])

    # Market mood banner
    mood = market_ctx.get("market_mood", "")
    nifty_sectors = market_ctx.get("sector_performance", {})
    st.markdown(f"""
        <div style="
            background:#1a1f2e;border:1px solid #2d3748;
            border-radius:12px;padding:12px 20px;margin-bottom:16px;
            display:flex;gap:24px;flex-wrap:wrap;
        ">
            <span style="color:#94a3b8;font-size:0.85rem;">Market mood:</span>
            <strong style="color:#e2e8f0;">{mood}</strong>
            {''.join(
                f'<span style="color:{"#22c55e" if v["change_pct"]>0 else "#ef4444"};font-size:0.82rem;">'
                f'{k}: {v["change_pct"]:+.1f}%</span>'
                for k, v in list(nifty_sectors.items())[:5]
            )}
        </div>
    """, unsafe_allow_html=True)

    if not opportunities:
        st.info("No strong signals detected today — market appears range-bound.")
        return

    # Horizontal bar chart — confidence scores
    names = [o["stock"] for o in opportunities]
    confs = [o["confidence"] * 100 for o in opportunities]
    colors = ["#22c55e" if o["overall_signal"] in ("STRONG_BUY","BUY") else "#f0a500" for o in opportunities]

    fig = go.Figure(go.Bar(
        y=names, x=confs, orientation="h",
        marker_color=colors,
        text=[f"{c:.0f}%" for c in confs],
        textposition="outside",
        textfont=dict(size=11, color="#e2e8f0"),
    ))
    fig.update_layout(
        title="Signal Confidence by Stock",
        paper_bgcolor="#0d1117", plot_bgcolor="#0d1117",
        font={"color": "#e2e8f0"},
        xaxis=dict(range=[0, 110], gridcolor="#1a2035", title="Confidence %"),
        yaxis=dict(gridcolor="#1a2035"),
        height=280, margin=dict(l=0, r=0, t=40, b=0),
    )
    st.plotly_chart(fig, use_container_width=True)

    # Opportunity cards
    for opp in opportunities:
        signal_color = "#22c55e" if opp["overall_signal"] in ("STRONG_BUY","BUY") else "#f0a500"
        rsi_val = opp.get("rsi")
        rsi_str = f"RSI {rsi_val:.0f}" if rsi_val else ""
        alloc_inr = opp.get("suggested_allocation_inr", 0)
        hist_pct = opp.get("historical_success_rate", 0)

        st.markdown(f"""
            <div style="
                background:#1a1f2e;border:1px solid {signal_color}33;
                border-left:3px solid {signal_color};
                border-radius:12px;padding:16px;margin:8px 0;
            ">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;">
                    <div>
                        <span style="font-size:1.05rem;font-weight:700;color:#e2e8f0;">
                            {opp['stock']}
                        </span>
                        <span style="margin-left:10px;font-size:0.8rem;color:{signal_color};
                            background:{signal_color}22;padding:2px 8px;border-radius:6px;">
                            {opp['overall_signal']}
                        </span>
                        <span style="margin-left:8px;font-size:0.78rem;color:#64748b;">
                            {opp['sector']} · {rsi_str}
                        </span>
                    </div>
                    <div style="text-align:right;">
                        <div style="color:#00b4d8;font-weight:700;">
                            ₹{opp['current_price']:,.0f}
                            <span style="color:{'#22c55e' if opp['change_pct_today']>=0 else '#ef4444'};font-size:0.85rem;">
                                {opp['change_pct_today']:+.1f}%
                            </span>
                        </div>
                        <div style="font-size:0.75rem;color:#94a3b8;">
                            Conf: {opp['confidence']*100:.0f}% · HistRate: {hist_pct*100:.0f}%
                        </div>
                    </div>
                </div>
                <div style="font-size:0.82rem;color:#94a3b8;margin-top:8px;">
                    {opp.get('rationale','')}
                </div>
                {''.join(f'<div style="font-size:0.78rem;color:#64748b;margin-top:4px;">→ {s.get("description","")}</div>' for s in opp.get('top_signals',[])[:2])}
                <div style="margin-top:10px;font-size:0.82rem;color:#f0a500;">
                     Suggested allocation: {opp['suggested_allocation_pct']}% of portfolio
                    {f"(≈ ₹{alloc_inr:,.0f})" if alloc_inr else ""}
                </div>
                <div style="font-size:0.72rem;color:#475569;margin-top:6px;">
                     Illustrative signal only — not a buy recommendation. Verify independently.
                </div>
            </div>
        """, unsafe_allow_html=True)


# ─── Portfolio Optimizer Panel ─────────────────────────────────────────────────

def render_portfolio_optimizer(optimizer: dict):
    """Show portfolio rebalancing recommendations."""
    if not optimizer or "error" in optimizer:
        st.info("Portfolio optimization results will appear here after analysis.")
        return

    st.markdown('<div class="section-header"> Portfolio Optimiser</div>', unsafe_allow_html=True)

    current = optimizer.get("current_allocation", {})
    target  = optimizer.get("target_allocation", {})
    actions = optimizer.get("rebalancing_actions", [])
    er      = optimizer.get("expense_ratio", {})
    opt_er  = optimizer.get("optimized_er", {})
    warns   = optimizer.get("concentration_warnings", [])

    # Side-by-side allocation comparison
    col1, col2 = st.columns(2)
    all_classes = sorted(set(list(current.keys()) + list(target.keys())))

    curr_vals = [current.get(c, {}).get("weight", 0) for c in all_classes]
    tgt_vals  = [target.get(c, 0) for c in all_classes]

    with col1:
        fig = go.Figure(go.Bar(
            x=all_classes, y=curr_vals,
            name="Current",
            marker_color="#f0a500",
            text=[f"{v:.0f}%" for v in curr_vals],
            textposition="outside",
        ))
        fig.add_trace(go.Bar(
            x=all_classes, y=tgt_vals,
            name="Target",
            marker_color="#00b4d8",
            text=[f"{v:.0f}%" for v in tgt_vals],
            textposition="outside",
        ))
        fig.update_layout(
            title="Current vs Target Allocation",
            barmode="group",
            paper_bgcolor="#0d1117", plot_bgcolor="#0d1117",
            font={"color": "#e2e8f0"},
            xaxis=dict(gridcolor="#1a2035"),
            yaxis=dict(gridcolor="#1a2035", title="%"),
            height=320, margin=dict(l=0,r=0,t=40,b=0),
            legend=dict(bgcolor="#1a1f2e"),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("**Rebalancing Actions:**")
        for action in actions:
            color = "#ef4444" if action["action"] == "SELL" else "#22c55e"
            icon  = " SELL" if action["action"] == "SELL" else " BUY"
            st.markdown(f"""
                <div style="
                    background:#1a1f2e;border:1px solid {color}44;
                    border-left:3px solid {color};
                    border-radius:8px;padding:12px;margin:6px 0;
                ">
                    <strong style="color:{color};">{icon} {action['asset_class'].upper()}</strong><br>
                    <span style="font-size:0.82rem;color:#cbd5e1;">{action['detail']}</span>
                    {f'<div style="font-size:0.78rem;color:#64748b;margin-top:4px;">Suggestion: {action["suggestion"]}</div>' if action.get("suggestion") else ''}
                </div>
            """, unsafe_allow_html=True)

        # ER saving
        if opt_er.get("annual_saving_inr", 0) > 0:
            st.markdown(f"""
                <div style="
                    background:#1a3a2a;border:1px solid #22c55e44;
                    border-radius:8px;padding:12px;margin-top:8px;
                ">
                    <strong style="color:#22c55e;"> Fee Optimisation</strong><br>
                    <span style="font-size:0.82rem;color:#cbd5e1;">{opt_er.get('note','')}</span>
                </div>
            """, unsafe_allow_html=True)

    # Concentration warnings
    if warns:
        for w in warns:
            st.markdown(f"""
                <div style="
                    background:#3a2a1a;border:1px solid #f0a50044;
                    border-left:3px solid #f0a500;
                    border-radius:8px;padding:10px;margin:6px 0;
                ">
                    {w['message']}
                </div>
            """, unsafe_allow_html=True)


# ─── Market Intelligence Panel ────────────────────────────────────────────────

def render_market_intelligence(intel: dict):
    """Show market context and portfolio impact explanation."""
    if not intel or "error" in intel:
        st.info("Market intelligence will appear here after analysis.")
        return

    st.markdown('<div class="section-header">📡 Market Intelligence</div>', unsafe_allow_html=True)

    market_summary = intel.get("market_summary", {})
    impact = intel.get("portfolio_impact", {})
    narrative = intel.get("narrative", {})
    movers = intel.get("top_movers", [])
    watchpoints = intel.get("watchpoints", [])
    sector_perf = intel.get("sector_performance", {})

    # Market indices row
    nifty = market_summary.get("nifty50", {})
    bank  = market_summary.get("nifty_bank", {})
    it_idx = market_summary.get("nifty_it", {})

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        chg = nifty.get("change_pct", 0)
        st.metric("Nifty 50", f"{nifty.get('current',0):,.0f}", f"{chg:+.2f}%")
    with col2:
        chg = bank.get("change_pct", 0)
        st.metric("Nifty Bank", f"{bank.get('current',0):,.0f}", f"{chg:+.2f}%")
    with col3:
        chg = it_idx.get("change_pct", 0)
        st.metric("Nifty IT", f"{it_idx.get('current',0):,.0f}", f"{chg:+.2f}%")
    with col4:
        imp_inr = impact.get("total_impact_inr", 0)
        imp_pct = impact.get("total_impact_pct", 0)
        st.metric(
            "Portfolio Impact Today",
            f"{'+'if imp_inr>=0 else ''}₹{abs(imp_inr):,.0f}",
            f"{imp_pct:+.2f}%",
        )

    # Sector heatmap
    if sector_perf:
        sec_names  = list(sector_perf.keys())
        sec_values = [v["change_pct"] for v in sector_perf.values()]

        fig = go.Figure(go.Bar(
            x=sec_names, y=sec_values,
            marker_color=["#22c55e" if v >= 0 else "#ef4444" for v in sec_values],
            text=[f"{v:+.1f}%" for v in sec_values],
            textposition="outside",
        ))
        fig.add_hline(y=0, line_color="#4a5568", line_width=1)
        fig.update_layout(
            title="Sector Performance Today",
            paper_bgcolor="#0d1117", plot_bgcolor="#0d1117",
            font={"color": "#e2e8f0"},
            xaxis=dict(gridcolor="#1a2035"),
            yaxis=dict(gridcolor="#1a2035", title="Change %"),
            height=300, margin=dict(l=0, r=0, t=40, b=0),
            showlegend=False,
        )
        st.plotly_chart(fig, use_container_width=True)

    # Narrative
    st.markdown(f"""
        <div style="
            background:#1a1f2e;border:1px solid #2d3748;
            border-radius:12px;padding:20px;margin:12px 0;
        ">
            <strong style="color:#00b4d8;"> What Happened Today</strong><br><br>
            <span style="color:#cbd5e1;line-height:1.7;">
                {narrative.get('summary','')}
            </span>
        </div>
    """, unsafe_allow_html=True)

    # Watchpoints
    if watchpoints:
        st.markdown("** Watch for Tomorrow:**")
        for wp in watchpoints:
            st.markdown(f"- {wp}")
