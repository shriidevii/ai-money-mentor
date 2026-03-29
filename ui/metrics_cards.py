"""
metrics_cards.py
Reusable metric card HTML components for the AI Money Mentor dashboard.
All cards are dark-themed and styled for maximum visual impact in demos.
"""

import streamlit as st


# ─── CSS injection (call once at page setup) ──────────────────────────────────

CARD_CSS = """
<style>
/* ── Metric cards ── */
.kpi-card {
    background: linear-gradient(145deg, #161b27 0%, #1a2035 100%);
    border: 1px solid #1e2535;
    border-radius: 16px;
    padding: 24px 20px;
    margin: 8px 0;
    transition: transform 0.2s, box-shadow 0.2s;
    position: relative;
    overflow: hidden;
}
.kpi-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 32px rgba(0,0,0,0.4);
}
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 4px; height: 100%;
    background: var(--accent, #00b4d8);
    border-radius: 16px 0 0 16px;
}
.kpi-label {
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #64748b;
    margin-bottom: 8px;
}
.kpi-value {
    font-size: 2rem;
    font-weight: 700;
    color: var(--accent, #00b4d8);
    line-height: 1.1;
    margin-bottom: 6px;
}
.kpi-sub {
    font-size: 0.8rem;
    color: #94a3b8;
    margin-top: 4px;
}
.kpi-badge {
    display: inline-block;
    font-size: 0.7rem;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 99px;
    margin-top: 6px;
}
.badge-green  { background: rgba(34,197,94,0.15);  color: #22c55e; }
.badge-amber  { background: rgba(245,158,11,0.15); color: #f59e0b; }
.badge-red    { background: rgba(239,68,68,0.15);  color: #ef4444; }
.badge-blue   { background: rgba(0,180,216,0.15);  color: #00b4d8; }
.badge-purple { background: rgba(167,139,250,0.15);color: #a78bfa; }

/* ── Hero impact card ── */
.impact-hero {
    background: linear-gradient(135deg, #0f3460 0%, #16213e 50%, #0d1117 100%);
    border: 2px solid #00b4d8;
    border-radius: 20px;
    padding: 36px;
    text-align: center;
    margin: 16px 0 24px 0;
    position: relative;
    overflow: hidden;
}
.impact-hero::after {
    content: '';
    position: absolute;
    top: -50%; right: -50%;
    width: 200%; height: 200%;
    background: radial-gradient(circle, rgba(0,180,216,0.06) 0%, transparent 60%);
    pointer-events: none;
}
.impact-hero-label {
    font-size: 0.72rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #64748b;
    margin-bottom: 12px;
}
.impact-hero-value {
    font-size: 4rem;
    font-weight: 700;
    color: #00b4d8;
    line-height: 1;
    margin-bottom: 8px;
    text-shadow: 0 0 40px rgba(0,180,216,0.3);
}
.impact-hero-sub {
    font-size: 0.9rem;
    color: #94a3b8;
    margin-top: 8px;
}

/* ── Signal card ── */
.signal-card {
    background: #161b27;
    border-radius: 14px;
    padding: 18px;
    margin: 10px 0;
    border-left: 4px solid var(--sig-color, #00b4d8);
    transition: transform 0.15s;
}
.signal-card:hover { transform: translateX(3px); }
.signal-stock  { font-size: 1.05rem; font-weight: 700; color: #e2e8f0; }
.signal-badge  { font-size: 0.72rem; font-weight: 700; padding: 3px 10px; border-radius: 99px; margin-left: 10px; }
.signal-meta   { font-size: 0.78rem; color: #64748b; margin-top: 4px; }
.signal-detail { font-size: 0.82rem; color: #94a3b8; margin-top: 8px; line-height: 1.5; }
.signal-alloc  { font-size: 0.82rem; color: #f59e0b; margin-top: 8px; font-weight: 600; }
.signal-disclaimer { font-size: 0.68rem; color: #475569; margin-top: 6px; }

/* ── Section headers ── */
.section-title {
    font-size: 1.5rem;
    font-weight: 700;
    color: #e2e8f0;
    padding: 8px 0 12px 0;
    border-bottom: 2px solid #1e2535;
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    gap: 10px;
}

/* ── Audit row ── */
.audit-row {
    background: #0f1420;
    border: 1px solid #1e2535;
    border-radius: 8px;
    padding: 12px 16px;
    margin: 6px 0;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.76rem;
}
.audit-agent { color: #00b4d8; font-weight: 600; }
.audit-action { color: #a78bfa; }
.audit-formula { color: #94a3b8; margin-top: 4px; }
.audit-source { color: #64748b; font-size: 0.7rem; }

/* ── Rebalancing action card ── */
.action-card {
    border-radius: 10px;
    padding: 14px 16px;
    margin: 8px 0;
}
.action-sell { background:#1a0f0f; border-left: 3px solid #ef4444; }
.action-buy  { background:#0f1a12; border-left: 3px solid #22c55e; }
.action-title { font-size: 0.9rem; font-weight: 700; }
.action-detail { font-size: 0.8rem; color: #94a3b8; margin-top: 6px; }
.action-hint { font-size: 0.76rem; color: #64748b; margin-top: 4px; font-style: italic; }
</style>
"""


