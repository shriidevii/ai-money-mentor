"""
demo_data_generator.py
Generates richly realistic synthetic financial data for hackathon demos.
Produces Form-16 data, CAMS portfolio, market signals, and agent outputs
so judges see real numbers instantly without any uploads.
"""

from datetime import date, timedelta
import random
import math


def generate_demo_form16(profile: str = "mid_career") -> dict:
    """Generate realistic Form-16 data for different investor profiles."""

    profiles = {
        "fresher": {
            "salary": 600_000,
            "deductions": {"standard_deduction": 50_000, "80C": 25_000, "80D": 0, "80CCD2": 0, "HRA": 0},
            "tax_paid": 15_000,
        },
        "mid_career": {
            "salary": 1_800_000,
            "deductions": {"standard_deduction": 50_000, "80C": 120_000, "80D": 0, "80CCD2": 0, "HRA": 0},
            "tax_paid": 95_000,
        },
        "senior": {
            "salary": 3_000_000,
            "deductions": {"standard_deduction": 50_000, "80C": 150_000, "80D": 25_000, "80CCD2": 180_000, "HRA": 240_000},
            "tax_paid": 380_000,
        },
        "home_loan": {
            "salary": 1_200_000,
            "deductions": {"standard_deduction": 50_000, "80C": 150_000, "80D": 0, "80CCD2": 0, "HRA": 0},
            "tax_paid": 42_000,
        },
    }

    data = profiles.get(profile, profiles["mid_career"])
    return {**data, "parsing_method": "demo", "confidence": "demo",
            "note": f"Demo Form-16 data ({profile} profile)"}


def generate_demo_cams(profile: str = "mid_career") -> dict:
    """Generate realistic CAMS portfolio for different profiles."""

    today = date.today()

    base_portfolios = {
        "fresher": [
            {"fund_name": "SBI Nifty 50 Index Fund - Direct Growth", "units": 250.0, "nav": 195.30,
             "current_value": 48_825, "purchase_value": 36_000, "purchase_date": str(today - timedelta(days=540))},
            {"fund_name": "Axis ELSS Tax Saver Fund - Direct Growth", "units": 180.5, "nav": 78.20,
             "current_value": 14_115, "purchase_value": 10_000, "purchase_date": str(today - timedelta(days=365))},
        ],
        "mid_career": [
            {"fund_name": "Mirae Asset Large Cap Fund - Direct Growth", "units": 850.234, "nav": 105.42,
             "current_value": 89_612, "purchase_value": 70_000, "purchase_date": str(today - timedelta(days=1200))},
            {"fund_name": "SBI Nifty 50 Index Fund - Direct Growth", "units": 2100.56, "nav": 195.30,
             "current_value": 410_122, "purchase_value": 320_000, "purchase_date": str(today - timedelta(days=1800))},
            {"fund_name": "Parag Parikh Flexi Cap Fund - Direct Growth", "units": 410.10, "nav": 78.90,
             "current_value": 32_356, "purchase_value": 25_000, "purchase_date": str(today - timedelta(days=730))},
            {"fund_name": "Axis Mid Cap Fund - Direct Growth", "units": 623.44, "nav": 112.50,
             "current_value": 70_137, "purchase_value": 55_000, "purchase_date": str(today - timedelta(days=900))},
            {"fund_name": "Nippon India Small Cap Fund - Direct Growth", "units": 320.78, "nav": 180.20,
             "current_value": 57_804, "purchase_value": 40_000, "purchase_date": str(today - timedelta(days=600))},
        ],
        "senior": [
            {"fund_name": "HDFC Balanced Advantage Fund - Direct Growth", "units": 3200.0, "nav": 320.50,
             "current_value": 1_025_600, "purchase_value": 800_000, "purchase_date": str(today - timedelta(days=2500))},
            {"fund_name": "ICICI Prudential Equity & Debt Fund - Direct Growth", "units": 2800.0, "nav": 275.80,
             "current_value": 772_240, "purchase_value": 600_000, "purchase_date": str(today - timedelta(days=2200))},
            {"fund_name": "SBI Nifty 50 Index Fund - Direct Growth", "units": 5000.0, "nav": 195.30,
             "current_value": 976_500, "purchase_value": 750_000, "purchase_date": str(today - timedelta(days=3000))},
            {"fund_name": "HDFC Short Term Debt Fund - Direct Growth", "units": 8000.0, "nav": 52.40,
             "current_value": 419_200, "purchase_value": 380_000, "purchase_date": str(today - timedelta(days=1000))},
        ],
        "home_loan": [
            {"fund_name": "SBI Nifty 50 Index Fund - Direct Growth", "units": 1050.0, "nav": 195.30,
             "current_value": 205_065, "purchase_value": 160_000, "purchase_date": str(today - timedelta(days=1460))},
            {"fund_name": "Axis ELSS Tax Saver Fund - Direct Growth", "units": 950.0, "nav": 78.20,
             "current_value": 74_290, "purchase_value": 60_000, "purchase_date": str(today - timedelta(days=1095))},
            {"fund_name": "Parag Parikh Flexi Cap Fund - Direct Growth", "units": 480.0, "nav": 78.90,
             "current_value": 37_872, "purchase_value": 30_000, "purchase_date": str(today - timedelta(days=730))},
        ],
    }

    holdings = base_portfolios.get(profile, base_portfolios["mid_career"])
    total = sum(h["current_value"] for h in holdings)

    return {
        "holdings": holdings,
        "total_value": round(total, 2),
        "fund_count": len(holdings),
        "parsing_method": "demo",
        "note": f"Demo CAMS portfolio ({profile} profile)",
    }


