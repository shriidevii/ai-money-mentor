"""
xirr_calculator.py
Extended Internal Rate of Return (XIRR) using scipy.optimize.
Matches Excel / CAMS XIRR output.
"""

from datetime import date
from typing import List, Tuple
import numpy as np

try:
    from scipy.optimize import brentq
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False


def xirr(cash_flows: List[Tuple[date, float]], guess: float = 0.1) -> float:
    """
    Calculate XIRR given a list of (date, cash_flow) tuples.
    Negative cash_flow = investment (outflow).
    Positive cash_flow = redemption or current value (inflow).

    Returns annualised IRR as a decimal (e.g. 0.12 for 12 %).
    """
    if not cash_flows:
        return 0.0

    dates, amounts = zip(*cash_flows)
    base_date = dates[0]
    years = [(d - base_date).days / 365.0 for d in dates]

    def npv(rate):
        return sum(cf / ((1 + rate) ** t) for cf, t in zip(amounts, years))

    if not SCIPY_AVAILABLE:
        # Fallback: Newton-Raphson approximation
        rate = guess
        for _ in range(100):
            f = npv(rate)
            df = sum(-t * cf / ((1 + rate) ** (t + 1)) for cf, t in zip(amounts, years))
            if df == 0:
                break
            new_rate = rate - f / df
            if abs(new_rate - rate) < 1e-7:
                rate = new_rate
                break
            rate = new_rate
        return round(rate, 6)

    try:
        result = brentq(npv, -0.999, 10.0, xtol=1e-8, maxiter=500)
        return round(result, 6)
    except (ValueError, RuntimeError):
        return 0.0


def format_xirr(rate: float) -> str:
    """Format XIRR decimal as percentage string."""
    return f"{rate * 100:.2f}%"


def calculate_portfolio_xirr(holdings: list) -> dict:
    """
    Estimate XIRR for a portfolio given purchase data.
    holdings: list of dicts with keys:
        fund_name, purchase_date, purchase_value, current_value, current_date (optional)
    """
    results = []
    today = date.today()

    for h in holdings:
        try:
            purchase_date = h.get("purchase_date", today)
            if isinstance(purchase_date, str):
                from datetime import datetime
                purchase_date = datetime.strptime(purchase_date, "%Y-%m-%d").date()

            current_date = h.get("current_date", today)
            if isinstance(current_date, str):
                from datetime import datetime
                current_date = datetime.strptime(current_date, "%Y-%m-%d").date()

            purchase_value = float(h.get("purchase_value", h.get("current_value", 0)))
            current_value = float(h.get("current_value", 0))

            cash_flows = [
                (purchase_date, -purchase_value),
                (current_date, current_value),
            ]

            rate = xirr(cash_flows)
            results.append({
                "fund_name": h["fund_name"],
                "xirr": rate,
                "xirr_pct": format_xirr(rate),
                "purchase_value": purchase_value,
                "current_value": current_value,
                "gain_loss": round(current_value - purchase_value, 2),
            })
        except Exception as e:
            results.append({
                "fund_name": h.get("fund_name", "Unknown"),
                "xirr": 0.0,
                "xirr_pct": "N/A",
                "error": str(e),
            })

    # Portfolio-level XIRR
    total_invested = sum(r.get("purchase_value", 0) for r in results)
    total_current = sum(r.get("current_value", 0) for r in results)

    portfolio_cash_flows = []
    for h in holdings:
        try:
            purchase_date = h.get("purchase_date", today)
            if isinstance(purchase_date, str):
                from datetime import datetime
                purchase_date = datetime.strptime(purchase_date, "%Y-%m-%d").date()
            portfolio_cash_flows.append((purchase_date, -float(h.get("purchase_value", h.get("current_value", 0)))))
        except Exception:
            pass

    if portfolio_cash_flows:
        portfolio_cash_flows.append((today, total_current))
        portfolio_xirr = xirr(portfolio_cash_flows)
    else:
        portfolio_xirr = 0.0

    return {
        "fund_xirrs": results,
        "portfolio_xirr": portfolio_xirr,
        "portfolio_xirr_pct": format_xirr(portfolio_xirr),
        "total_invested": round(total_invested, 2),
        "total_current_value": round(total_current, 2),
        "total_gain_loss": round(total_current - total_invested, 2),
    }
