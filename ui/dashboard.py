"""
dashboard.py
Streamlit dashboard — renders all sections of the financial report.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import json


# ─── Page config ──────────────────────────────────────────────────────────────

def setup_page():
    st.set_page_config(
        page_title="AI Money Mentor",
        page_icon="",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

        html, body, [class*="css"] {
            font-family: 'Space Grotesk', sans-serif;
        }

        .main { background: #0d1117; }

        .metric-card {
            background: linear-gradient(135deg, #1a1f2e 0%, #16213e 100%);
            border: 1px solid #2d3748;
            border-radius: 16px;
            padding: 20px;
            margin: 8px 0;
        }

        .headline-card {
            background: linear-gradient(135deg, #1a3a4a 0%, #0f2d3d 100%);
            border: 1px solid #00b4d8;
            border-radius: 16px;
            padding: 24px;
            margin: 12px 0;
            border-left: 4px solid #00b4d8;
        }

        .warning-card {
            background: linear-gradient(135deg, #3a2a1a 0%, #2d1f0f 100%);
            border: 1px solid #f0a500;
            border-radius: 12px;
            padding: 16px;
            margin: 8px 0;
            border-left: 4px solid #f0a500;
        }

        .success-card {
            background: linear-gradient(135deg, #1a3a2a 0%, #0f2d1a 100%);
            border: 1px solid #22c55e;
            border-radius: 12px;
            padding: 16px;
            margin: 8px 0;
            border-left: 4px solid #22c55e;
        }

        .section-header {
            font-size: 1.4rem;
            font-weight: 700;
            color: #e2e8f0;
            margin: 24px 0 12px 0;
            padding-bottom: 8px;
            border-bottom: 2px solid #2d3748;
        }

        .audit-entry {
            background: #161b27;
            border: 1px solid #2d3748;
            border-radius: 8px;
            padding: 12px;
            margin: 6px 0;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.78rem;
        }

        .sebi-disclaimer {
            background: #1a1a2e;
            border: 1px solid #4a5568;
            border-radius: 8px;
            padding: 12px;
            margin-top: 24px;
            font-size: 0.75rem;
            color: #718096;
        }
        </style>
    """, unsafe_allow_html=True)


# ─── Sidebar: Input collection ────────────────────────────────────────────────

def render_sidebar() -> dict:
    """Render the sidebar and collect user inputs. Returns input dict."""
    st.sidebar.markdown("##  AI Money Mentor")
    st.sidebar.markdown("*Your personal CFP — in 90 seconds*")
    st.sidebar.divider()

    inputs = {}

    # ── Demo profile quick-loader ──────────────────────────────────────────
    st.sidebar.markdown("###  Demo Profiles (Judges)")
    try:
        from data.demo_profiles import get_profile_names, load_profile
        profile_names = ["— select a profile —"] + get_profile_names()
        selected_profile = st.sidebar.selectbox("Load demo profile", profile_names, index=0)
        demo_data = {}
        if selected_profile != "— select a profile —":
            demo_data = load_profile(selected_profile)
            st.sidebar.markdown(f"*{demo_data.get('description', '')}*")
            with st.sidebar.expander("Expected insights"):
                for insight in demo_data.get("expected_insights", []):
                    st.sidebar.markdown(f"• {insight}")
    except ImportError:
        demo_data = {}

    st.sidebar.divider()

    # ── Document uploads ───────────────────────────────────────────────────
    st.sidebar.markdown("###  Upload Documents")
    inputs["form16_file"] = st.sidebar.file_uploader(
        "Form-16 PDF", type=["pdf"], help="Upload your Form-16 from your employer"
    )
    inputs["cams_file"] = st.sidebar.file_uploader(
        "CAMS / KFintech Statement", type=["pdf"], help="Download from camsonline.com"
    )

    st.sidebar.divider()

    # ── User profile ───────────────────────────────────────────────────────
    st.sidebar.markdown("###  Your Profile")
    _risk_opts = ["conservative", "moderate", "aggressive"]
    inputs["age"] = st.sidebar.slider("Age", 22, 65, int(demo_data.get("age", 32)))
    inputs["salary"] = st.sidebar.number_input(
        "Annual Income (₹)", min_value=100_000, max_value=10_000_000,
        value=int(demo_data.get("salary", 1_200_000)), step=50_000, format="%d"
    )
    inputs["monthly_expenses"] = st.sidebar.number_input(
        "Monthly Expenses (₹)", min_value=5_000, max_value=500_000,
        value=int(demo_data.get("monthly_expenses", 40_000)), step=2_000, format="%d"
    )
    inputs["retirement_age"] = st.sidebar.slider(
        "Target Retirement Age", 40, 70, int(demo_data.get("retirement_age", 60))
    )
    _default_risk_idx = _risk_opts.index(demo_data.get("risk_profile", "moderate"))
    inputs["risk_profile"] = st.sidebar.selectbox(
        "Risk Profile", _risk_opts, index=_default_risk_idx
    )

    st.sidebar.divider()

    # ── Financial snapshot ─────────────────────────────────────────────────
    st.sidebar.markdown("###  Financial Snapshot")
    inputs["emergency_fund"] = st.sidebar.number_input(
        "Emergency Fund (₹)", value=int(demo_data.get("emergency_fund", 150_000)),
        step=10_000, format="%d"
    )
    inputs["total_debt_emi"] = st.sidebar.number_input(
        "Total Monthly EMIs (₹)", value=int(demo_data.get("total_debt_emi", 0)),
        step=2_000, format="%d"
    )
    inputs["has_health_insurance"] = st.sidebar.checkbox(
        "I have health insurance", value=bool(demo_data.get("has_health_insurance", True))
    )
    inputs["has_life_insurance"] = st.sidebar.checkbox(
        "I have life insurance", value=bool(demo_data.get("has_life_insurance", False))
    )

    st.sidebar.divider()

    # ── Life event ─────────────────────────────────────────────────────────
    st.sidebar.markdown("###  Life Event (Optional)")
    event_type = st.sidebar.selectbox(
        "Select Life Event",
        ["None", "bonus", "marriage", "new_child", "inheritance", "home_purchase", "custom"],
    )
    inputs["life_event_type"] = event_type
    inputs["life_event_amount"] = 0
    inputs["life_event_query"] = ""

    if event_type not in ["None", "custom"]:
        inputs["life_event_amount"] = st.sidebar.number_input(
            "Event Amount (₹)", value=500_000, step=50_000, format="%d"
        )
    if event_type == "custom":
        inputs["life_event_query"] = st.sidebar.text_area(
            "Describe your situation", placeholder="e.g., I received ESOPs worth ₹20L..."
        )

    st.sidebar.divider()

    # ── API key ────────────────────────────────────────────────────────────
    inputs["api_key"] = st.sidebar.text_input(
        "Anthropic API Key (for Life Event AI)", type="password",
        placeholder="sk-ant-...", help="Optional — needed for AI-powered life event advice"
    )

    inputs["run"] = st.sidebar.button(
        " Run Full Analysis", use_container_width=True, type="primary"
    )

    return inputs


