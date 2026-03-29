"""
app.py  ·  AI Money Mentor v2 — Financial AI Operating System
Run:  streamlit run app.py
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
import time

st.set_page_config(
    page_title="AI Money Mentor",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

from ui.metrics_cards import (
    inject_card_css, kpi_card, impact_hero_card, signal_card,
    rebalancing_action_card, audit_row_html, section_title,
    status_banner, dimension_progress_row,
)
from ui.visualizations import (
    health_score_gauge, health_radar_chart, portfolio_allocation_pie,
    allocation_comparison_bar, fire_projection_chart, sector_performance_bar,
    financial_impact_waterfall, tax_regime_comparison, opportunity_confidence_chart,
    xirr_benchmark_bar, missed_deductions_bar, portfolio_impact_gauge,
)
from ui.signal_dashboard import render_signal_dashboard
from ui.generate_report import generate_markdown_report
from orchestrator.master_agent import MasterOrchestratorAgent, AnalysisState
from data.demo_profiles import DEMO_PROFILES, load_profile, get_profile_names
from tools.demo_data_generator import generate_full_demo_report


def _inject_global_css():
    inject_card_css()
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
    html,body,[class*="css"]{font-family:'Space Grotesk',sans-serif;}
    #MainMenu,footer,header{visibility:hidden;}
    .stApp{background:#0d1117;}
    .block-container{padding:0 2rem 2rem 2rem;max-width:1400px;}
    .nav-bar{background:linear-gradient(90deg,#0d1117 0%,#161b27 100%);border-bottom:1px solid #1e2535;
        padding:14px 24px;display:flex;align-items:center;justify-content:space-between;
        margin:-2rem -2rem 2rem -2rem;position:sticky;top:0;z-index:999;}
    .nav-logo{font-size:1.3rem;font-weight:700;color:#e2e8f0;display:flex;align-items:center;gap:10px;}
    .nav-logo span{color:#00b4d8;}
    .nav-tagline{font-size:0.72rem;color:#64748b;letter-spacing:0.06em;}
    .nav-status{display:flex;align-items:center;gap:8px;font-size:0.78rem;color:#64748b;}
    .status-dot{width:8px;height:8px;border-radius:50%;background:#22c55e;animation:pulse-dot 2s infinite;}
    @keyframes pulse-dot{0%,100%{opacity:1;transform:scale(1);}50%{opacity:0.5;transform:scale(1.3);}}
    .stTabs [data-baseweb="tab-list"]{background:#161b27;border-radius:12px;padding:4px;gap:2px;border:1px solid #1e2535;}
    .stTabs [data-baseweb="tab"]{border-radius:8px;padding:8px 16px;font-size:0.82rem;font-weight:600;color:#64748b;border:none;}
    .stTabs [aria-selected="true"]{background:#1e2535 !important;color:#00b4d8 !important;}
    [data-testid="stMetric"]{background:#161b27;border:1px solid #1e2535;border-radius:12px;padding:16px;}
    [data-testid="stMetricValue"]{color:#00b4d8;font-size:1.6rem !important;}
    [data-testid="stMetricLabel"]{color:#64748b;font-size:0.75rem !important;}
    .stButton>button[kind="primary"]{background:linear-gradient(135deg,#00b4d8,#0077b6) !important;
        border:none !important;border-radius:10px !important;font-weight:600 !important;
        padding:12px 28px !important;color:#fff !important;
        box-shadow:0 4px 15px rgba(0,180,216,0.3) !important;}
    .stButton>button:not([kind="primary"]){background:#1e2535 !important;border:1px solid #2d3748 !important;
        border-radius:10px !important;color:#e2e8f0 !important;font-weight:600 !important;}
    .stDownloadButton>button{background:#1e2535 !important;border:1px solid #00b4d8 !important;
        border-radius:10px !important;color:#00b4d8 !important;font-weight:600 !important;width:100% !important;}
    /* ── EXPANDER ── */
    .streamlit-expanderHeader,
    [data-testid="stExpander"]>details>summary{
        background:#161b27 !important;border-radius:8px !important;
        color:#94a3b8 !important;font-size:0.82rem !important;
        border:1px solid #1e2535 !important;
    }
    [data-testid="stExpander"]>details{
        background:#0f1420 !important;border:1px solid #1e2535 !important;border-radius:10px !important;
    }
    [data-testid="stExpander"]>details>summary:hover{color:#00b4d8 !important;border-color:#00b4d855 !important;}
    [data-testid="stExpander"] p,[data-testid="stExpander"] li,
    [data-testid="stExpander"] span,[data-testid="stExpander"] code{color:#cbd5e1 !important;}
    /* ── SELECTBOXES (main area) ── */
    .stSelectbox>div>div{
        background:#161b27 !important;border:1px solid #2d3748 !important;
        border-radius:8px !important;color:#e2e8f0 !important;
    }
    .stSelectbox>div>div:hover{border-color:#00b4d8 !important;}
    /* ── DROPDOWN POPOVER (all selectboxes) ── */
    [data-baseweb="popover"]{background:#161b27 !important;}
    [data-baseweb="popover"] *{color:#e2e8f0 !important;}
    [data-baseweb="popover"] ul,[data-baseweb="menu"]{
        background:#161b27 !important;border:1px solid #2d3748 !important;border-radius:10px !important;
    }
    [data-baseweb="menu"] li,[data-baseweb="menu"] [role="option"],
    [data-baseweb="menu"] li span,[data-baseweb="menu"] [role="option"] span,
    [data-baseweb="menu"] li div,[data-baseweb="menu"] [role="option"] div{
        background:#161b27 !important;color:#e2e8f0 !important;font-size:0.84rem !important;
    }
    [data-baseweb="menu"] li:hover,[data-baseweb="menu"] [role="option"]:hover,
    [data-baseweb="menu"] [aria-selected="true"],
    [data-baseweb="menu"] li:hover span,[data-baseweb="menu"] li:hover div{
        background:#1e2535 !important;color:#00b4d8 !important;
    }
    /* Nuke ALL listbox/option backgrounds and force text */
    [role="listbox"],[role="listbox"] *{
        background:#161b27 !important;color:#e2e8f0 !important;
    }
    [role="option"]:hover,[role="option"]:hover *{
        background:#1e2535 !important;color:#00b4d8 !important;
    }
    [role="option"][aria-selected="true"],[role="option"][aria-selected="true"] *{
        background:#1a2535 !important;color:#00b4d8 !important;
    }
    /* Target the actual text node wrapper Streamlit uses */
    li[role="option"] div,li[role="option"] span,
    li[class*="option"] div,li[class*="option"] span{
        color:#e2e8f0 !important;
    }
    li[role="option"]:hover div,li[role="option"]:hover span{
        color:#00b4d8 !important;
    }
    /* ── BULLET POINTS / MARKDOWN TEXT ── */
    .stMarkdown li{color:#94a3b8 !important;font-size:0.85rem !important;line-height:1.7;}
    .stMarkdown p{color:#94a3b8 !important;}
    .stMarkdown em{color:#64748b !important;}
    .stMarkdown strong{color:#e2e8f0 !important;}
    /* ── CODE + JSON ── */
    .stCode,.stCodeBlock{background:#0d1117 !important;border:1px solid #1e2535 !important;border-radius:8px !important;}
    .stCode code,.stCodeBlock code{color:#7dd3fc !important;}
    [data-testid="stJson"]{background:#0d1117 !important;border:1px solid #1e2535 !important;border-radius:8px !important;}
    hr{border-color:#1e2535 !important;}
    /* ── SIDEBAR PROFESSIONAL STYLING ── */
    [data-testid="stSidebar"]{
        background:linear-gradient(180deg,#0d1117 0%,#0f1520 50%,#0d1117 100%) !important;
        border-right:1px solid #00b4d833 !important;
        padding-top:0 !important;
    }
    [data-testid="stSidebar"]>div:first-child{padding-top:1rem;}

    /* Sidebar section headers (## text) */
    [data-testid="stSidebar"] h2{
        font-size:1rem !important;font-weight:700 !important;
        color:#e2e8f0 !important;letter-spacing:0.04em;
        border-bottom:1px solid #1e2535;padding-bottom:8px;margin-bottom:4px;
    }
    /* Sidebar sub-headers (### text) */
    [data-testid="stSidebar"] h3{
        font-size:0.72rem !important;font-weight:700 !important;
        color:#00b4d8 !important;letter-spacing:0.12em;
        text-transform:uppercase !important;margin-bottom:6px !important;
        margin-top:4px !important;
    }
    /* All sidebar labels and text */
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stSlider label,
    [data-testid="stSidebar"] .stNumberInput label,
    [data-testid="stSidebar"] .stCheckbox label,
    [data-testid="stSidebar"] .stFileUploader label{
        color:#cbd5e1 !important;font-size:0.78rem !important;font-weight:500 !important;
    }
    /* Selectbox styling */
    [data-testid="stSidebar"] .stSelectbox>div>div{
        background:#161b27 !important;border:1px solid #2d3748 !important;
        border-radius:8px !important;color:#e2e8f0 !important;
    }
    [data-testid="stSidebar"] .stSelectbox>div>div:hover{border-color:#00b4d8 !important;}
    /* Number inputs */
    [data-testid="stSidebar"] .stNumberInput input{
        background:#161b27 !important;border:1px solid #2d3748 !important;
        border-radius:8px !important;color:#e2e8f0 !important;
    }
    [data-testid="stSidebar"] .stNumberInput input:focus{border-color:#00b4d8 !important;}
    /* Text inputs */
    [data-testid="stSidebar"] .stTextInput input{
        background:#161b27 !important;border:1px solid #2d3748 !important;
        border-radius:8px !important;color:#e2e8f0 !important;
    }
    /* Slider track and thumb */
    [data-testid="stSidebar"] .stSlider [data-baseweb="slider"] div[role="slider"]{
        background:#00b4d8 !important;border-color:#00b4d8 !important;
    }
    [data-testid="stSidebar"] .stSlider [data-baseweb="slider"] div[data-testid="stTickBar"]{
        color:#475569 !important;
    }
    /* Slider value text */
    [data-testid="stSidebar"] .stSlider p{color:#94a3b8 !important;font-size:0.75rem !important;}
    /* Checkbox */
    [data-testid="stSidebar"] .stCheckbox span{color:#cbd5e1 !important;}
    /* Caption / small text */
    [data-testid="stSidebar"] .stCaption,
    [data-testid="stSidebar"] small,
    [data-testid="stSidebar"] p{color:#64748b !important;font-size:0.75rem !important;}
    /* Info boxes in sidebar */
    [data-testid="stSidebar"] .stAlert{
        background:#0f2035 !important;border:1px solid #00b4d833 !important;
        border-radius:8px !important;color:#7dd3fc !important;
    }
    /* Divider */
    [data-testid="stSidebar"] hr{border-color:#1e2535 !important;margin:12px 0 !important;}
    /* File uploader */
    [data-testid="stSidebar"] [data-testid="stFileUploader"]{
        background:#161b27 !important;border:1px dashed #2d3748 !important;
        border-radius:10px !important;
    }
    [data-testid="stSidebar"] [data-testid="stFileUploader"]:hover{border-color:#00b4d8 !important;}
    [data-testid="stSidebar"] [data-testid="stFileUploader"] span{color:#94a3b8 !important;}
    [data-testid="stSidebar"] [data-testid="stFileUploader"] button{
        background:#1e2535 !important;color:#e2e8f0 !important;
        border:1px solid #2d3748 !important;border-radius:6px !important;
    }
    /* Text area */
    [data-testid="stSidebar"] .stTextArea textarea{
        background:#161b27 !important;border:1px solid #2d3748 !important;
        border-radius:8px !important;color:#e2e8f0 !important;
    }
    .welcome-card{background:linear-gradient(145deg,#161b27,#1a2035);border:1px solid #1e2535;
        border-radius:20px;padding:32px 24px;text-align:center;transition:all 0.3s;}
    .welcome-card:hover{border-color:#00b4d8;transform:translateY(-4px);box-shadow:0 12px 40px rgba(0,180,216,0.15);}
    .sebi-bar{background:#0f1420;border-top:1px solid #1e2535;border-radius:10px;padding:10px 16px;
        font-size:0.7rem;color:#475569;margin-top:24px;text-align:center;}

    /* ── PERMANENT SIDEBAR FIX ── */
    /* Always keep sidebar expanded and visible */
    section[data-testid="stSidebar"] {
        display: block !important;
        visibility: visible !important;
        min-width: 300px !important;
        max-width: 320px !important;
        transform: translateX(0px) !important;
        margin-left: 0px !important;
    }
    /* Hide the collapse arrow button so users can never accidentally close it */
    [data-testid="collapsedControl"] {
        display: none !important;
    }
    /* Also handle the aria-expanded=false state that Streamlit sets when collapsed */
    section[data-testid="stSidebar"][aria-expanded="false"] {
        min-width: 300px !important;
        max-width: 320px !important;
        transform: translateX(0px) !important;
        margin-left: 0px !important;
    }
    </style>
    """, unsafe_allow_html=True)


