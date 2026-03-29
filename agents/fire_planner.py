"""
fire_planner.py
FIRE Planner Agent — computes target corpus, required SIP, and year-by-year projection.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools.finance_tools import (
    calculate_retirement_corpus,
    calculate_sip,
    calculate_required_sip,
)
from audit.audit_logger import get_logger


class FIREPlannerAgent:
    """
    Agent 3: FIRE Planner
    Inputs  : age, income, monthly_expenses, retirement_age, goals, risk_profile
    Outputs : target_corpus, required_sip, timeline_projection, year_by_year
    """

    NAME = "FIREPlannerAgent"

    RETURN_RATES = {
        "conservative": 9.0,
        "moderate": 12.0,
        "aggressive": 14.0,
    }

    def __init__(self):
        self.logger = get_logger()

    def run(
        self,
        age: int,
        income: float,
        monthly_expenses: float,
        retirement_age: int = 60,
        risk_profile: str = "moderate",
        inflation_rate: float = 6.0,
        goals: list | None = None,
    ) -> dict:
        """Run full FIRE planning analysis."""

        annual_return = self.RETURN_RATES.get(risk_profile.lower(), 12.0)
        years_to_retirement = retirement_age - age

        # ── 1. Target corpus ──────────────────────────────────────────────────
        corpus_result = calculate_retirement_corpus(
            current_age=age,
            retirement_age=retirement_age,
            monthly_expenses=monthly_expenses,
            inflation_rate=inflation_rate,
        )
        target_corpus = corpus_result["target_corpus"]

        self.logger.log(
            agent_name=self.NAME,
            action="calculate_retirement_corpus",
            input_data={
                "age": age, "retirement_age": retirement_age,
                "monthly_expenses": monthly_expenses, "inflation_rate": inflation_rate,
            },
            output_data=corpus_result,
            formula="Corpus = (Monthly Expense × 12 × (1+inflation)^years) / withdrawal_rate",
            data_source="User profile / Inflation assumption 6%",
        )

        # ── 2. Required SIP ───────────────────────────────────────────────────
        required_monthly_sip = calculate_required_sip(
            target_corpus=target_corpus,
            years=years_to_retirement,
            annual_return_pct=annual_return,
        )

        self.logger.log(
            agent_name=self.NAME,
            action="calculate_required_sip",
            input_data={
                "target_corpus": target_corpus,
                "years": years_to_retirement,
                "annual_return_pct": annual_return,
            },
            output_data={"required_monthly_sip": required_monthly_sip},
            formula="SIP = C × r / [((1+r)^n - 1) × (1+r)] where r=monthly_rate, n=months",
            data_source="Computed from target corpus",
        )

        # ── 3. Year-by-year projection ────────────────────────────────────────
        projection = self._build_projection(
            monthly_sip=required_monthly_sip,
            annual_return=annual_return,
            years=years_to_retirement,
            current_age=age,
        )

        # ── 4. FIRE milestone check ───────────────────────────────────────────
        fire_age = self._find_fire_age(
            monthly_sip=required_monthly_sip,
            annual_return=annual_return,
            target_corpus=target_corpus,
            current_age=age,
            max_years=40,
        )

        # ── 5. Goal SIP breakdown ─────────────────────────────────────────────
        goal_breakdown = self._compute_goal_sips(goals or [], annual_return)

        result = {
            "current_age": age,
            "retirement_age": retirement_age,
            "years_to_retirement": years_to_retirement,
            "risk_profile": risk_profile,
            "assumed_return_pct": annual_return,
            "inflation_rate": inflation_rate,
            "corpus": corpus_result,
            "target_corpus": target_corpus,
            "required_monthly_sip": required_monthly_sip,
            "projection": projection,
            "fire_age": fire_age,
            "goal_breakdown": goal_breakdown,
            "headline": (
                f"Start a SIP of ₹{required_monthly_sip:,.0f}/month to retire at {retirement_age} "
                f"with ₹{target_corpus/1e7:.2f} Cr corpus."
            ),
        }

        return result

    def _build_projection(self, monthly_sip, annual_return, years, current_age):
        """Build year-by-year corpus accumulation table."""
        r = annual_return / 12 / 100
        corpus = 0
        rows = []
        for yr in range(1, years + 1):
            months = yr * 12
            if r == 0:
                corpus = monthly_sip * months
            else:
                corpus = monthly_sip * (((1 + r) ** months - 1) / r) * (1 + r)
            rows.append({
                "year": yr,
                "age": current_age + yr,
                "corpus": round(corpus, 2),
                "total_invested": round(monthly_sip * months, 2),
                "gains": round(corpus - monthly_sip * months, 2),
            })
        return rows

    def _find_fire_age(self, monthly_sip, annual_return, target_corpus, current_age, max_years):
        """Find the earliest year the portfolio crosses target corpus."""
        r = annual_return / 12 / 100
        for yr in range(1, max_years + 1):
            months = yr * 12
            corpus = monthly_sip * (((1 + r) ** months - 1) / r) * (1 + r) if r else monthly_sip * months
            if corpus >= target_corpus:
                return current_age + yr
        return current_age + max_years

    def _compute_goal_sips(self, goals, annual_return):
        """Compute per-goal SIP requirements."""
        breakdown = []
        for g in goals:
            target = g.get("target_amount", 0)
            years = g.get("years", 5)
            if target > 0:
                sip = calculate_required_sip(target, years, annual_return)
                breakdown.append({
                    "goal": g.get("name", "Goal"),
                    "target_amount": target,
                    "years": years,
                    "required_monthly_sip": sip,
                    "formula": "Reverse SIP formula",
                })
        return breakdown
