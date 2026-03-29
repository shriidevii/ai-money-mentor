"""
money_health.py
Money Health Score Agent — 6-dimension financial wellness score (0–100).
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from audit.audit_logger import get_logger


DIMENSION_WEIGHTS = {
    "emergency_preparedness": 0.20,
    "insurance_coverage":     0.15,
    "investment_diversification": 0.20,
    "debt_health":            0.15,
    "tax_efficiency":         0.15,
    "retirement_readiness":   0.15,
}


class MoneyHealthScoreAgent:
    """
    Agent 4: Money Health Score
    Inputs  : user profile + analysis outputs from other agents
    Outputs : overall_score, dimension_scores, recommendations
    """

    NAME = "MoneyHealthScoreAgent"

    def __init__(self):
        self.logger = get_logger()

    def run(
        self,
        salary: float,
        monthly_expenses: float,
        emergency_fund: float,
        has_health_insurance: bool,
        has_life_insurance: bool,
        total_debt_emi: float,
        portfolio_value: float,
        diversification_score: float,
        tax_efficiency_pct: float,
        retirement_corpus_gap_pct: float,
    ) -> dict:
        """Compute all six dimensions and return composite score."""

        dimensions = {}

        # ── 1. Emergency Preparedness (target: 6 months expenses) ────────────
        months_covered = emergency_fund / monthly_expenses if monthly_expenses else 0
        ep_score = min(100, (months_covered / 6) * 100)
        dimensions["emergency_preparedness"] = {
            "score": round(ep_score, 1),
            "months_covered": round(months_covered, 1),
            "target_months": 6,
            "formula": "Score = (Emergency Fund / (6 × Monthly Expenses)) × 100",
            "status": "✅ Adequate" if ep_score >= 80 else "⚠️ Build more emergency buffer",
        }

        self.logger.log(
            agent_name=self.NAME,
            action="score_emergency_preparedness",
            input_data={"emergency_fund": emergency_fund, "monthly_expenses": monthly_expenses},
            output_data=dimensions["emergency_preparedness"],
            formula="Score = (emergency_fund / 6×monthly_expenses) × 100, capped at 100",
            data_source="User input",
        )

        # ── 2. Insurance Coverage ─────────────────────────────────────────────
        ins_score = 0
        if has_health_insurance:
            ins_score += 50
        if has_life_insurance:
            ins_score += 50
        dimensions["insurance_coverage"] = {
            "score": float(ins_score),
            "has_health_insurance": has_health_insurance,
            "has_life_insurance": has_life_insurance,
            "formula": "50 pts per insurance type (health + life)",
            "status": "✅ Covered" if ins_score == 100 else "⚠️ Get " + (
                "life + health insurance" if ins_score == 0 else
                "life insurance" if has_health_insurance else "health insurance"
            ),
        }

        self.logger.log(
            agent_name=self.NAME,
            action="score_insurance_coverage",
            input_data={"health": has_health_insurance, "life": has_life_insurance},
            output_data=dimensions["insurance_coverage"],
            formula="50 pts health + 50 pts life",
            data_source="User input",
        )

        # ── 3. Investment Diversification ─────────────────────────────────────
        dimensions["investment_diversification"] = {
            "score": round(diversification_score, 1),
            "raw_score": diversification_score,
            "formula": "HHI-based diversification score from portfolio analysis",
            "status": "✅ Well diversified" if diversification_score > 70 else "⚠️ Diversify further",
        }

        # ── 4. Debt Health (target: EMI < 40 % of salary) ────────────────────
        monthly_income = salary / 12
        debt_ratio = total_debt_emi / monthly_income if monthly_income else 1
        debt_score = max(0, (1 - debt_ratio / 0.40) * 100) if debt_ratio <= 0.40 else max(0, 100 - (debt_ratio - 0.40) * 250)
        dimensions["debt_health"] = {
            "score": round(min(100, debt_score), 1),
            "debt_to_income_ratio": round(debt_ratio * 100, 1),
            "target_ratio": 40,
            "formula": "Score = max(0, (1 - EMI/(0.40×monthly income)) × 100)",
            "status": "✅ Healthy debt level" if debt_ratio <= 0.35 else "⚠️ High EMI burden",
        }

        self.logger.log(
            agent_name=self.NAME,
            action="score_debt_health",
            input_data={"total_debt_emi": total_debt_emi, "salary": salary},
            output_data=dimensions["debt_health"],
            formula="Debt-to-income ratio; target ≤ 40%",
            data_source="User input",
        )

        # ── 5. Tax Efficiency ─────────────────────────────────────────────────
        tax_score = min(100, tax_efficiency_pct)
        dimensions["tax_efficiency"] = {
            "score": round(tax_score, 1),
            "efficiency_pct": tax_efficiency_pct,
            "formula": "Score = tax savings utilised / max possible savings × 100",
            "status": "✅ Tax optimised" if tax_score > 70 else "⚠️ Missing deductions",
        }

        # ── 6. Retirement Readiness ───────────────────────────────────────────
        ret_score = max(0, 100 - retirement_corpus_gap_pct)
        dimensions["retirement_readiness"] = {
            "score": round(ret_score, 1),
            "corpus_gap_pct": retirement_corpus_gap_pct,
            "formula": "Score = 100 − corpus_gap% (how far current corpus is from target)",
            "status": "✅ On track" if ret_score > 70 else "⚠️ Increase retirement SIP",
        }

        self.logger.log(
            agent_name=self.NAME,
            action="score_retirement_readiness",
            input_data={"corpus_gap_pct": retirement_corpus_gap_pct, "portfolio_value": portfolio_value},
            output_data=dimensions["retirement_readiness"],
            formula="Score = 100 − gap%, where gap = (target - current) / target × 100",
            data_source="FIRE planner + CAMS portfolio",
        )

        # ── Composite score ───────────────────────────────────────────────────
        overall = sum(
            dimensions[dim]["score"] * weight
            for dim, weight in DIMENSION_WEIGHTS.items()
        )
        overall = round(overall, 1)

        grade = (
            "Excellent 🌟" if overall >= 85 else
            "Good 👍" if overall >= 70 else
            "Average 📈" if overall >= 50 else
            "Needs Work ⚠️"
        )

        # Priority recommendations
        recs = sorted(dimensions.items(), key=lambda x: x[1]["score"])[:3]
        recommendations = [
            {"dimension": k.replace("_", " ").title(), "score": v["score"], "action": v["status"]}
            for k, v in recs
        ]

        result = {
            "overall_score": overall,
            "grade": grade,
            "dimensions": dimensions,
            "recommendations": recommendations,
            "headline": f"Your Financial Health Score is {overall}/100 — {grade}",
        }

        self.logger.log(
            agent_name=self.NAME,
            action="compute_overall_score",
            input_data=DIMENSION_WEIGHTS,
            output_data={"overall_score": overall, "grade": grade},
            formula="Weighted average: Σ(dimension_score × weight)",
            data_source="All 6 dimension scores",
        )

        return result