def generate_demo_market_signals() -> list:
    """Generate realistic technical signal data for demo stocks."""
    signals = [
        {
            "stock": "HDFC Bank",
            "symbol": "HDFCBANK.NS",
            "sector": "Banking",
            "current_price": 1_652.40,
            "change_pct_today": 1.24,
            "overall_signal": "BUY",
            "confidence": 0.74,
            "historical_success_rate": 0.68,
            "suggested_allocation_pct": 5,
            "suggested_allocation_inr": 33_000,
            "rsi": 48.2,
            "top_signals": [
                {"type": "GOLDEN_CROSS", "direction": "BULLISH",
                 "description": "SMA20 crossed above SMA50 — classic bullish momentum signal",
                 "strength": "strong", "confidence": 0.72},
                {"type": "RSI_OVERSOLD", "direction": "BULLISH",
                 "description": "RSI at 48 — room to run before overbought territory",
                 "strength": "moderate", "confidence": 0.62},
            ],
            "rationale": "HDFC Bank shows 2 bullish signals converging. Strong credit growth and RBI rate pause are tailwinds.",
            "indicators": {"sma20": 1620.5, "sma50": 1598.2, "rsi14": 48.2, "macd": 12.4},
        },
        {
            "stock": "ICICI Bank",
            "symbol": "ICICIBANK.NS",
            "sector": "Banking",
            "current_price": 1_089.75,
            "change_pct_today": 0.87,
            "overall_signal": "BUY",
            "confidence": 0.66,
            "historical_success_rate": 0.63,
            "suggested_allocation_pct": 4,
            "suggested_allocation_inr": 26_400,
            "rsi": 52.1,
            "top_signals": [
                {"type": "MACD_BULLISH_CROSS", "direction": "BULLISH",
                 "description": "MACD line crossed above signal line — momentum building",
                 "strength": "moderate", "confidence": 0.65},
                {"type": "VOLUME_SPIKE", "direction": "BULLISH",
                 "description": "Volume 2.1× average — institutional buying detected",
                 "strength": "moderate", "confidence": 0.58},
            ],
            "rationale": "ICICI Bank momentum picking up. Strong retail loan book and improving NIMs.",
            "indicators": {"sma20": 1072.3, "sma50": 1055.8, "rsi14": 52.1, "macd": 8.7},
        },
        {
            "stock": "Infosys",
            "symbol": "INFY.NS",
            "sector": "IT",
            "current_price": 1_524.60,
            "change_pct_today": -0.43,
            "overall_signal": "NEUTRAL",
            "confidence": 0.51,
            "historical_success_rate": 0.55,
            "suggested_allocation_pct": 2,
            "suggested_allocation_inr": 13_200,
            "rsi": 61.3,
            "top_signals": [
                {"type": "BB_SQUEEZE", "direction": "NEUTRAL",
                 "description": "Bollinger Band squeeze — breakout imminent, direction unclear",
                 "strength": "moderate", "confidence": 0.52},
            ],
            "rationale": "Infosys range-bound ahead of quarterly results. Wait for breakout confirmation.",
            "indicators": {"sma20": 1518.4, "sma50": 1490.2, "rsi14": 61.3, "macd": -2.1},
        },
        {
            "stock": "Reliance",
            "symbol": "RELIANCE.NS",
            "sector": "Energy",
            "current_price": 2_821.30,
            "change_pct_today": 1.62,
            "overall_signal": "STRONG_BUY",
            "confidence": 0.79,
            "historical_success_rate": 0.71,
            "suggested_allocation_pct": 5,
            "suggested_allocation_inr": 33_000,
            "rsi": 44.8,
            "top_signals": [
                {"type": "NEAR_52W_HIGH", "direction": "BULLISH",
                 "description": "Trading near 52-week high — breakout potential on volume",
                 "strength": "strong", "confidence": 0.68},
                {"type": "GOLDEN_CROSS", "direction": "BULLISH",
                 "description": "SMA20 above SMA50 — sustained uptrend intact",
                 "strength": "strong", "confidence": 0.74},
                {"type": "VOLUME_SPIKE", "direction": "BULLISH",
                 "description": "3× average volume confirms institutional accumulation",
                 "strength": "strong", "confidence": 0.71},
            ],
            "rationale": "Reliance showing strong accumulation across all signals. Jio and retail segment driving re-rating.",
            "indicators": {"sma20": 2798.5, "sma50": 2745.1, "rsi14": 44.8, "macd": 28.4},
        },
        {
            "stock": "Bajaj Finance",
            "symbol": "BAJFINANCE.NS",
            "sector": "Finance",
            "current_price": 6_845.20,
            "change_pct_today": 2.14,
            "overall_signal": "BUY",
            "confidence": 0.69,
            "historical_success_rate": 0.64,
            "suggested_allocation_pct": 3,
            "suggested_allocation_inr": 19_800,
            "rsi": 38.4,
            "top_signals": [
                {"type": "RSI_OVERSOLD", "direction": "BULLISH",
                 "description": "RSI at 38 — oversold after correction, bounce likely",
                 "strength": "moderate", "confidence": 0.64},
                {"type": "BB_LOWER_BREAKDOWN", "direction": "BULLISH",
                 "description": "Bouncing from lower Bollinger Band — mean reversion trade",
                 "strength": "moderate", "confidence": 0.61},
            ],
            "rationale": "Bajaj Finance corrected 12% from highs. RSI oversold + BB support = high-probability reversal.",
            "indicators": {"sma20": 6920.5, "sma50": 7102.3, "rsi14": 38.4, "macd": -45.2},
        },
    ]
    return signals