# ─── Dashboard sections ───────────────────────────────────────────────────────

def render_health_score(health: dict):
    """Financial Health Score gauge chart."""
    if not health or "error" in health:
        st.error("Health score unavailable.")
        return

    score = health.get("overall_score", 0)
    grade = health.get("grade", "N/A")
    dims = health.get("dimensions", {})

    st.markdown('<div class="section-header"> Financial Health Score</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 2])

    with col1:
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=score,
            domain={"x": [0, 1], "y": [0, 1]},
            title={"text": grade, "font": {"size": 18, "color": "#e2e8f0"}},
            number={"suffix": "/100", "font": {"size": 36, "color": "#00b4d8"}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#4a5568"},
                "bar": {"color": "#00b4d8"},
                "bgcolor": "#1a1f2e",
                "borderwidth": 2,
                "bordercolor": "#2d3748",
                "steps": [
                    {"range": [0, 50], "color": "#2d1f0f"},
                    {"range": [50, 70], "color": "#2d2a0f"},
                    {"range": [70, 85], "color": "#1a2d1a"},
                    {"range": [85, 100], "color": "#1a3a2a"},
                ],
                "threshold": {"line": {"color": "#22c55e", "width": 3}, "value": 85},
            },
        ))
        fig.update_layout(
            paper_bgcolor="#0d1117",
            plot_bgcolor="#0d1117",
            font={"color": "#e2e8f0"},
            height=280,
            margin=dict(l=10, r=10, t=30, b=10),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        for dim_key, dim_val in dims.items():
            dim_name = dim_key.replace("_", " ").title()
            dim_score = dim_val.get("score", 0)
            color = "#22c55e" if dim_score >= 70 else "#f0a500" if dim_score >= 40 else "#ef4444"
            st.markdown(f"""
                <div style="display:flex; align-items:center; margin:6px 0;">
                    <span style="width:200px;font-size:0.85rem;color:#e2e8f0">{dim_name}</span>
                    <div style="flex:1;background:#1a1f2e;border-radius:8px;height:16px;margin:0 12px;">
                        <div style="width:{dim_score}%;background:{color};height:16px;border-radius:8px;transition:width 0.5s;"></div>
                    </div>
                    <span style="font-weight:700;color:{color};font-size:0.9rem">{dim_score:.0f}</span>
                </div>
            """, unsafe_allow_html=True)
        
        recs = health.get("recommendations", [])
        if recs:
            st.markdown("**Top actions:**")
            for r in recs:
                st.markdown(f"- {r.get('action', '')}")


def render_tax_insights(tax: dict):
    """Tax Wizard output section."""
    if not tax or "error" in tax:
        st.error("Tax data unavailable.")
        return

    st.markdown('<div class="section-header"> Tax Insights</div>', unsafe_allow_html=True)

    old = tax.get("old_regime", {})
    new = tax.get("new_regime", {})
    rec = tax.get("recommended_regime", "new")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(
            label="Old Regime Tax",
            value=f"₹{old.get('total_tax', 0):,.0f}",
            delta=f"{old.get('effective_rate', 0):.1f}% eff. rate",
        )
    with col2:
        st.metric(
            label="New Regime Tax",
            value=f"₹{new.get('total_tax', 0):,.0f}",
            delta=f"{new.get('effective_rate', 0):.1f}% eff. rate",
        )
    with col3:
        saving = tax.get("total_additional_savings", 0) + tax.get("regime_saving", 0)
        st.metric(
            label=" Total Savings Opportunity",
            value=f"₹{saving:,.0f}",
            delta="Optimise now",
        )

    if tax.get("headline"):
        st.markdown(f"""
            <div class="headline-card">
                <strong> {tax['headline']}</strong><br>
                <small style="color:#94a3b8">{tax.get('regime_note', '')}</small>
            </div>
        """, unsafe_allow_html=True)

    missed = tax.get("missed_deductions", [])
    if missed:
        st.markdown("**Missed Deductions:**")
        for m in missed:
            st.markdown(f"""
                <div class="warning-card">
                    <strong>Section {m['section']}</strong> — 
                    Potential saving: <strong>₹{m['potential_savings']:,.0f}</strong><br>
                    <small>{m['hint']}</small>
                </div>
            """, unsafe_allow_html=True)


def render_portfolio_xray(mf: dict):
    """MF Portfolio X-Ray section."""
    if not mf or "error" in mf:
        st.error("Portfolio data unavailable.")
        return

    st.markdown('<div class="section-header"> Portfolio X-Ray</div>', unsafe_allow_html=True)

    allocation = mf.get("allocation", [])
    xirr = mf.get("xirr", {})
    er_drag = mf.get("expense_ratio_drag", {})
    benchmark = mf.get("benchmark_comparison", {})

    col1, col2 = st.columns([1, 1])

    with col1:
        if allocation:
            df = pd.DataFrame(allocation)
            fig = px.pie(
                df, values="current_value", names="fund_name",
                title="Portfolio Allocation",
                color_discrete_sequence=px.colors.sequential.Blues_r,
            )
            fig.update_layout(
                paper_bgcolor="#0d1117",
                plot_bgcolor="#0d1117",
                font={"color": "#e2e8f0"},
                showlegend=True,
                legend=dict(font=dict(size=10)),
                height=350,
                margin=dict(l=0, r=0, t=40, b=0),
            )
            fig.update_traces(textinfo="label+percent", textfont_size=10)
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.metric("Total Portfolio Value", f"₹{mf.get('portfolio_value', 0):,.0f}")
        st.metric("Portfolio XIRR", xirr.get("portfolio_xirr_pct", "N/A"))
        st.metric("Annual Fee Drag", f"₹{er_drag.get('total_annual_drag_inr', 0):,.0f}")
        st.metric("vs Nifty 50 Benchmark", benchmark.get("verdict", "N/A"))

        insights = mf.get("insights", [])
        for ins in insights:
            if ins.get("type") == "warning":
                st.markdown(f'<div class="warning-card"><strong>{ins["title"]}</strong><br><small>{ins["detail"]}</small></div>', unsafe_allow_html=True)
            elif ins.get("type") == "success":
                st.markdown(f'<div class="success-card"><strong>{ins["title"]}</strong><br><small>{ins["detail"]}</small></div>', unsafe_allow_html=True)

    # Overlap matrix
    overlap = mf.get("overlap", {})
    high = overlap.get("high_overlap_pairs", [])
    if high:
        st.markdown("** Fund Overlap Alert:**")
        for pair in high:
            st.markdown(f'<div class="warning-card">{pair["warning"]}</div>', unsafe_allow_html=True)


def render_fire_plan(fire: dict):
    """FIRE Planner section with projection chart."""
    if not fire or "error" in fire:
        st.error("FIRE plan unavailable.")
        return

    st.markdown('<div class="section-header"> FIRE Retirement Plan</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        target = fire.get("target_corpus", 0)
        st.metric("Target Corpus", f"₹{target/1e7:.2f} Cr")
    with col2:
        sip = fire.get("required_monthly_sip", 0)
        st.metric("Required Monthly SIP", f"₹{sip:,.0f}")
    with col3:
        fire_age = fire.get("fire_age", "N/A")
        st.metric("Earliest FIRE Age", str(fire_age))

    if fire.get("headline"):
        st.markdown(f'<div class="headline-card"><strong>🎯 {fire["headline"]}</strong></div>', unsafe_allow_html=True)

    # Projection chart
    projection = fire.get("projection", [])
    if projection:
        df = pd.DataFrame(projection)
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df["age"], y=df["corpus"],
            mode="lines", name="Projected Corpus",
            line=dict(color="#00b4d8", width=3),
            fill="tozeroy", fillcolor="rgba(0,180,216,0.1)",
        ))
        fig.add_trace(go.Scatter(
            x=df["age"], y=df["total_invested"],
            mode="lines", name="Total Invested",
            line=dict(color="#f0a500", width=2, dash="dash"),
        ))
        target_corpus = fire.get("target_corpus", 0)
        fig.add_hline(
            y=target_corpus, line_dash="dot", line_color="#22c55e",
            annotation_text=f"Target: ₹{target_corpus/1e7:.1f}Cr",
            annotation_position="top right",
        )
        fig.update_layout(
            title="Corpus Growth Projection",
            xaxis_title="Age",
            yaxis_title="Amount (₹)",
            paper_bgcolor="#0d1117",
            plot_bgcolor="#0d1117",
            font={"color": "#e2e8f0"},
            xaxis=dict(gridcolor="#1a2035"),
            yaxis=dict(gridcolor="#1a2035"),
            legend=dict(bgcolor="#1a1f2e"),
            height=380,
        )
        st.plotly_chart(fig, use_container_width=True)


