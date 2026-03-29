"""
overlap_analysis.py
Detects overlapping holdings across mutual funds in a portfolio.
Uses common large-cap/index stock lists as a proxy for CAMS data.
"""

# Representative top holdings for common Indian fund categories.
# In production, pull live data from mftool or AMFI API.
FUND_HOLDINGS_DB = {
    "nifty 50": ["Reliance", "HDFC Bank", "ICICI Bank", "Infosys", "TCS", "Hindustan Unilever",
                 "Bajaj Finance", "Kotak Mahindra", "L&T", "ITC", "Bharti Airtel", "Axis Bank",
                 "Asian Paints", "Wipro", "HCL Tech"],
    "flexi cap": ["HDFC Bank", "ICICI Bank", "Infosys", "Reliance", "Bajaj Finance", "Tata Motors",
                  "Maruti Suzuki", "L&T", "Sun Pharma", "Divi's Lab", "Titan", "Nestle"],
    "large cap": ["HDFC Bank", "Reliance", "ICICI Bank", "TCS", "Infosys", "Kotak Mahindra",
                  "Axis Bank", "L&T", "ITC", "Bajaj Finance", "HCL Tech", "Asian Paints"],
    "mid cap": ["Voltas", "Minda", "Trent", "Astral", "Persistent Systems", "Polycab", "Coforge",
                "Oberoi Realty", "Max Financial", "Ceat", "Chola Finance"],
    "small cap": ["KPIT Tech", "Dodla Dairy", "Birlasoft", "JB Chemicals", "Praj Industries",
                  "Sudarshan Chemical", "Rolex Rings", "Neuland Labs"],
    "elss": ["HDFC Bank", "ICICI Bank", "Infosys", "Reliance", "L&T", "Bajaj Finance",
             "Axis Bank", "TCS", "Kotak Mahindra", "Maruti Suzuki"],
    "index fund": ["Reliance", "HDFC Bank", "ICICI Bank", "Infosys", "TCS", "Hindustan Unilever",
                   "Bajaj Finance", "Kotak Mahindra", "L&T", "ITC"],
}

DEFAULT_EXPENSE_RATIOS = {
    "nifty 50": 0.10,
    "flexi cap": 1.50,
    "large cap": 1.20,
    "mid cap": 1.60,
    "small cap": 1.80,
    "elss": 1.40,
    "index fund": 0.15,
    "default": 1.00,
}


def _infer_category(fund_name: str) -> str:
    """Map a fund name to a category for holdings lookup."""
    name_lower = fund_name.lower()
    for cat in FUND_HOLDINGS_DB:
        if cat in name_lower:
            return cat
    if any(k in name_lower for k in ["nifty", "sensex", "index"]):
        return "index fund"
    if "elss" in name_lower or "tax" in name_lower:
        return "elss"
    if "mid" in name_lower:
        return "mid cap"
    if "small" in name_lower:
        return "small cap"
    if "flexi" in name_lower or "multi" in name_lower:
        return "flexi cap"
    return "large cap"


def analyse_overlap(holdings: list) -> dict:
    """
    Compute pairwise overlap between funds.
    holdings: [{"fund_name": str, "current_value": float}, ...]
    Returns overlap matrix and key duplicate exposures.
    """
    fund_stocks = {}
    for h in holdings:
        cat = _infer_category(h["fund_name"])
        fund_stocks[h["fund_name"]] = set(FUND_HOLDINGS_DB.get(cat, []))

    fund_names = list(fund_stocks.keys())
    overlap_matrix = []

    for i, f1 in enumerate(fund_names):
        row = []
        for j, f2 in enumerate(fund_names):
            if i == j:
                row.append(100.0)
            else:
                stocks_1 = fund_stocks[f1]
                stocks_2 = fund_stocks[f2]
                if not stocks_1 or not stocks_2:
                    row.append(0.0)
                else:
                    overlap_count = len(stocks_1 & stocks_2)
                    overlap_pct = round(overlap_count / min(len(stocks_1), len(stocks_2)) * 100, 1)
                    row.append(overlap_pct)
        overlap_matrix.append({"fund": f1, "overlaps": dict(zip(fund_names, row))})

    # Find high-overlap pairs (> 50 %)
    high_overlap_pairs = []
    for i, f1 in enumerate(fund_names):
        for j, f2 in enumerate(fund_names):
            if j > i:
                pct = overlap_matrix[i]["overlaps"][f2]
                if pct > 50:
                    high_overlap_pairs.append({
                        "fund_a": f1,
                        "fund_b": f2,
                        "overlap_pct": pct,
                        "warning": f"{f1} and {f2} share {pct:.0f}% of holdings — you're paying 2× fees for the same exposure",
                    })

    return {
        "overlap_matrix": overlap_matrix,
        "high_overlap_pairs": high_overlap_pairs,
        "recommendation": (
            "Consolidate overlapping large-cap funds into a single index fund to reduce expense ratio drag."
            if high_overlap_pairs else
            "Good job — minimal overlap detected across your funds."
        ),
    }


def estimate_expense_ratio_drag(holdings: list) -> dict:
    """
    Estimate annual expense ratio drag on the portfolio.
    Returns: total_er_drag_inr, weighted_average_er
    """
    total_value = sum(h.get("current_value", 0) for h in holdings)
    weighted_er = 0.0
    details = []

    for h in holdings:
        cat = _infer_category(h["fund_name"])
        er = DEFAULT_EXPENSE_RATIOS.get(cat, DEFAULT_EXPENSE_RATIOS["default"])
        val = h.get("current_value", 0)
        weight = val / total_value if total_value else 0
        drag_inr = val * er / 100
        weighted_er += weight * er
        details.append({
            "fund_name": h["fund_name"],
            "expense_ratio_pct": er,
            "annual_drag_inr": round(drag_inr, 2),
        })

    # Benchmark: if all replaced by index funds at 0.10 % ER
    index_er = 0.10
    potential_saving = total_value * (weighted_er - index_er) / 100

    return {
        "weighted_average_er": round(weighted_er, 3),
        "total_annual_drag_inr": round(total_value * weighted_er / 100, 2),
        "potential_saving_vs_index": round(potential_saving, 2),
        "fund_details": details,
        "note": f"Switching to index funds could save ~₹{potential_saving:,.0f}/yr in fees.",
    }