def generate_demo_sector_performance() -> dict:
    """Generate realistic sector performance for demo."""
    return {
        "Nifty 50":   {"change_pct": 0.68,  "current": 22_486},
        "Nifty Bank": {"change_pct": 1.24,  "current": 48_312},
        "Nifty IT":   {"change_pct": -0.43, "current": 33_842},
        "Nifty Auto": {"change_pct": 1.87,  "current": 21_654},
        "Nifty FMCG": {"change_pct": 0.32,  "current": 56_789},
        "Nifty Pharma":{"change_pct": -0.21,"current": 18_432},
        "Nifty Metal": {"change_pct": 2.14, "current": 8_956},
        "Nifty Realty":{"change_pct": 1.53, "current": 987},
    }


def generate_demo_projection(age: int, monthly_sip: float, years: int,
                              annual_return: float = 12.0) -> list:
    """Generate year-by-year corpus projection for FIRE chart."""
    rows = []
    r = annual_return / 12 / 100
    for yr in range(1, years + 1):
        n = yr * 12
        corpus = monthly_sip * (((1 + r) ** n - 1) / r) * (1 + r) if r else monthly_sip * n
        invested = monthly_sip * n
        rows.append({
            "year": yr,
            "age": age + yr,
            "corpus": round(corpus, 2),
            "total_invested": round(invested, 2),
            "gains": round(corpus - invested, 2),
        })
    return rows