def render_life_event(life_event: dict | None):
    """Life Event AI advice section."""
    if not life_event:
        return

    st.markdown('<div class="section-header"> Life Event Advisory</div>', unsafe_allow_html=True)

    advice = life_event.get("advice", {})
    source = life_event.get("source", "")
    event_desc = life_event.get("event_description", "")

    st.markdown(f"**Event:** {event_desc}")
    st.markdown(f"*Source: {source}*")

    if isinstance(advice, dict) and "error" not in advice:
        if "immediate_actions" in advice:
            st.markdown("** Immediate Actions:**")
            for action in advice.get("immediate_actions", []):
                st.markdown(f"- {action}")

        col1, col2 = st.columns(2)
        with col1:
            if "short_term_plan" in advice:
                st.markdown(f"** Short-term Plan:**\n{advice['short_term_plan']}")
        with col2:
            if "long_term_plan" in advice:
                st.markdown(f"** Long-term Plan:**\n{advice['long_term_plan']}")

        if "risks" in advice:
            st.markdown("** Key Risks:**")
            for r in advice.get("risks", []):
                st.markdown(f"- {r}")

        disclaimer = advice.get("disclaimer", "")
        if disclaimer:
            st.markdown(f'<div class="sebi-disclaimer"> <em>{disclaimer}</em></div>', unsafe_allow_html=True)
    elif "raw_advice" in advice:
        st.markdown(advice["raw_advice"])
    else:
        st.json(advice)


