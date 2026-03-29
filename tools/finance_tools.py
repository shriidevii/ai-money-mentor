"""
finance_tools.py
Core financial calculation functions used across all agents.
"""

import numpy as np
from datetime import date


# ─── Tax Calculation ───────────────────────────────────────────────────────────

def calculate_tax_old_regime(gross_salary: float, deductions: dict) -> dict:
    """
    Calculate income tax under the OLD regime (with deductions).
    Returns: tax_liability, effective_rate, breakdown
    """
    total_deductions = sum(deductions.values())
    taxable_income = max(0, gross_salary - total_deductions)

    slabs = [
        (250_000, 0.00),
        (500_000, 0.05),
        (1_000_000, 0.20),
        (float("inf"), 0.30),
    ]

    tax = 0.0
    breakdown = []
    prev = 0
    for limit, rate in slabs:
        if taxable_income <= prev:
            break
        slab_income = min(taxable_income, limit) - prev
        slab_tax = slab_income * rate
        tax += slab_tax
        breakdown.append({"slab": f"₹{prev:,}–₹{min(taxable_income, limit):,}", "rate": f"{rate*100:.0f}%", "tax": slab_tax})
        prev = limit

    # 4 % health and education cess
    cess = tax * 0.04
    total_tax = tax + cess

    return {
        "regime": "old",
        "gross_salary": gross_salary,
        "total_deductions": total_deductions,
        "taxable_income": taxable_income,
        "base_tax": round(tax, 2),
        "cess": round(cess, 2),
        "total_tax": round(total_tax, 2),
        "effective_rate": round((total_tax / gross_salary) * 100, 2) if gross_salary else 0,
        "breakdown": breakdown,
    }


def calculate_tax_new_regime(gross_salary: float) -> dict:
    """
    Calculate income tax under the NEW regime (FY 2024-25 slabs).
    Standard deduction of ₹75,000 applies automatically.
    """
    standard_deduction = 75_000
    taxable_income = max(0, gross_salary - standard_deduction)

    slabs = [
        (300_000, 0.00),
        (700_000, 0.05),
        (1_000_000, 0.10),
        (1_200_000, 0.15),
        (1_500_000, 0.20),
        (float("inf"), 0.30),
    ]

    tax = 0.0
    breakdown = []
    prev = 0
    for limit, rate in slabs:
        if taxable_income <= prev:
            break
        slab_income = min(taxable_income, limit) - prev
        slab_tax = slab_income * rate
        tax += slab_tax
        breakdown.append({"slab": f"₹{prev:,}–₹{min(taxable_income, limit):,}", "rate": f"{rate*100:.0f}%", "tax": slab_tax})
        prev = limit

    # Rebate u/s 87A — if taxable income ≤ ₹7 lakh, no tax
    if taxable_income <= 700_000:
        tax = 0.0

    cess = tax * 0.04
    total_tax = tax + cess

    return {
        "regime": "new",
        "gross_salary": gross_salary,
        "standard_deduction": standard_deduction,
        "taxable_income": taxable_income,
        "base_tax": round(tax, 2),
        "cess": round(cess, 2),
        "total_tax": round(total_tax, 2),
        "effective_rate": round((total_tax / gross_salary) * 100, 2) if gross_salary else 0,
        "breakdown": breakdown,
    }


def identify_missed_deductions(deductions: dict, salary: float) -> list:
    """
    Given declared deductions, identify commonly missed Indian tax deductions.
    """
    missed = []

    sec80c = deductions.get("80C", 0)
    if sec80c < 150_000:
        missed.append({
            "section": "80C",
            "current": sec80c,
            "max_allowed": 150_000,
            "potential_savings": min(150_000 - sec80c, 150_000) * 0.30,
            "hint": "Maximize ELSS, PPF, NSC, LIC premium to ₹1.5L limit",
        })

    if deductions.get("80D", 0) == 0:
        missed.append({
            "section": "80D",
            "current": 0,
            "max_allowed": 25_000,
            "potential_savings": 25_000 * 0.30,
            "hint": "Health insurance premium for self/family (up to ₹25,000)",
        })

    if deductions.get("80CCD2", 0) == 0:
        nps_employer = salary * 0.10
        missed.append({
            "section": "80CCD(2)",
            "current": 0,
            "max_allowed": nps_employer,
            "potential_savings": nps_employer * 0.30,
            "hint": "Employer NPS contribution (10% of salary) — over & above ₹1.5L",
        })

    if deductions.get("HRA", 0) == 0 and salary > 600_000:
        hra_estimate = salary * 0.40
        missed.append({
            "section": "HRA",
            "current": 0,
            "max_allowed": hra_estimate,
            "potential_savings": hra_estimate * 0.30,
            "hint": "If you pay rent, claim HRA exemption (submit landlord receipts)",
        })

    return missed