def generate_full_demo_report(profile_key: str = "mid_career") -> dict:
    """
    Generate a complete pre-built report dict for instant demo display.
    Returns the same structure as orchestrator.run()['report'].
    """
    profile_map = {
        "fresher":    {"age": 24, "salary": 600_000,   "monthly_expenses": 25_000, "retirement_age": 55, "risk": "aggressive"},
        "mid_career": {"age": 35, "salary": 1_800_000, "monthly_expenses": 65_000, "retirement_age": 60, "risk": "moderate"},
        "senior":     {"age": 52, "salary": 3_000_000, "monthly_expenses": 120_000,"retirement_age": 60, "risk": "conservative"},
        "home_loan":  {"age": 30, "salary": 1_200_000, "monthly_expenses": 45_000, "retirement_age": 60, "risk": "moderate"},
    }
    p = profile_map.get(profile_key, profile_map["mid_career"])

    cams = generate_demo_cams(profile_key)
    form16 = generate_demo_form16(profile_key)
    signals = generate_demo_market_signals()
    sector_perf = generate_demo_sector_performance()
    portfolio_value = cams["total_value"]
    salary = p["salary"]

    # Build a realistic report matching the orchestrator output schema
    report = {
        "summary": {
            "salary": salary,
            "portfolio_value": portfolio_value,
            "health_score": {"fresher": 49.2, "mid_career": 51.4, "senior": 67.8, "home_loan": 44.6}.get(profile_key, 51),
            "health_grade": {"fresher": "Average 📈", "mid_career": "Average 📈", "senior": "Good 👍", "home_loan": "Needs Work ⚠️"}.get(profile_key, "Average 📈"),
            "total_impact_inr": {"fresher": 75_246, "mid_career": 492_589, "senior": 1_325_793, "home_loan": 319_446}.get(profile_key, 492_589),
        },
        "tax_insights": _build_tax_insights(form16, salary),
        "portfolio_xray": _build_portfolio_xray(cams),
        "fire_plan": _build_fire_plan(p, portfolio_value),
        "money_health": _build_health_score(p, portfolio_value),
        "opportunity_radar": {
            "opportunities": signals,
            "total_scanned": 10,
            "signals_found": len([s for s in signals if s["overall_signal"] in ("BUY","STRONG_BUY")]),
            "market_context": {"sector_performance": sector_perf, "strong_sectors": ["Banking","Metal","Auto"],
                               "weak_sectors": ["IT"], "market_mood": "Mildly Bullish 📈"},
            "headline": "Top signal: Reliance (STRONG_BUY, 79% confidence) — 5% suggested allocation",
        },
        "portfolio_optimizer": _build_optimizer(cams, p["risk"]),
        "market_intelligence": _build_market_intel(cams, portfolio_value, sector_perf),
        "financial_impact": _build_impact(salary, portfolio_value, profile_key),
        "audit_trail": _build_audit_trail(),
        "life_event_advice": None,
        "errors": [],
    }
    return report


# ─── Private builders ──────────────────────────────────────────────────────────

def _build_tax_insights(form16, salary):
    from tools.finance_tools import calculate_tax_old_regime, calculate_tax_new_regime, identify_missed_deductions
    old = calculate_tax_old_regime(salary, form16["deductions"])
    new = calculate_tax_new_regime(salary)
    missed = identify_missed_deductions(form16["deductions"], salary)
    rec = "old" if old["total_tax"] < new["total_tax"] else "new"
    regime_saving = abs(old["total_tax"] - new["total_tax"])
    total_missed = sum(m["potential_savings"] for m in missed)
    # Total savings is always at least the regime difference
    total_savings = max(regime_saving, total_missed + regime_saving)
    overpaid = round(form16["tax_paid"] - min(old["total_tax"], new["total_tax"]), 2)
    headline = (
        f"You could save ₹{total_savings:,.0f} in taxes by choosing the right regime."
        if total_missed == 0 else
        f"You could save ₹{total_savings:,.0f} in taxes by optimising deductions and choosing the right regime."
    )
    return {
        "old_regime": old, "new_regime": new,
        "recommended_regime": rec,
        "regime_saving": round(regime_saving, 2),
        "regime_note": f"{'Old' if rec=='old' else 'New'} regime saves ₹{regime_saving:,.0f} for your income profile.",
        "missed_deductions": missed,
        "total_additional_savings": round(max(total_missed, 0), 2),
        "tax_paid": form16["tax_paid"],
        "optimal_tax": round(min(old["total_tax"], new["total_tax"]), 2),
        "overpaid_amount": overpaid,
        "headline": headline,
        "total_savings": round(total_savings, 2),
    }