def render_audit_panel(audit_entries: list):
    """Explainability / audit trail panel."""
    st.markdown('<div class="section-header"> How Was This Calculated? (Audit Trail)</div>', unsafe_allow_html=True)

    if not audit_entries:
        st.info("No audit entries yet. Run an analysis first.")
        return

    agents = list(dict.fromkeys(e.get("agent", "") for e in audit_entries))
    selected_agent = st.selectbox("Filter by agent:", ["All"] + agents)

    filtered = audit_entries if selected_agent == "All" else [
        e for e in audit_entries if e.get("agent") == selected_agent
    ]

    for entry in filtered:
        with st.expander(
            f"[{entry.get('agent', '')}] {entry.get('action', '')} — {entry.get('timestamp', '')}",
            expanded=False,
        ):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**Formula:** `{entry.get('formula', 'N/A')}`")
                st.markdown(f"**Data source:** {entry.get('data_source', 'N/A')}")
            with col2:
                if entry.get("input"):
                    st.markdown("**Input:**")
                    st.json(entry["input"])
            if entry.get("output"):
                st.markdown("**Output:**")
                st.json(entry["output"])


def render_sebi_disclaimer():
    st.markdown("""
        <div class="sebi-disclaimer">
             <strong>SEBI Disclaimer:</strong> AI Money Mentor is an educational tool and does not 
            constitute investment or financial advice. All outputs are illustrative only. 
            Past returns are not indicative of future results. Please consult a SEBI-registered 
            Investment Adviser (RIA) before making any financial decisions. 
            PII data is not stored or shared.
        </div>
    """, unsafe_allow_html=True)