# ─── SIP / Investment Calculations ─────────────────────────────────────────────

def calculate_sip(monthly_sip: float, annual_return_pct: float, years: int) -> dict:
    """
    Future value of a regular SIP using compound interest.
    Formula: FV = P × [((1+r)^n - 1) / r] × (1+r)
    """
    r = annual_return_pct / 12 / 100
    n = years * 12
    if r == 0:
        fv = monthly_sip * n
    else:
        fv = monthly_sip * (((1 + r) ** n - 1) / r) * (1 + r)
    total_invested = monthly_sip * n
    wealth_gained = fv - total_invested

    return {
        "monthly_sip": monthly_sip,
        "years": years,
        "annual_return_pct": annual_return_pct,
        "total_invested": round(total_invested, 2),
        "future_value": round(fv, 2),
        "wealth_gained": round(wealth_gained, 2),
        "formula": "FV = P × [((1+r)^n - 1) / r] × (1+r)",
    }


def calculate_retirement_corpus(
    current_age: int,
    retirement_age: int,
    monthly_expenses: float,
    inflation_rate: float = 6.0,
    withdrawal_rate: float = 4.0,
) -> dict:
    """
    Target corpus using the 4 % safe withdrawal rule with inflation-adjusted expenses.
    """
    years_to_retirement = retirement_age - current_age
    future_monthly_expense = monthly_expenses * ((1 + inflation_rate / 100) ** years_to_retirement)
    annual_expense_at_retirement = future_monthly_expense * 12
    target_corpus = annual_expense_at_retirement / (withdrawal_rate / 100)

    return {
        "current_monthly_expenses": monthly_expenses,
        "inflation_rate": inflation_rate,
        "years_to_retirement": years_to_retirement,
        "future_monthly_expense": round(future_monthly_expense, 2),
        "annual_expense_at_retirement": round(annual_expense_at_retirement, 2),
        "target_corpus": round(target_corpus, 2),
        "formula": "Corpus = Annual Expense / Withdrawal Rate; Expenses inflated at given rate",
    }


def calculate_required_sip(target_corpus: float, years: int, annual_return_pct: float) -> float:
    """Reverse-calculate the monthly SIP needed to reach a target corpus."""
    r = annual_return_pct / 12 / 100
    n = years * 12
    if r == 0:
        return target_corpus / n
    sip = target_corpus * r / (((1 + r) ** n - 1) * (1 + r))
    return round(sip, 2)


def calculate_portfolio_value(holdings: list) -> dict:
    """
    Compute total portfolio value and allocation percentages.
    holdings: [{"fund_name": str, "units": float, "nav": float, "current_value": float}, ...]
    """
    total = sum(h.get("current_value", h.get("units", 0) * h.get("nav", 0)) for h in holdings)
    allocation = []
    for h in holdings:
        val = h.get("current_value", h.get("units", 0) * h.get("nav", 0))
        allocation.append({
            "fund_name": h["fund_name"],
            "current_value": round(val, 2),
            "weight_pct": round((val / total) * 100, 2) if total else 0,
        })
    return {"total_value": round(total, 2), "allocation": allocation}


def calculate_diversification_score(allocation: list) -> dict:
    """
    Herfindahl-Hirschman Index (HHI) based diversification score.
    Lower HHI = better diversification (score 0-100).
    """
    weights = [a["weight_pct"] / 100 for a in allocation]
    hhi = sum(w ** 2 for w in weights)
    max_hhi = 1.0
    min_hhi = 1 / len(weights) if weights else 1
    score = round((1 - (hhi - min_hhi) / (max_hhi - min_hhi)) * 100, 1) if len(weights) > 1 else 0
    return {
        "hhi": round(hhi, 4),
        "diversification_score": max(0, min(100, score)),
        "interpretation": "Well diversified" if score > 70 else "Moderately diversified" if score > 40 else "Concentrated portfolio",
    }