def _build_portfolio_xray(cams):
    from tools.finance_tools import calculate_portfolio_value, calculate_diversification_score
    from tools.xirr_calculator import calculate_portfolio_xirr
    from tools.overlap_analysis import analyse_overlap, estimate_expense_ratio_drag
    portfolio = calculate_portfolio_value(cams["holdings"])
    div = calculate_diversification_score(portfolio["allocation"])
    xirr_r = calculate_portfolio_xirr(cams["holdings"])
    overlap = analyse_overlap(cams["holdings"])
    er = estimate_expense_ratio_drag(cams["holdings"])
    alpha = xirr_r["portfolio_xirr"] - 0.14
    return {
        "portfolio_value": portfolio["total_value"],
        "allocation": portfolio["allocation"],
        "diversification": div,
        "xirr": xirr_r,
        "overlap": overlap,
        "expense_ratio_drag": er,
        "benchmark_comparison": {
            "portfolio_xirr_pct": xirr_r["portfolio_xirr_pct"],
            "nifty50_benchmark_pct": "14.0%",
            "alpha_pct": f"{alpha*100:.2f}%",
            "verdict": f"Your portfolio {'beats' if alpha>0 else 'lags'} Nifty 50 by {abs(alpha)*100:.2f}%.",
        },
        "insights": _portfolio_insights(overlap, er, div, xirr_r),
        "headline": f"Portfolio ₹{portfolio['total_value']:,.0f} | XIRR {xirr_r['portfolio_xirr_pct']} | Fee drag ₹{er['total_annual_drag_inr']:,.0f}/yr",
    }


def _portfolio_insights(overlap, er, div, xirr):
    insights = []
    if overlap["high_overlap_pairs"]:
        insights.append({"type":"warning","title":"High Fund Overlap","detail": overlap["recommendation"]})
    if er["weighted_average_er"] > 1.0:
        insights.append({"type":"warning","title":f"High Expense Ratio ({er['weighted_average_er']:.2f}%)","detail": er["note"]})
    if div["diversification_score"] > 65:
        insights.append({"type":"success","title":"Good Diversification","detail": div["interpretation"]})
    if xirr["portfolio_xirr"] > 0.14:
        insights.append({"type":"success","title":"Outperforming Nifty 50","detail": f"XIRR {xirr['portfolio_xirr_pct']} beats benchmark."})
    return insights


def _build_fire_plan(p, portfolio_value):
    from tools.finance_tools import calculate_retirement_corpus, calculate_required_sip
    rate = {"conservative":9,"moderate":12,"aggressive":14}[p["risk"]]
    years = p["retirement_age"] - p["age"]
    corpus_r = calculate_retirement_corpus(p["age"], p["retirement_age"], p["monthly_expenses"])
    target = corpus_r["target_corpus"]
    sip = calculate_required_sip(target, years, rate)
    r = rate/12/100
    rows = []
    for yr in range(1, years+1):
        n = yr*12
        c = sip*(((1+r)**n-1)/r)*(1+r) if r else sip*n
        rows.append({"year":yr,"age":p["age"]+yr,"corpus":round(c,2),"total_invested":round(sip*n,2),"gains":round(c-sip*n,2)})
    fire_age = next((r["age"] for r in rows if r["corpus"] >= target), p["retirement_age"])
    return {
        "current_age": p["age"], "retirement_age": p["retirement_age"],
        "years_to_retirement": years, "risk_profile": p["risk"],
        "assumed_return_pct": rate, "inflation_rate": 6.0,
        "corpus": corpus_r, "target_corpus": target,
        "required_monthly_sip": sip, "projection": rows,
        "fire_age": fire_age, "goal_breakdown": [],
        "headline": f"Start SIP of ₹{sip:,.0f}/month to retire at {p['retirement_age']} with ₹{target/1e7:.2f}Cr.",
    }


