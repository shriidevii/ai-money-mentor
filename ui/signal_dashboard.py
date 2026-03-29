"""
signal_dashboard.py
Opportunity Radar signal dashboard panel.
Renders the full signal UI with market context, confidence charts,
and per-stock signal cards.
"""

import streamlit as st
from ui.visualizations import opportunity_confidence_chart, sector_performance_bar
from ui.metrics_cards import signal_card, section_title, kpi_card, status_banner


def render_signal_dashboard(radar: dict):
    """Full opportunity radar panel."""
    if not radar or "error" in radar:
        st.markdown(status_banner("Opportunity Radar data not available. Run analysis to scan for signals.", "warning"),
                    unsafe_allow_html=True)
        return

    st.markdown(section_title("", "Opportunity Radar"), unsafe_allow_html=True)

    market_ctx   = radar.get("market_context", {})
    opportunities = radar.get("opportunities", [])
    sector_perf  = market_ctx.get("sector_performance", {})

    # ── Market mood + KPIs ────────────────────────────────────────────────────
    mood = market_ctx.get("market_mood", "—")
    strong = ", ".join(market_ctx.get("strong_sectors", [])[:3]) or "—"
    weak   = ", ".join(market_ctx.get("weak_sectors", [])[:2]) or "—"

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(kpi_card("Market Mood", mood, accent="#00b4d8"), unsafe_allow_html=True)
    c2.markdown(kpi_card("Stocks Scanned", str(radar.get("total_scanned", 0)),
                         "Large-cap watchlist", accent="#a78bfa"), unsafe_allow_html=True)
    c3.markdown(kpi_card("Signals Found", str(radar.get("signals_found", 0)),
                         "BUY / STRONG BUY", badge="LIVE", badge_type="green", accent="#22c55e"),
                unsafe_allow_html=True)
    c4.markdown(kpi_card("Strong Sectors", strong[:22], f"Weak: {weak[:18]}", accent="#f59e0b"),
                unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Two-column layout: charts left, cards right ───────────────────────────
    col_chart, col_cards = st.columns([1, 1], gap="large")

    with col_chart:
        if sector_perf:
            st.plotly_chart(sector_performance_bar(sector_perf), use_container_width=True)
        if opportunities:
            st.plotly_chart(opportunity_confidence_chart(opportunities), use_container_width=True)

    with col_cards:
        st.markdown("**Top Opportunity Signals**")
        if not opportunities:
            st.markdown(status_banner("No strong signals detected — market appears range-bound.", "info"),
                        unsafe_allow_html=True)
        else:
            for opp in opportunities[:5]:
                st.markdown(signal_card(opp), unsafe_allow_html=True)

    # ── Disclaimer ────────────────────────────────────────────────────────────
    st.markdown("""
        <div style="margin-top:16px;padding:10px 16px;background:#0f1420;border-radius:8px;
                    font-size:0.72rem;color:#475569;">
             <strong>Disclaimer:</strong> Opportunity signals are for educational purposes only.
            They are not investment recommendations. Technical analysis does not guarantee future
            returns. Please consult a SEBI-registered investment adviser before acting on any signal.
        </div>
    """, unsafe_allow_html=True)