def _render_navbar(status="Ready"):
    st.markdown(f"""
    <div class="nav-bar">
        <div>
            <div class="nav-logo"> AI <span>Money Mentor</span></div>
            <div class="nav-tagline">9-Agent Financial Intelligence Platform · ET AI Hackathon</div>
        </div>
        <div class="nav-status"><div class="status-dot"></div>{status}</div>
    </div>""", unsafe_allow_html=True)


def _render_sidebar():
    inputs = {}
    with st.sidebar:
        st.markdown("##  Configuration")
        st.divider()
        st.markdown("###  Demo Profiles")
        pnames = ["— manual input —"] + get_profile_names()
        sel = st.selectbox("Load demo profile", pnames, index=0, key="dp_sel")
        demo = {}
        if sel != "— manual input —":
            demo = load_profile(sel)
            st.info(f"*{demo.get('description','')}*", icon="ℹ️")
        st.divider()
        st.markdown("###  Documents")
        inputs["form16_file"] = st.file_uploader("Form-16 PDF", type=["pdf"], key="f16")
        inputs["cams_file"]   = st.file_uploader("CAMS Statement PDF", type=["pdf"], key="cams")
        st.caption("Leave blank to use demo data")
        st.divider()
        st.markdown("###  Profile")
        ro = ["conservative","moderate","aggressive"]
        inputs["age"]              = st.slider("Age", 22, 65, int(demo.get("age",32)), key="age_in")
        inputs["salary"]           = st.number_input("Annual Income (₹)", 100_000, 10_000_000, int(demo.get("salary",1_200_000)), 50_000, key="sal_in")
        inputs["monthly_expenses"] = st.number_input("Monthly Expenses (₹)", 5_000, 500_000, int(demo.get("monthly_expenses",40_000)), 2_000, key="exp_in")
        inputs["retirement_age"]   = st.slider("Retirement Age", 40, 70, int(demo.get("retirement_age",60)), key="ret_in")
        inputs["risk_profile"]     = st.selectbox("Risk Profile", ro, index=ro.index(demo.get("risk_profile","moderate")), key="risk_in")
        st.divider()
        st.markdown("###  Snapshot")
        inputs["emergency_fund"]       = st.number_input("Emergency Fund (₹)", value=int(demo.get("emergency_fund",150_000)), step=10_000, key="ef_in")
        inputs["total_debt_emi"]       = st.number_input("Monthly EMI (₹)", value=int(demo.get("total_debt_emi",0)), step=2_000, key="emi_in")
        inputs["has_health_insurance"] = st.checkbox("Health Insurance", value=bool(demo.get("has_health_insurance",True)), key="hi_in")
        inputs["has_life_insurance"]   = st.checkbox("Life Insurance", value=bool(demo.get("has_life_insurance",False)), key="li_in")
        st.divider()
        st.markdown("###  Life Event")
        ev_opts = ["None","bonus","marriage","new_child","inheritance","home_purchase","custom"]
        inputs["life_event_type"]   = st.selectbox("Event", ev_opts, key="ev_in")
        inputs["life_event_amount"] = 0
        inputs["life_event_query"]  = ""
        if inputs["life_event_type"] not in ["None","custom"]:
            inputs["life_event_amount"] = st.number_input("Amount (₹)", value=500_000, step=50_000, key="evamt_in")
        if inputs["life_event_type"] == "custom":
            inputs["life_event_query"] = st.text_area("Describe situation", key="evq_in")
        st.divider()
        inputs["api_key"]        = st.text_input("Anthropic API Key", type="password", key="api_in", placeholder="sk-ant-... (optional)")
        inputs["use_demo_data"]  = st.checkbox(" Instant demo mode", value=(sel != "— manual input —"), key="demo_in")
        inputs["demo_profile_key"] = _pkey(sel)
    return inputs