def inject_card_css():
    st.markdown(CARD_CSS, unsafe_allow_html=True)


# ─── KPI card builders ─────────────────────────────────────────────────────────

def kpi_card(label: str, value: str, sub: str = "", badge: str = "",
             badge_type: str = "blue", accent: str = "#00b4d8") -> str:
    badge_html = f'<div class="kpi-badge badge-{badge_type}">{badge}</div>' if badge else ""
    return f"""
    <div class="kpi-card" style="--accent:{accent}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        {f'<div class="kpi-sub">{sub}</div>' if sub else ""}
        {badge_html}
    </div>
    """


def impact_hero_card(value_inr: float, roi_multiple: float, sub_text: str = "") -> str:
    return f"""
    <div class="impact-hero">
        <div class="impact-hero-label">Total Annual Financial Value Identified</div>
        <div class="impact-hero-value">₹{value_inr:,.0f}</div>
        <div class="impact-hero-sub">
            {roi_multiple:.1f}× ROI vs traditional CFP (₹25,000/yr) &nbsp;·&nbsp; ₹0 cost
        </div>
        {f'<div style="font-size:0.8rem;color:#475569;margin-top:8px;">{sub_text}</div>' if sub_text else ""}
    </div>
    """


def signal_card(opp: dict) -> str:
    sig = opp.get("overall_signal", "NEUTRAL")
    color_map = {"STRONG_BUY": "#22c55e", "BUY": "#00b4d8", "NEUTRAL": "#f59e0b",
                 "SELL": "#f97316", "STRONG_SELL": "#ef4444"}
    badge_map = {"STRONG_BUY": "badge-green", "BUY": "badge-blue", "NEUTRAL": "badge-amber",
                 "SELL": "badge-amber", "STRONG_SELL": "badge-red"}
    color = color_map.get(sig, "#64748b")
    badge_cls = badge_map.get(sig, "badge-blue")
    signals_html = "".join(
        f'<div style="font-size:0.76rem;color:#64748b;margin-top:3px;">→ {s.get("description","")[:80]}</div>'
        for s in opp.get("top_signals", [])[:2]
    )
    alloc_inr = opp.get("suggested_allocation_inr", 0)
    alloc_str = f"₹{alloc_inr:,.0f}" if alloc_inr else ""
    return f"""
    <div class="signal-card" style="--sig-color:{color}">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;">
            <div>
                <span class="signal-stock">{opp['stock']}</span>
                <span class="signal-badge {badge_cls}">{sig}</span>
            </div>
            <div style="text-align:right;">
                <div style="font-size:1.1rem;font-weight:700;color:{color};">
                    ₹{opp.get('current_price',0):,.0f}
                    <span style="font-size:0.82rem;color:{'#22c55e' if opp.get('change_pct_today',0)>=0 else '#ef4444'};">
                        {opp.get('change_pct_today',0):+.1f}%
                    </span>
                </div>
                <div style="font-size:0.72rem;color:#64748b;">
                    Conf: {opp.get('confidence',0)*100:.0f}% · HistRate: {opp.get('historical_success_rate',0)*100:.0f}%
                </div>
            </div>
        </div>
        <div class="signal-meta">{opp.get('sector','')} · RSI {opp.get('rsi',0):.0f}</div>
        <div class="signal-detail">{opp.get('rationale','')}</div>
        {signals_html}
        <div class="signal-alloc">
            💡 Suggested: {opp.get('suggested_allocation_pct',0)}% of portfolio
            {f'(≈ {alloc_str})' if alloc_str else ''}
        </div>
        <div class="signal-disclaimer"> Illustrative signal only — not a buy recommendation.</div>
    </div>
    """


