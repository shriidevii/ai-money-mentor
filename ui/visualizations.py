"""
visualizations.py — Professional hackathon UI
Bright, high-contrast charts on deep navy background.
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

# ── Colour palette ─────────────────────────────────────────────────────────────
BG      = "#0a0e1a"   # deep navy
CARD    = "#111827"   # card surface
BORDER  = "#1f2d45"   # subtle border
TEXT    = "#f1f5f9"   # near-white — bright & readable
SUB     = "#94a3b8"   # secondary labels
MUTED   = "#475569"   # very muted

CYAN    = "#38bdf8"   # sky blue accent
GREEN   = "#4ade80"   # bright green
AMBER   = "#fbbf24"   # warm gold
RED     = "#f87171"   # soft red
PURPLE  = "#c084fc"   # lavender
PINK    = "#f472b6"   # hot pink
ORANGE  = "#fb923c"   # orange
TEAL    = "#2dd4bf"   # teal

PALETTE = [CYAN, GREEN, AMBER, PURPLE, TEAL, ORANGE, PINK, "#818cf8"]

BASE = dict(
    paper_bgcolor=BG,
    plot_bgcolor=CARD,
    font=dict(family="Inter, system-ui, sans-serif", color=TEXT, size=12),
    legend=dict(bgcolor=CARD, bordercolor=BORDER, borderwidth=1,
                font=dict(size=11, color=TEXT)),
)


# ── helpers ────────────────────────────────────────────────────────────────────
def _title(text): return dict(text=text, font=dict(size=15, color=TEXT, family="Inter"))
def _xax(**kw):   return dict(gridcolor=BORDER, linecolor=BORDER, tickfont=dict(color=SUB, size=10), **kw)
def _yax(**kw):   return dict(gridcolor=BORDER, linecolor=BORDER, tickfont=dict(color=SUB, size=10), **kw)


# ── Portfolio Allocation Donut ─────────────────────────────────────────────────
def portfolio_allocation_pie(allocation: list, title="Portfolio Allocation") -> go.Figure:
    df = pd.DataFrame(allocation)
    total = df["current_value"].sum()
    fig = go.Figure(go.Pie(
        labels=df["fund_name"], values=df["current_value"],
        hole=0.58,
        marker=dict(colors=PALETTE[:len(df)], line=dict(color=BG, width=3)),
        textinfo="label+percent",
        textfont=dict(size=10, color=TEXT),
        hovertemplate="<b>%{label}</b><br>₹%{value:,.0f}<br>%{percent}<extra></extra>",
        pull=[0.04] + [0]*(len(df)-1),
    ))
    fig.add_annotation(
        text=f"<b>₹{total/1e5:.1f}L</b><br><span style='font-size:10px;'>Total</span>",
        x=0.5, y=0.5, showarrow=False,
        font=dict(size=16, color=TEXT), xanchor="center", yanchor="middle",
    )
    fig.update_layout(**BASE, title=_title(title), height=360,
                      margin=dict(l=10, r=10, t=50, b=10))
    return fig


# ── Allocation Comparison Bar ──────────────────────────────────────────────────
def allocation_comparison_bar(current: dict, target: dict) -> go.Figure:
    classes   = sorted(set(list(current.keys()) + list(target.keys())))
    curr_vals = [current.get(c, {}).get("weight", 0) for c in classes]
    tgt_vals  = [target.get(c, 0) for c in classes]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="Current", x=classes, y=curr_vals,
        marker_color=AMBER, marker_line=dict(color=BG, width=1),
        text=[f"{v:.0f}%" for v in curr_vals], textposition="outside",
        textfont=dict(size=11, color=AMBER),
        hovertemplate="<b>%{x}</b><br>Current: %{y:.1f}%<extra></extra>"))
    fig.add_trace(go.Bar(name="Target", x=classes, y=tgt_vals,
        marker_color=CYAN, marker_line=dict(color=BG, width=1),
        text=[f"{v:.0f}%" for v in tgt_vals], textposition="outside",
        textfont=dict(size=11, color=CYAN),
        hovertemplate="<b>%{x}</b><br>Target: %{y:.1f}%<extra></extra>"))
    fig.update_layout(**BASE, title=_title("Current vs Target Allocation"),
        barmode="group", height=340, margin=dict(l=10, r=10, t=50, b=10),
        xaxis=_xax(), yaxis=_yax(title="Allocation %"))
    return fig


# ── FIRE Projection ────────────────────────────────────────────────────────────
def fire_projection_chart(projection: list, target_corpus: float,
                           fire_age=None) -> go.Figure:
    df  = pd.DataFrame(projection)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["age"], y=df["total_invested"], name="Total Invested",
        mode="lines", line=dict(color=AMBER, width=2, dash="dot"),
        fill="tozeroy", fillcolor="rgba(251,191,36,0.08)",
        hovertemplate="Age %{x}<br>Invested: ₹%{y:,.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(
        x=df["age"], y=df["corpus"], name="Projected Corpus",
        mode="lines", line=dict(color=CYAN, width=3),
        fill="tonexty", fillcolor="rgba(56,189,248,0.12)",
        hovertemplate="Age %{x}<br>Corpus: ₹%{y:,.0f}<extra></extra>"))
    fig.add_hline(y=target_corpus, line_dash="dash", line_color=GREEN, line_width=2,
        annotation_text=f" Target ₹{target_corpus/1e7:.1f}Cr",
        annotation_font=dict(color=GREEN, size=12))
    if fire_age:
        row = next((r for r in projection if r["age"]==fire_age), None)
        if row:
            fig.add_trace(go.Scatter(x=[fire_age], y=[row["corpus"]],
                mode="markers+text", marker=dict(color=GREEN, size=16, symbol="star"),
                text=[f" FIRE {fire_age}"], textposition="top right",
                textfont=dict(color=GREEN, size=12, family="Inter"),
                showlegend=False,
                hovertemplate=f"FIRE at {fire_age}<br>₹{row['corpus']:,.0f}<extra></extra>"))
    fig.update_layout(**BASE, title=_title("Retirement Corpus Projection"),
        height=400, margin=dict(l=10, r=10, t=50, b=10),
        xaxis=_xax(title="Age"), yaxis=_yax(title="Corpus (₹)"))
    return fig


# ── Sector Performance ─────────────────────────────────────────────────────────
def sector_performance_bar(sector_perf: dict) -> go.Figure:
    items  = sorted(sector_perf.items(), key=lambda x: x[1]["change_pct"])
    names  = [k for k,_ in items]
    values = [v["change_pct"] for _,v in items]
    colors = [GREEN if v >= 0 else RED for v in values]

    fig = go.Figure(go.Bar(
        y=names, x=values, orientation="h",
        marker_color=colors, marker_line=dict(color=BG, width=1),
        text=[f"{v:+.2f}%" for v in values], textposition="outside",
        textfont=dict(size=11, color=TEXT),
        hovertemplate="<b>%{y}</b>: %{x:+.2f}%<extra></extra>"))
    fig.add_vline(x=0, line_color=BORDER, line_width=1)
    fig.update_layout(**BASE, title=_title("Sector Performance Today"),
        height=340, margin=dict(l=10, r=10, t=50, b=10), showlegend=False,
        xaxis=_xax(title="Change %", zeroline=False), yaxis=_yax())
    return fig


# ── Financial Impact Waterfall ─────────────────────────────────────────────────
def financial_impact_waterfall(components: list, total: float) -> go.Figure:
    labels = [c["category"] for c in components] + ["💎 Total"]
    values = [c["annual_value_inr"] for c in components] + [total]
    colors = PALETTE[:len(components)] + ["#f8fafc"]

    fig = go.Figure(go.Bar(
        x=labels, y=values, marker_color=colors,
        marker_line=dict(color=BG, width=2),
        text=[f"₹{v:,.0f}" for v in values], textposition="outside",
        textfont=dict(size=12, color=TEXT, family="Inter"),
        hovertemplate="<b>%{x}</b><br>₹%{y:,.0f}/yr<extra></extra>"))
    fig.update_layout(**BASE, title=_title("Annual Value by Category"),
        height=360, margin=dict(l=10, r=10, t=50, b=10), showlegend=False,
        xaxis=_xax(), yaxis=_yax(title="Annual Value (₹)"))
    return fig


# ── Tax Regime Comparison ──────────────────────────────────────────────────────
def tax_regime_comparison(old_tax, new_tax, old_ded, salary) -> go.Figure:
    fig = go.Figure()
    cats = ["Gross Salary", "Deductions", "Tax Payable"]
    fig.add_trace(go.Bar(name="Old Regime", x=cats,
        y=[salary, old_ded, old_tax], marker_color=AMBER,
        marker_line=dict(color=BG, width=1),
        text=[f"₹{v/1e5:.1f}L" for v in [salary,old_ded,old_tax]],
        textposition="outside", textfont=dict(size=11, color=AMBER),
        hovertemplate="<b>%{x}</b><br>₹%{y:,.0f}<extra></extra>"))
    fig.add_trace(go.Bar(name="New Regime", x=cats,
        y=[salary, 75_000, new_tax], marker_color=CYAN,
        marker_line=dict(color=BG, width=1),
        text=[f"₹{v/1e5:.1f}L" for v in [salary,75_000,new_tax]],
        textposition="outside", textfont=dict(size=11, color=CYAN),
        hovertemplate="<b>%{x}</b><br>₹%{y:,.0f}<extra></extra>"))
    fig.update_layout(**BASE, title=_title("Old vs New Tax Regime"),
        barmode="group", height=340, margin=dict(l=10, r=10, t=50, b=10),
        xaxis=_xax(), yaxis=_yax(title="Amount (₹)"))
    return fig


# ── Opportunity Confidence Chart ───────────────────────────────────────────────
def opportunity_confidence_chart(opportunities: list) -> go.Figure:
    if not opportunities:
        fig = go.Figure()
        fig.update_layout(**BASE, height=200, margin=dict(l=10,r=10,t=50,b=10))
        return fig
    names  = [o["stock"] for o in opportunities]
    confs  = [o["confidence"]*100 for o in opportunities]
    hist   = [o.get("historical_success_rate",0.55)*100 for o in opportunities]
    colors = [GREEN if o["overall_signal"] in ("STRONG_BUY","BUY") else AMBER for o in opportunities]

    fig = go.Figure()
    fig.add_trace(go.Bar(y=names, x=confs, orientation="h", name="Confidence",
        marker_color=colors, marker_line=dict(color=BG, width=1),
        text=[f"{c:.0f}%" for c in confs], textposition="outside",
        textfont=dict(size=12, color=TEXT),
        hovertemplate="<b>%{y}</b><br>Confidence: %{x:.0f}%<extra></extra>"))
    fig.add_trace(go.Scatter(y=names, x=hist, mode="markers", name="Hist. Success",
        marker=dict(color=AMBER, size=10, symbol="diamond"),
        hovertemplate="<b>%{y}</b><br>Hist Rate: %{x:.0f}%<extra></extra>"))
    fig.update_layout(**BASE, title=_title("Signal Confidence Score"),
        height=320, margin=dict(l=10, r=10, t=50, b=10),
        xaxis=_xax(range=[0,115], title="Score %"), yaxis=_yax())
    return fig


# ── Health Radar ───────────────────────────────────────────────────────────────
def health_radar_chart(dimensions: dict) -> go.Figure:
    labels = [k.replace("_"," ").title() for k in dimensions]
    scores = [v["score"] for v in dimensions.values()]
    labels += [labels[0]]; scores += [scores[0]]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(r=[70]*len(labels), theta=labels, mode="lines",
        line=dict(color=BORDER, width=1, dash="dot"), name="Good (70)", hoverinfo="skip"))
    fig.add_trace(go.Scatterpolar(r=scores, theta=labels, fill="toself",
        fillcolor="rgba(56,189,248,0.18)", line=dict(color=CYAN, width=2.5),
        marker=dict(color=CYAN, size=7),
        hovertemplate="<b>%{theta}</b><br>Score: %{r:.0f}/100<extra></extra>",
        name="Your Score"))
    fig.update_layout(**BASE,
        polar=dict(bgcolor=CARD,
            radialaxis=dict(visible=True, range=[0,100], gridcolor=BORDER,
                tickfont=dict(size=9, color=MUTED), tickcolor=BORDER),
            angularaxis=dict(gridcolor=BORDER, tickfont=dict(size=11, color=TEXT))),
        title=_title("Financial Health Radar"),
        showlegend=True, height=380, margin=dict(l=20, r=20, t=50, b=20))
    return fig


# ── Health Score Gauge ─────────────────────────────────────────────────────────
def health_score_gauge(score: float, grade: str) -> go.Figure:
    color = GREEN if score >= 70 else AMBER if score >= 50 else RED
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=score,
        domain={"x":[0,1],"y":[0,1]},
        title={"text": f"<b>{grade}</b>", "font":{"size":16,"color":TEXT,"family":"Inter"}},
        number={"suffix":"/100","font":{"size":48,"color":color,"family":"Inter"}},
        delta={"reference":70,"valueformat":".1f","font":{"size":13},
               "increasing":{"color":GREEN},"decreasing":{"color":RED}},
        gauge={
            "axis":{"range":[0,100],"tickcolor":MUTED,"tickfont":{"size":9,"color":SUB},"tickwidth":1},
            "bar":{"color":color,"thickness":0.3},
            "bgcolor":CARD,"borderwidth":2,"bordercolor":BORDER,
            "steps":[
                {"range":[0,50],"color":"#1a0f0f"},
                {"range":[50,70],"color":"#1a1a0a"},
                {"range":[70,85],"color":"#0a1a0f"},
                {"range":[85,100],"color":"#071510"},
            ],
            "threshold":{"line":{"color":GREEN,"width":3},"thickness":0.8,"value":85},
        }))
    fig.update_layout(**BASE, height=300, margin=dict(l=20, r=20, t=40, b=10))
    return fig


# ── XIRR vs Benchmark ─────────────────────────────────────────────────────────
def xirr_benchmark_bar(fund_xirrs: list, benchmark=14.0) -> go.Figure:
    items  = [(f["fund_name"][:28], f["xirr"]*100) for f in fund_xirrs if f.get("xirr",0)!=0]
    if not items: return go.Figure()
    names, values = zip(*items)
    colors = [GREEN if v >= benchmark else RED for v in values]

    fig = go.Figure(go.Bar(y=list(names), x=list(values), orientation="h",
        marker_color=colors, marker_line=dict(color=BG, width=1),
        text=[f"{v:.1f}%" for v in values], textposition="outside",
        textfont=dict(size=11, color=TEXT),
        hovertemplate="<b>%{y}</b><br>XIRR: %{x:.2f}%<extra></extra>"))
    fig.add_vline(x=benchmark, line_dash="dash", line_color=AMBER, line_width=2,
        annotation_text=f"Nifty 50: {benchmark}%",
        annotation_font=dict(color=AMBER, size=11))
    fig.update_layout(**BASE, title=_title("Fund XIRR vs Nifty 50"),
        height=max(250, len(names)*55), showlegend=False,
        margin=dict(l=10, r=10, t=50, b=10),
        xaxis=_xax(title="XIRR %"), yaxis=_yax())
    return fig


# ── Missed Deductions Bar ──────────────────────────────────────────────────────
def missed_deductions_bar(missed: list) -> go.Figure:
    if not missed: return go.Figure()
    sections = [m["section"] for m in missed]
    savings  = [m["potential_savings"] for m in missed]
    maxallow = [m["max_allowed"] for m in missed]

    fig = go.Figure()
    fig.add_trace(go.Bar(y=sections, x=maxallow, orientation="h",
        name="Max Allowed", marker_color="rgba(56,189,248,0.2)",
        marker_line=dict(color=CYAN, width=1),
        hovertemplate="Max: ₹%{x:,.0f}<extra></extra>"))
    fig.add_trace(go.Bar(y=sections, x=savings, orientation="h",
        name="Your Saving", marker_color=GREEN,
        marker_line=dict(color=BG, width=1),
        text=[f"₹{v:,.0f}/yr" for v in savings], textposition="outside",
        textfont=dict(size=11, color=GREEN),
        hovertemplate="Save: ₹%{x:,.0f}/yr<extra></extra>"))
    fig.update_layout(**BASE, title=_title("Tax Savings Potential"),
        barmode="overlay", height=max(240, len(missed)*72),
        margin=dict(l=10, r=10, t=50, b=10),
        xaxis=_xax(title="Amount (₹)"), yaxis=_yax())
    return fig


# ── Portfolio Impact Gauge ─────────────────────────────────────────────────────
def portfolio_impact_gauge(impact_inr: float, portfolio_value: float) -> go.Figure:
    pct   = round(impact_inr / max(portfolio_value, 1) * 100, 2)
    color = GREEN if impact_inr >= 0 else RED
    prefix = "+" if impact_inr >= 0 else ""
    fig = go.Figure(go.Indicator(
        mode="number+delta",
        value=abs(impact_inr),
        number={"prefix":f"{prefix}₹","valueformat":",.0f",
                "font":{"size":36,"color":color,"family":"Inter"}},
        delta={"reference":0,"valueformat":".2f","suffix":"%","relative":False,
               "font":{"size":13},"increasing":{"color":GREEN},"decreasing":{"color":RED}},
        title={"text":"Portfolio Impact Today","font":{"size":13,"color":SUB}}))
    fig.update_layout(**BASE, height=160, margin=dict(l=10,r=10,t=40,b=10))
    return fig