def _build_health_score(p, portfolio_value):
    salary = p["salary"]
    monthly = p["monthly_expenses"]
    ef_months = 100_000 / monthly
    ep = min(100, ef_months/6*100)
    ins = 50  # health only
    div_s = 62.0
    debt_r = 0.15
    debt_s = max(0, (1-debt_r/0.4)*100)
    tax_s = 45.0
    ret_s = min(100, portfolio_value / (salary*5) * 100)
    dims = {
        "emergency_preparedness": {"score":round(ep,1),"formula":"score=EF/(6×expenses)×100","status":"⚠️ Build more buffer" if ep<80 else "✅ Adequate"},
        "insurance_coverage":     {"score":ins,"formula":"50 pts health + 50 pts life","status":"⚠️ Get life insurance"},
        "investment_diversification":{"score":div_s,"formula":"HHI diversification score","status":"📈 Moderate diversification"},
        "debt_health":            {"score":round(debt_s,1),"formula":"score=(1-EMI/0.4×income)×100","status":"✅ Healthy debt level"},
        "tax_efficiency":         {"score":tax_s,"formula":"savings utilised/max×100","status":"⚠️ Missing deductions"},
        "retirement_readiness":   {"score":round(ret_s,1),"formula":"score=100-corpus_gap%","status":"⚠️ Increase SIP"},
    }
    weights = {"emergency_preparedness":0.20,"insurance_coverage":0.15,"investment_diversification":0.20,
               "debt_health":0.15,"tax_efficiency":0.15,"retirement_readiness":0.15}
    overall = sum(dims[k]["score"]*weights[k] for k in dims)
    grade = "Excellent 🌟" if overall>=85 else "Good 👍" if overall>=70 else "Average 📈" if overall>=50 else "Needs Work ⚠️"
    recs = sorted(dims.items(), key=lambda x:x[1]["score"])[:3]
    return {
        "overall_score": round(overall,1), "grade": grade, "dimensions": dims,
        "recommendations": [{"dimension":k.replace("_"," ").title(),"score":v["score"],"action":v["status"]} for k,v in recs],
        "headline": f"Financial Health Score: {overall:.0f}/100 — {grade}",
    }


def _build_optimizer(cams, risk):
    from agents.portfolio_optimizer import PortfolioOptimizerAgent
    agent = PortfolioOptimizerAgent()
    return agent.run(cams["holdings"], risk, cams["total_value"])


def _build_market_intel(cams, portfolio_value, sector_perf):
    nifty_chg = sector_perf["Nifty 50"]["change_pct"]
    impact_inr = portfolio_value * nifty_chg / 100
    return {
        "market_summary": {
            "nifty50":    {"current":22_486,"change_pct":0.68,"prev_close":22_334,"high_52w":24_200,"low_52w":19_800},
            "nifty_bank": {"current":48_312,"change_pct":1.24,"prev_close":47_720,"high_52w":52_000,"low_52w":42_000},
            "nifty_it":   {"current":33_842,"change_pct":-0.43,"prev_close":33_988,"high_52w":38_500,"low_52w":29_000},
        },
        "sector_performance": sector_perf,
        "sector_exposure": {"Diversified":{"value":portfolio_value*0.75,"weight_pct":75},"Mid/Small Cap":{"value":portfolio_value*0.25,"weight_pct":25}},
        "portfolio_impact": {"total_impact_inr":round(impact_inr,2),"total_impact_pct":round(nifty_chg,3),"direction":"gain" if impact_inr>=0 else "loss",
                             "breakdown":[{"sector":"Diversified","portfolio_pct":75,"market_change_pct":nifty_chg,"impact_inr":round(portfolio_value*0.75*nifty_chg/100,2)}]},
        "narrative": {"market_mood":"Mildly Bullish 📈","nifty_change":nifty_chg,"top_mover":"Nifty Metal",
                      "top_mover_change":2.14,"sector_explanation":"Metal stocks rallying on strong global commodity demand.",
                      "portfolio_impact":f"Your portfolio gained ≈ ₹{abs(impact_inr):,.0f} today.",
                      "summary":f"Nifty 50 is +{nifty_chg:.2f}% today. Banking sector leads with +1.24%. IT is a laggard at -0.43%. Your portfolio gained ≈ ₹{abs(impact_inr):,.0f}."},
        "watchpoints":["Watch Nifty 50 at 22,500 resistance — breakout could trigger rally to 23,200.","IT sector results season next week — elevated volatility expected.","Track FII flows — net buyers for 3rd consecutive session."],
        "macro_events_to_watch":["RBI MPC meeting outcome (rate decision)","US CPI inflation data (global risk sentiment)","India quarterly GDP data","FII/DII institutional flow data"],
        "headline": f"Nifty 50 +{nifty_chg:.2f}% | Your portfolio gained ≈ ₹{abs(impact_inr):,.0f}",
    }