def _pkey(n):
    if "Fresher" in n: return "fresher"
    if "Mid"     in n: return "mid_career"
    if "Retire"  in n: return "senior"
    if "Loan"    in n: return "home_loan"
    return "mid_career"


def _build_state(inputs):
    state = {
        "age":inputs["age"],"salary":inputs["salary"],"monthly_expenses":inputs["monthly_expenses"],
        "retirement_age":inputs["retirement_age"],"risk_profile":inputs["risk_profile"],
        "emergency_fund":inputs["emergency_fund"],"total_debt_emi":inputs["total_debt_emi"],
        "has_health_insurance":inputs["has_health_insurance"],"has_life_insurance":inputs["has_life_insurance"],
        "goals":[],"errors":[],"status":"idle",
    }
    f = inputs.get("form16_file")
    if f:  state["form16_bytes"] = f.read()
    c = inputs.get("cams_file")
    if c:  state["cams_bytes"]   = c.read()
    ev = inputs.get("life_event_type","None")
    if ev != "None":
        state["life_event"] = {"type":ev,"params":{"amount":inputs.get("life_event_amount",0)},"query":inputs.get("life_event_query","")}
    return state


def _render_welcome():
    st.markdown("""
    <div style="text-align:center;padding:20px 0 32px;">
        <div style="font-size:3.5rem;margin-bottom:16px;"></div>
        <h1 style="font-size:2.6rem;font-weight:700;color:#e2e8f0;margin:0;">AI Money Mentor</h1>
        <p style="color:#64748b;font-size:1rem;margin-top:12px;max-width:560px;margin-left:auto;margin-right:auto;">
            9-agent financial intelligence platform. Form-16 → full financial plan in 90 seconds. Zero cost. Full explainability.
        </p>
    </div>""", unsafe_allow_html=True)
    cols = st.columns(4, gap="medium")
    for col,(icon,title,desc) in zip(cols,[
        ("","Tax Intelligence","Old vs New regime · Missed deductions · ₹X savings"),
        ("","Portfolio X-Ray","XIRR · Fund overlap · Expense ratio drag · Alpha"),
        ("","Opportunity Radar","RSI · MACD · Bollinger · Ranked by confidence"),
        ("","FIRE Planner","Target corpus · Required SIP · Projection chart"),
    ]):
        with col:
            st.markdown(f"""<div class="welcome-card">
                <div style="font-size:2.6rem;margin-bottom:10px;">{icon}</div>
                <div style="font-size:1rem;font-weight:700;color:#00b4d8;margin-bottom:6px;">{title}</div>
                <div style="font-size:0.8rem;color:#64748b;line-height:1.5;">{desc}</div>
            </div>""", unsafe_allow_html=True)
    st.markdown("""<br><div style="background:#161b27;border:1px solid #1e2535;border-radius:16px;padding:22px;">
        <div style="text-align:center;font-size:0.7rem;letter-spacing:0.1em;color:#64748b;margin-bottom:14px;">IMPACT MODEL</div>
        <div style="display:flex;justify-content:space-around;flex-wrap:wrap;gap:14px;">
            <div style="text-align:center;"><div style="font-size:1.5rem;font-weight:700;color:#00b4d8;">8.9 Cr</div><div style="font-size:0.7rem;color:#64748b;">Active taxpayers</div></div>
            <div style="text-align:center;"><div style="font-size:1.5rem;font-weight:700;color:#22c55e;">₹8,400</div><div style="font-size:0.7rem;color:#64748b;">Avg tax saving/user</div></div>
            <div style="text-align:center;"><div style="font-size:1.5rem;font-weight:700;color:#f59e0b;">14 Cr</div><div style="font-size:0.7rem;color:#64748b;">Demat accounts</div></div>
            <div style="text-align:center;"><div style="font-size:1.5rem;font-weight:700;color:#a78bfa;">₹840/yr</div><div style="font-size:0.7rem;color:#64748b;">ER drag per portfolio</div></div>
            <div style="text-align:center;"><div style="font-size:1.5rem;font-weight:700;color:#f472b6;">&lt;90s</div><div style="font-size:0.7rem;color:#64748b;">Report generation</div></div>
            <div style="text-align:center;"><div style="font-size:1.5rem;font-weight:700;color:#34d399;">₹0</div><div style="font-size:0.7rem;color:#64748b;">Cost vs ₹25k/yr CFP</div></div>
        </div>
    </div>
    <div style="text-align:center;margin-top:28px;color:#475569;font-size:0.85rem;">
        ← Open sidebar · select a demo profile · click <strong style="color:#00b4d8;">Run AI Financial Analysis</strong>
    </div>""", unsafe_allow_html=True)