def rebalancing_action_card(action: dict) -> str:
    is_sell = action["action"] == "SELL"
    cls   = "action-sell" if is_sell else "action-buy"
    color = "#ef4444" if is_sell else "#22c55e"
    icon  = " SELL" if is_sell else " BUY"
    hint  = action.get("suggestion") or action.get("fund") or ""
    return f"""
    <div class="action-card {cls}">
        <div class="action-title" style="color:{color};">
            {icon} — {action['asset_class'].upper()}
            <span style="font-size:0.8rem;color:#94a3b8;margin-left:8px;">
                ₹{action.get('amount_inr',0):,.0f} ({action.get('amount_pct',0):.0f}%)
            </span>
        </div>
        <div class="action-detail">{action.get('detail','')}</div>
        {f'<div class="action-hint">Suggestion: {hint}</div>' if hint else ''}
    </div>
    """


def audit_row_html(entry: dict) -> str:
    formula = entry.get("formula", "")[:80]
    source  = entry.get("data_source", "")
    return f"""
    <div class="audit-row">
        <span class="audit-agent">[{entry.get('agent','')}]</span>
        <span class="audit-action"> → {entry.get('action','')}</span>
        <div class="audit-formula">⊢ {formula}</div>
        <div class="audit-source">📎 {source} · {entry.get('timestamp','')[:19]}</div>
    </div>
    """


def section_title(icon: str, title: str) -> str:
    return f'<div class="section-title"><span style="font-size:1.3rem;">{icon}</span> {title}</div>'


def status_banner(message: str, type_: str = "info") -> str:
    colors = {"info": ("#00b4d8","#0f2535"), "success": ("#22c55e","#0f2515"),
              "warning": ("#f59e0b","#2a1f0a"), "error": ("#ef4444","#2a0f0f")}
    fg, bg = colors.get(type_, colors["info"])
    return f"""
    <div style="background:{bg};border:1px solid {fg}33;border-left:4px solid {fg};
                border-radius:10px;padding:14px 18px;margin:12px 0;">
        <span style="color:{fg};font-weight:600;">{message}</span>
    </div>
    """


def dimension_progress_row(name: str, score: float, status: str) -> str:
    color = "#22c55e" if score >= 70 else "#f59e0b" if score >= 40 else "#ef4444"
    return f"""
    <div style="display:flex;align-items:center;margin:8px 0;gap:12px;">
        <span style="width:180px;font-size:0.82rem;color:#e2e8f0;flex-shrink:0;">{name}</span>
        <div style="flex:1;background:#1e2535;border-radius:8px;height:14px;">
            <div style="width:{score}%;background:{color};height:14px;border-radius:8px;
                        transition:width 0.6s ease;"></div>
        </div>
        <span style="width:36px;font-weight:700;color:{color};font-size:0.88rem;text-align:right;">
            {score:.0f}
        </span>
        <span style="font-size:0.72rem;color:#64748b;width:160px;">{status}</span>
    </div>
    """