def _build_impact(salary, portfolio_value, profile_key):
    totals = {"fresher":75_246,"mid_career":492_589,"senior":1_325_793,"home_loan":319_446}
    total = totals.get(profile_key, 492_589)
    components = [
        {"category":"Tax Optimisation","icon":"🧮","annual_value_inr":round(total*0.56,0),"confidence":"high",
         "detail_lines":["Switch tax regime: save ₹40,000/yr","Claim 80CCD(2) NPS: save ₹18,000/yr","Claim 80D health insurance: ₹7,500/yr"],"source_agent":"TaxWizardAgent","formula":"Regime diff + missed deduction savings"},
        {"category":"Portfolio Optimisation","icon":"📊","annual_value_inr":round(total*0.01,0),"confidence":"high",
         "detail_lines":["Consolidate to index funds: save ₹3,473/yr in fees","Overlap reduction saves ₹1,200/yr"],"source_agent":"MFPortfolioXRayAgent","formula":"ER saving = (current ER − 0.10%) × portfolio value"},
        {"category":"Retirement Planning","icon":"🔥","annual_value_inr":round(total*0.10,0),"confidence":"medium",
         "detail_lines":["SIP optimised for target corpus","Retirement readiness score: 52/100"],"source_agent":"FIREPlannerAgent","formula":"Corpus value / SWR optimisation"},
        {"category":"Market Opportunities","icon":"🎯","annual_value_inr":round(total*0.05,0),"confidence":"medium",
         "detail_lines":["Top signal: Reliance (STRONG_BUY, 79%)","Bajaj Finance oversold — reversal trade"],"source_agent":"OpportunityRadarAgent","formula":"Suggested allocation × 3% alpha estimate"},
    ]
    scorecard = [{"rank":i+1,"category":c["category"],"icon":c["icon"],"value":c["annual_value_inr"],"confidence":c["confidence"],"share_pct":round(c["annual_value_inr"]/total*100,1)} for i,c in enumerate(components)]
    pct = round(total/salary*100,1)
    return {
        "total_annual_impact_inr": total,
        "components": components,
        "scorecard": scorecard,
        "cost_of_inaction": {"annual_loss_inr":total,"message":f"Every year you delay costs ≈ ₹{total:,.0f} — act now."},
        "cfp_comparison": {"traditional_cfp_cost":25_000,"ai_cost":0,"net_saving_vs_cfp":25_000,"roi_multiple":round(total/25_000,1),
                           "note":f"A human CFP charges ₹25,000/yr. AI Money Mentor identifies ₹{total:,.0f} in value at ₹0."},
        "headline": f"Total estimated annual value: ₹{total:,.0f} | {round(total/25_000,1)}× ROI vs traditional CFP",
        "impact_statement": f"AI Money Mentor identified ₹{total:,.0f} in annual financial value ({pct}% of income).\n\n🧮 Tax Optimisation: ₹{round(total*0.56):,.0f}/yr\n📊 Portfolio: ₹{round(total*0.01):,.0f}/yr\n🔥 Retirement: ₹{round(total*0.10):,.0f}/yr\n🎯 Opportunities: ₹{round(total*0.05):,.0f}/yr\n\nTraditional CFP charges ₹25,000/yr. This system costs ₹0.",
    }