def _render_dashboard(report, inputs):
    summary = report.get("summary",{})
    cfp_roi = report.get("financial_impact",{}).get("cfp_comparison",{}).get("roi_multiple",0)
    c1,c2,c3,c4,c5 = st.columns(5)
    c1.metric("Annual Income",   f"₹{summary.get('salary',0)/1e5:.1f}L")
    c2.metric("Portfolio Value", f"₹{summary.get('portfolio_value',0)/1e5:.1f}L")
    c3.metric("Health Score",    f"{summary.get('health_score',0):.0f}/100", delta=summary.get("health_grade",""))
    c4.metric(" AI Value",     f"₹{summary.get('total_impact_inr',0):,.0f}")
    c5.metric("CFP ROI",         f"{cfp_roi:.1f}×", delta="vs ₹25,000/yr CFP")
    st.markdown("---")
    dl = st.columns([3,1,3])[1]
    with dl:
        st.download_button(" Download Report", data=generate_markdown_report(report),
                           file_name="ai_money_mentor_report.md", mime="text/markdown", use_container_width=True)
    st.markdown("<br>", unsafe_allow_html=True)
    tabs = st.tabs([" Overview"," Tax"," Portfolio"," Optimiser",
                    " Radar"," Markets"," FIRE"," Impact"," Life Event"," Audit"])
    with tabs[0]: _tab_overview(report)
    with tabs[1]: _tab_tax(report)
    with tabs[2]: _tab_portfolio(report)
    with tabs[3]: _tab_optimizer(report)
    with tabs[4]: render_signal_dashboard(report.get("opportunity_radar",{}))
    with tabs[5]: _tab_market(report)
    with tabs[6]: _tab_fire(report)
    with tabs[7]: _tab_impact(report)
    with tabs[8]: _tab_life_event(report)
    with tabs[9]: _tab_audit(report)
    st.markdown("""<div class="sebi-bar"> <strong>SEBI Disclaimer:</strong> Educational tool only.
        Not investment advice. Consult a SEBI-registered adviser before any financial decisions.</div>""",
        unsafe_allow_html=True)


def _tab_overview(report):
    health = report.get("money_health",{}); tax = report.get("tax_insights",{})
    mf = report.get("portfolio_xray",{}); fire = report.get("fire_plan",{})
    impact = report.get("financial_impact",{}); radar = report.get("opportunity_radar",{})
    st.markdown(section_title("","Financial Command Center"), unsafe_allow_html=True)
    cg,cr = st.columns(2)
    with cg:
        if health.get("overall_score"):
            st.plotly_chart(health_score_gauge(health["overall_score"],health.get("grade","")), use_container_width=True)
    with cr:
        if health.get("dimensions"):
            st.plotly_chart(health_radar_chart(health["dimensions"]), use_container_width=True)
    st.markdown("**Health Dimensions:**")
    for k,v in health.get("dimensions",{}).items():
        st.markdown(dimension_progress_row(k.replace("_"," ").title(),v.get("score",0),v.get("status","")), unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    tax_s = tax.get("total_additional_savings",0)+tax.get("regime_saving",0)
    c1,c2,c3,c4,c5 = st.columns(5)
    c1.markdown(kpi_card("Tax Savings",f"₹{tax_s:,.0f}","Annual",badge="ACT NOW",badge_type="amber",accent="#f59e0b"), unsafe_allow_html=True)
    c2.markdown(kpi_card("XIRR",mf.get("xirr",{}).get("portfolio_xirr_pct","—"),"vs 14% Nifty",badge="LIVE",badge_type="green",accent="#22c55e"), unsafe_allow_html=True)
    c3.markdown(kpi_card("Retirement",f"₹{fire.get('target_corpus',0)/1e7:.1f}Cr","Target corpus",accent="#a78bfa"), unsafe_allow_html=True)
    c4.markdown(kpi_card("Signals",str(radar.get("signals_found",0)),"Buy signals",badge="RADAR",badge_type="blue",accent="#00b4d8"), unsafe_allow_html=True)
    c5.markdown(kpi_card("AI Value",f"₹{impact.get('total_annual_impact_inr',0):,.0f}","Annual ₹0 cost",badge="HIGH ROI",badge_type="green",accent="#22c55e"), unsafe_allow_html=True)
    for r in health.get("recommendations",[]):
        st.markdown(status_banner(f"**{r['dimension']}** ({r['score']:.0f}/100) — {r['action']}","warning" if r["score"]<50 else "info"), unsafe_allow_html=True)


def _tab_tax(report):
    tax = report.get("tax_insights",{})
    if not tax or "error" in tax: st.error("Tax data unavailable."); return
    st.markdown(section_title("","Tax Intelligence"), unsafe_allow_html=True)
    st.markdown(status_banner(f" {tax.get('headline','')}","success"), unsafe_allow_html=True)
    old=tax.get("old_regime",{}); new=tax.get("new_regime",{})
    saving = tax.get("total_additional_savings",0)+tax.get("regime_saving",0)
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Old Regime Tax", f"₹{old.get('total_tax',0):,.0f}", f"{old.get('effective_rate',0):.1f}%")
    c2.metric("New Regime Tax", f"₹{new.get('total_tax',0):,.0f}", f"{new.get('effective_rate',0):.1f}%")
    c3.metric("Recommended",    tax.get("recommended_regime","new").upper())
    c4.metric("Total Savings",  f"₹{saving:,.0f}")
    st.markdown("<br>", unsafe_allow_html=True)
    cl,cr = st.columns(2)
    with cl:
        st.plotly_chart(tax_regime_comparison(old.get("total_tax",0),new.get("total_tax",0),old.get("total_deductions",0),old.get("gross_salary",0)), use_container_width=True)
    with cr:
        missed = tax.get("missed_deductions",[])
        if missed: st.plotly_chart(missed_deductions_bar(missed), use_container_width=True)
        else: st.success(" All major deductions claimed!")
    for m in tax.get("missed_deductions",[]):
        st.markdown(f"""<div style="background:#161b27;border:1px solid #f59e0b33;border-left:3px solid #f59e0b;border-radius:10px;padding:14px;margin:6px 0;">
            <div style="display:flex;justify-content:space-between;"><strong style="color:#f59e0b;">Section {m['section']}</strong>
            <span style="color:#22c55e;font-weight:700;">Save ₹{m['potential_savings']:,.0f}/yr</span></div>
            <div style="font-size:0.82rem;color:#94a3b8;margin-top:6px;">{m['hint']}</div></div>""", unsafe_allow_html=True)


def _tab_portfolio(report):
    mf = report.get("portfolio_xray",{})
    if not mf or "error" in mf: st.error("Portfolio data unavailable."); return
    st.markdown(section_title("","Portfolio X-Ray"), unsafe_allow_html=True)
    st.markdown(status_banner(mf.get("headline",""),"info"), unsafe_allow_html=True)
    xirr=mf.get("xirr",{}); er=mf.get("expense_ratio_drag",{}); div=mf.get("diversification",{}); bench=mf.get("benchmark_comparison",{})
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Portfolio",       f"₹{mf.get('portfolio_value',0):,.0f}")
    c2.metric("XIRR",            xirr.get("portfolio_xirr_pct","—"), bench.get("alpha_pct",""))
    c3.metric("Diversification", f"{div.get('diversification_score',0):.0f}/100")
    c4.metric("Fee Drag",        f"₹{er.get('total_annual_drag_inr',0):,.0f}", f"Save ₹{er.get('potential_saving_vs_index',0):,.0f}")
    cl,cr = st.columns(2)
    with cl:
        if mf.get("allocation"):
            st.plotly_chart(portfolio_allocation_pie(mf["allocation"]), use_container_width=True)
    with cr:
        fxirrs = xirr.get("fund_xirrs",[])
        if fxirrs: st.plotly_chart(xirr_benchmark_bar(fxirrs), use_container_width=True)
    for ins in mf.get("insights",[]):
        t = "warning" if ins["type"]=="warning" else "success"
        st.markdown(status_banner(f"**{ins['title']}** — {ins['detail']}",t), unsafe_allow_html=True)
    for pair in mf.get("overlap",{}).get("high_overlap_pairs",[]):
        st.markdown(status_banner(f" {pair['warning']}","warning"), unsafe_allow_html=True)


def _tab_optimizer(report):
    opt = report.get("portfolio_optimizer",{})
    if not opt or "error" in opt: st.info("Optimizer data not available."); return
    st.markdown(section_title("","Portfolio Optimiser"), unsafe_allow_html=True)
    for w in opt.get("concentration_warnings",[]):
        st.markdown(status_banner(w["message"],"warning"), unsafe_allow_html=True)
    cl,cr = st.columns(2)
    with cl:
        if opt.get("current_allocation") and opt.get("target_allocation"):
            st.plotly_chart(allocation_comparison_bar(opt["current_allocation"],opt["target_allocation"]), use_container_width=True)
    with cr:
        st.markdown("**Rebalancing Actions:**")
        acts = opt.get("rebalancing_actions",[])
        if not acts: st.success("Portfolio is well-balanced!")
        for a in acts: st.markdown(rebalancing_action_card(a), unsafe_allow_html=True)
    opt_er = opt.get("optimized_er",{})
    if opt_er.get("annual_saving_inr",0)>0:
        st.markdown(status_banner(f" **Fee Optimisation:** {opt_er.get('note','')}","success"), unsafe_allow_html=True)


def _tab_market(report):
    intel = report.get("market_intelligence",{})
    if not intel or "error" in intel: st.info("Market intelligence not available."); return
    st.markdown(section_title("","Market Intelligence"), unsafe_allow_html=True)
    ms=intel.get("market_summary",{}); impact=intel.get("portfolio_impact",{}); narr=intel.get("narrative",{})
    n50=ms.get("nifty50",{}); nb=ms.get("nifty_bank",{}); ni=ms.get("nifty_it",{})
    imp_inr=impact.get("total_impact_inr",0); imp_pct=impact.get("total_impact_pct",0)
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Nifty 50",   f"{n50.get('current',0):,.0f}", f"{n50.get('change_pct',0):+.2f}%")
    c2.metric("Nifty Bank", f"{nb.get('current',0):,.0f}",  f"{nb.get('change_pct',0):+.2f}%")
    c3.metric("Nifty IT",   f"{ni.get('current',0):,.0f}",  f"{ni.get('change_pct',0):+.2f}%")
    c4.metric("Portfolio Impact", f"{'+'if imp_inr>=0 else ''}₹{abs(imp_inr):,.0f}", f"{imp_pct:+.2f}%")
    cl,cr = st.columns(2)
    with cl:
        if intel.get("sector_performance"):
            st.plotly_chart(sector_performance_bar(intel["sector_performance"]), use_container_width=True)
    with cr:
        st.markdown(f"""<div style="background:#161b27;border:1px solid #1e2535;border-radius:14px;padding:20px;min-height:300px;">
            <div style="font-size:0.7rem;letter-spacing:0.08em;color:#64748b;margin-bottom:10px;">TODAY'S MARKET NARRATIVE</div>
            <div style="font-size:1rem;font-weight:700;color:#e2e8f0;margin-bottom:10px;">{narr.get('market_mood','')}</div>
            <div style="font-size:0.84rem;color:#94a3b8;line-height:1.65;">{narr.get('summary','')}</div>
        </div>""", unsafe_allow_html=True)
    for wp in intel.get("watchpoints",[]):
        st.markdown(f"""<div style="display:flex;align-items:flex-start;gap:10px;padding:8px 14px;
            background:#161b27;border:1px solid #1e2535;border-left:3px solid #00b4d8;
            border-radius:8px;margin-bottom:6px;">
            <span style="color:#00b4d8;font-size:0.85rem;">◆</span>
            <span style="color:#cbd5e1;font-size:0.84rem;line-height:1.6;">{wp}</span>
        </div>""", unsafe_allow_html=True)


def _tab_fire(report):
    fire = report.get("fire_plan",{})
    if not fire or "error" in fire: st.error("FIRE plan unavailable."); return
    st.markdown(section_title("","FIRE Retirement Plan"), unsafe_allow_html=True)
    st.markdown(status_banner(fire.get("headline",""),"info"), unsafe_allow_html=True)
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Target Corpus",  f"₹{fire.get('target_corpus',0)/1e7:.2f}Cr")
    c2.metric("Required SIP",   f"₹{fire.get('required_monthly_sip',0):,.0f}/mo")
    c3.metric("Years to FIRE",  str(fire.get("years_to_retirement","—")))
    c4.metric("Earliest FIRE",  f"Age {fire.get('fire_age','—')}")
    if fire.get("projection"):
        st.plotly_chart(fire_projection_chart(fire["projection"],fire.get("target_corpus",0),fire.get("fire_age")), use_container_width=True)
    with st.expander(" Assumptions"):
        corpus=fire.get("corpus",{})
        st.markdown(f"""
<div style="padding:4px 0;">
<div style="display:flex;gap:10px;align-items:center;padding:6px 0;border-bottom:1px solid #1e2535;">
    <span style="color:#64748b;font-size:0.78rem;min-width:160px;">Inflation rate</span>
    <span style="color:#f59e0b;font-weight:600;">{fire.get('inflation_rate',6)}%</span>
</div>
<div style="display:flex;gap:10px;align-items:center;padding:6px 0;border-bottom:1px solid #1e2535;">
    <span style="color:#64748b;font-size:0.78rem;min-width:160px;">Expected return</span>
    <span style="color:#22c55e;font-weight:600;">{fire.get('assumed_return_pct',12)}%</span>
</div>
<div style="display:flex;gap:10px;align-items:center;padding:6px 0;border-bottom:1px solid #1e2535;">
    <span style="color:#64748b;font-size:0.78rem;min-width:160px;">Safe withdrawal rate</span>
    <span style="color:#00b4d8;font-weight:600;">4%</span>
</div>
<div style="display:flex;gap:10px;align-items:center;padding:6px 0;border-bottom:1px solid #1e2535;">
    <span style="color:#64748b;font-size:0.78rem;min-width:160px;">Future monthly expense</span>
    <span style="color:#e2e8f0;font-weight:600;">₹{corpus.get('future_monthly_expense',0):,.0f}</span>
</div>
<div style="padding:8px 0;font-size:0.75rem;color:#475569;">
    Formula: Target Corpus = (Annual Expense inflated to retirement) ÷ 4% SWR
</div>
</div>""", unsafe_allow_html=True)


def _tab_impact(report):
    impact = report.get("financial_impact",{})
    if not impact or "error" in impact: st.info("Impact analysis not available."); return
    st.markdown(section_title("","Financial Impact"), unsafe_allow_html=True)
    total=impact.get("total_annual_impact_inr",0); cfp=impact.get("cfp_comparison",{}); comps=impact.get("components",[])
    st.markdown(impact_hero_card(total,cfp.get("roi_multiple",0)), unsafe_allow_html=True)
    if comps:
        st.plotly_chart(financial_impact_waterfall(comps,total), use_container_width=True)
    c1,c2 = st.columns(2)
    for i,comp in enumerate(comps):
        val=comp.get("annual_value_inr",0); conf=comp.get("confidence","medium")
        cc={"high":"#22c55e","medium":"#f59e0b","low":"#64748b"}.get(conf,"#64748b")
        html=f"""<div style="background:#161b27;border:1px solid #1e2535;border-radius:14px;padding:16px;margin:6px 0;">
            <div style="display:flex;justify-content:space-between;align-items:center;">
                <span style="font-weight:600;color:#e2e8f0;">{comp.get('icon','')} {comp.get('category','')}</span>
                <span style="font-size:1.2rem;font-weight:700;color:#00b4d8;">₹{val:,.0f}/yr</span>
            </div>
            <div style="font-size:0.72rem;color:{cc};margin:4px 0;">Confidence: {conf}</div>
            {"".join(f'<div style="font-size:0.78rem;color:#94a3b8;margin-top:2px;">• {l}</div>' for l in comp.get('detail_lines',[])[:3])}
        </div>"""
        with (c1 if i%2==0 else c2): st.markdown(html, unsafe_allow_html=True)
    inaction = impact.get("cost_of_inaction",{})
    if inaction.get("annual_loss_inr",0)>0:
        st.markdown(status_banner(f" **Cost of Inaction:** {inaction.get('message','')}","warning"), unsafe_allow_html=True)
    stmt=impact.get("impact_statement","")
    if stmt:
        with st.expander(" Full Impact Statement"): st.code(stmt, language=None)


def _tab_life_event(report):
    le = report.get("life_event_advice")
    st.markdown(section_title("","Life Event Advisory"), unsafe_allow_html=True)
    if not le:
        st.markdown("""<div style="background:linear-gradient(135deg,#0f1e35,#0d1525);border:1px solid #1e3a5f;border-radius:16px;padding:32px 28px;margin-top:8px;">
            <div style="display:flex;align-items:center;gap:14px;margin-bottom:20px;">
                <div style="width:48px;height:48px;background:linear-gradient(135deg,#00b4d8,#0077b6);border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:1.4rem;">🎯</div>
                <div><div style="font-size:1.1rem;font-weight:700;color:#e2e8f0;">Life Event Financial Advisor</div>
                <div style="font-size:0.78rem;color:#64748b;margin-top:2px;">AI-powered · SEBI-compliant · Personalised to your profile</div></div>
            </div>
            <div style="font-size:0.88rem;color:#94a3b8;line-height:1.75;margin-bottom:20px;">Major life events — a bonus, marriage, new child, inheritance, or home purchase — require a coordinated financial response across tax planning, investment allocation, insurance coverage, and liquidity management. This module analyses your complete financial profile and generates a structured, step-by-step action plan specific to your event.</div>
            <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;margin-bottom:20px;">
                <div style="background:#0d1117;border:1px solid #1e2535;border-radius:10px;padding:12px;">
                    <div style="font-size:1.2rem;margin-bottom:4px;"></div>
                    <div style="font-size:0.78rem;font-weight:600;color:#00b4d8;">Bonus / Windfall</div>
                    <div style="font-size:0.72rem;color:#64748b;margin-top:2px;">Tax-optimal deployment strategy</div>
                </div>
                <div style="background:#0d1117;border:1px solid #1e2535;border-radius:10px;padding:12px;">
                    <div style="font-size:1.2rem;margin-bottom:4px;"></div>
                    <div style="font-size:0.78rem;font-weight:600;color:#a78bfa;">Marriage</div>
                    <div style="font-size:0.72rem;color:#64748b;margin-top:2px;">Joint planning, HRA &amp; insurance review</div>
                </div>
                <div style="background:#0d1117;border:1px solid #1e2535;border-radius:10px;padding:12px;">
                    <div style="font-size:1.2rem;margin-bottom:4px;"></div>
                    <div style="font-size:0.78rem;font-weight:600;color:#22c55e;">Home Purchase</div>
                    <div style="font-size:0.72rem;color:#64748b;margin-top:2px;">EMI vs rent, tax deductions</div>
                </div>
            </div>
            <div style="background:#0a1628;border:1px solid #00b4d833;border-radius:10px;padding:12px 16px;display:flex;align-items:center;gap:10px;">
                <span style="font-size:1rem;">←</span>
                <span style="font-size:0.82rem;color:#7dd3fc;">Select a life event from the <strong style="color:#00b4d8;">sidebar → Life Event</strong> section, then re-run the analysis to receive your personalised action plan.</span>
            </div>
        </div>""", unsafe_allow_html=True)
        return
    advice=le.get("advice",{})
    st.markdown(f"**Event:** {le.get('event_description','')} · *Source: {le.get('source','')}*")
    if isinstance(advice,dict) and "error" not in advice:
        if "immediate_actions" in advice:
            st.markdown("**⚡ Immediate Actions:**")
            for a in advice.get("immediate_actions",[]): st.markdown(f"- {a}")
        c1,c2=st.columns(2)
        with c1:
            if "short_term_plan" in advice: st.markdown(f"** Short-term:**\n\n{advice['short_term_plan']}")
        with c2:
            if "long_term_plan" in advice: st.markdown(f"** Long-term:**\n\n{advice['long_term_plan']}")
        for r in advice.get("risks",[]): st.markdown(status_banner(r,"warning"), unsafe_allow_html=True)
        if advice.get("disclaimer"):
            st.markdown(f'<div class="sebi-bar"> {advice["disclaimer"]}</div>', unsafe_allow_html=True)
    else: st.json(advice)


def _tab_audit(report):
    audit=report.get("audit_trail",[])
    st.markdown(section_title("","Audit Trail — How the AI Made Each Decision"), unsafe_allow_html=True)
    if not audit: st.info("No audit entries yet."); return
    agents=sorted(set(e.get("agent","") for e in audit))
    sel=st.selectbox("Filter by agent",["All"]+agents,key="af")
    filtered=audit if sel=="All" else [e for e in audit if e.get("agent")==sel]
    st.markdown(f"""<div style="font-size:0.8rem;color:#64748b;margin-bottom:10px;font-style:italic;">
        {len(filtered)} of {len(audit)} decision entries · Full transparency on every AI calculation
    </div>""", unsafe_allow_html=True)
    agent_colors={"TaxWizardAgent":"#f59e0b","MFPortfolioXRayAgent":"#22c55e",
                  "FIREPlannerAgent":"#f97316","HealthScoringAgent":"#a78bfa",
                  "OpportunityRadarAgent":"#00b4d8","PortfolioOptimizerAgent":"#06b6d4",
                  "MarketIntelligenceAgent":"#3b82f6","FinancialImpactAgent":"#ec4899",
                  "Orchestrator":"#64748b"}
    for entry in filtered:
        agent=entry.get("agent","")
        ac=agent_colors.get(agent,"#64748b")
        label=f"[{agent}]  →  {entry.get('action','')}  ·  {entry.get('timestamp','')[:19]}"
        with st.expander(label, expanded=False):
            st.markdown(f"""<div style="display:flex;gap:8px;align-items:center;margin-bottom:12px;">
                <span style="background:{ac}22;color:{ac};font-size:0.72rem;font-weight:700;
                    padding:3px 10px;border-radius:20px;border:1px solid {ac}44;">{agent}</span>
                <span style="color:#64748b;font-size:0.75rem;">{entry.get('timestamp','')[:19]}</span>
            </div>""", unsafe_allow_html=True)
            c1,c2=st.columns(2)
            with c1:
                st.markdown(f"""<div style="background:#0d1117;border:1px solid #1e2535;border-radius:8px;padding:12px;margin-bottom:8px;">
                    <div style="font-size:0.7rem;color:#64748b;margin-bottom:4px;text-transform:uppercase;letter-spacing:.06em;">Formula</div>
                    <code style="color:#7dd3fc;font-size:0.78rem;">{entry.get('formula','N/A')}</code>
                </div>
                <div style="background:#0d1117;border:1px solid #1e2535;border-radius:8px;padding:12px;">
                    <div style="font-size:0.7rem;color:#64748b;margin-bottom:4px;text-transform:uppercase;letter-spacing:.06em;">Data Source</div>
                    <span style="color:#cbd5e1;font-size:0.78rem;">{entry.get('data_source','N/A')}</span>
                </div>""", unsafe_allow_html=True)
            with c2:
                if entry.get("input"): st.json(entry["input"])
            if entry.get("output"):
                st.markdown("""<div style="font-size:0.7rem;color:#64748b;margin-top:8px;margin-bottom:4px;
                    text-transform:uppercase;letter-spacing:.06em;">Output</div>""", unsafe_allow_html=True)
                st.json(entry["output"])


def main():
    _inject_global_css()
    inputs = _render_sidebar()
    if "report" not in st.session_state:
        st.session_state.report = None
    _render_navbar("9 Agents Ready" if st.session_state.report is None else "Analysis Complete ✓")
    run_col = st.columns([1,2,1])[1]
    with run_col:
        run_clicked = st.button(" Run AI Financial Analysis", type="primary",
                                use_container_width=True, key="run_main")
    if run_clicked:
        if inputs.get("use_demo_data",False):
            pkey = inputs.get("demo_profile_key","mid_career")
            prog = st.progress(0,"Initialising 9-agent pipeline...")
            steps=[" Parsing documents..."," Tax Wizard..."," MF X-Ray..."," FIRE Planner...",
                   " Health Score..."," Opportunity Radar..."," Portfolio Optimiser...",
                   " Market Intelligence..."," Impact Analyzer..."]
            for i,s in enumerate(steps):
                prog.progress((i+1)/len(steps),s); time.sleep(0.28)
            prog.empty()
            st.session_state.report = generate_full_demo_report(pkey)
        else:
            with st.spinner(" Running 9-agent analysis..."):
                orc = MasterOrchestratorAgent(anthropic_api_key=inputs.get("api_key",""))
                result = orc.run(_build_state(inputs))
                st.session_state.report = result.get("report",{})
        for e in st.session_state.report.get("errors",[]): st.warning(f"⚠️ {e}")
        st.rerun()
    if st.session_state.report:
        _render_dashboard(st.session_state.report, inputs)
    else:
        _render_welcome()


if __name__ == "__main__":
    main()

# JS fallback: force dropdown option text colors via MutationObserver
st.markdown("""
<script>
(function(){
    function fixDropdowns(){
        document.querySelectorAll('[role="option"],[role="listbox"] li').forEach(function(el){
            el.style.setProperty('background','#161b27','important');
            el.style.setProperty('color','#e2e8f0','important');
            el.querySelectorAll('span,div,p').forEach(function(c){
                c.style.setProperty('color','#e2e8f0','important');
            });
        });
    }
    var obs=new MutationObserver(fixDropdowns);
    obs.observe(document.body,{childList:true,subtree:true});
    fixDropdowns();
})();
</script>
""", unsafe_allow_html=True)