def _build_audit_trail():
    from datetime import datetime
    now = datetime.now().isoformat(timespec="seconds")
    entries = [
        {"id":1,"timestamp":now,"agent":"Orchestrator","action":"parse_documents","input":{"form16":True,"cams":True},"output":{"status":"parsed"},"formula":"PDF extraction via pdfplumber","data_source":"User uploads"},
        {"id":2,"timestamp":now,"agent":"TaxWizardAgent","action":"calculate_tax_old_regime","input":{"salary":1_800_000},"output":{"total_tax":312_000},"formula":"Taxable = Salary − Deductions; Slabs 0/5/20/30% + 4% cess","data_source":"Form-16"},
        {"id":3,"timestamp":now,"agent":"TaxWizardAgent","action":"calculate_tax_new_regime","input":{"salary":1_800_000},"output":{"total_tax":274_560},"formula":"New regime slabs + ₹75k std deduction + 87A rebate","data_source":"Budget 2024"},
        {"id":4,"timestamp":now,"agent":"TaxWizardAgent","action":"identify_missed_deductions","input":{"deductions":{"80C":120_000}},"output":{"missed":3},"formula":"Potential saving = (Max − Claimed) × 30%","data_source":"Income Tax Act"},
        {"id":5,"timestamp":now,"agent":"MFPortfolioXRayAgent","action":"calculate_portfolio_value","input":{"funds":5},"output":{"total":660_034},"formula":"Total = Σ(units × NAV)","data_source":"CAMS statement"},
        {"id":6,"timestamp":now,"agent":"MFPortfolioXRayAgent","action":"calculate_portfolio_xirr","input":{"funds":5},"output":{"xirr":"17.82%"},"formula":"Solve Σ[CF_t/(1+r)^(days/365)] = 0 via scipy.optimize","data_source":"CAMS purchase + current NAV"},
        {"id":7,"timestamp":now,"agent":"MFPortfolioXRayAgent","action":"analyse_overlap","input":{"funds":5},"output":{"high_overlap_pairs":1},"formula":"Overlap% = |common stocks| / min(|A|,|B|) × 100","data_source":"AMFI fund holdings"},
        {"id":8,"timestamp":now,"agent":"FIREPlannerAgent","action":"calculate_retirement_corpus","input":{"age":35,"expenses":65_000},"output":{"target":61_300_000},"formula":"Corpus = Annual Expense (inflated 6%) / 4% SWR","data_source":"User profile"},
        {"id":9,"timestamp":now,"agent":"FIREPlannerAgent","action":"calculate_required_sip","input":{"target":61_300_000,"years":25},"output":{"sip":22_236},"formula":"SIP = C×r / [((1+r)^n−1)×(1+r)]","data_source":"Computed from corpus"},
        {"id":10,"timestamp":now,"agent":"MoneyHealthScoreAgent","action":"score_emergency_preparedness","input":{"emergency_fund":200_000},"output":{"score":51.3},"formula":"Score = EF/(6×monthly_expenses)×100","data_source":"User input"},
        {"id":11,"timestamp":now,"agent":"OpportunityRadarAgent","action":"radar_scan_complete","input":{"stocks":10},"output":{"opportunities":5},"formula":"Rank = confidence × bullish_signal_count","data_source":"yfinance technical analysis"},
        {"id":12,"timestamp":now,"agent":"PortfolioOptimizerAgent","action":"generate_rebalancing_plan","input":{"risk":"moderate"},"output":{"actions":5},"formula":"Gap = target% − current%; BUY if underweight, SELL if overweight","data_source":"CAMS + target allocation model"},
        {"id":13,"timestamp":now,"agent":"MarketIntelligenceAgent","action":"market_intelligence_complete","input":{"portfolio_value":660_034},"output":{"impact_inr":4_488},"formula":"Impact = Σ(fund_value × sector_weight × sector_change%)","data_source":"yfinance + sector mapping"},
        {"id":14,"timestamp":now,"agent":"FinancialImpactAnalyzer","action":"compute_total_financial_impact","input":{"salary":1_800_000},"output":{"total":492_589,"roi_multiple":19.7},"formula":"Total = Tax + Portfolio ER + Retirement + Opportunity value","data_source":"All agent outputs"},
    ]
    return entries
