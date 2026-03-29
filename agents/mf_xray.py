"""
mf_xray.py
MF Portfolio X-Ray Agent — analyses mutual fund portfolio.
Computes value, allocation, XIRR, overlap, and expense ratio drag.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools.finance_tools import calculate_portfolio_value, calculate_diversification_score
from tools.xirr_calculator import calculate_portfolio_xirr
from tools.overlap_analysis import analyse_overlap, estimate_expense_ratio_drag
from audit.audit_logger import get_logger


# Nifty 50 benchmark XIRR for comparison (annualised ~14 % over long term)
NIFTY50_BENCHMARK_XIRR = 0.14


class MFPortfolioXRayAgent:
    """
    Agent 2: MF Portfolio X-Ray
    Inputs  : holdings list from CAMS parser
    Outputs : portfolio_value, allocation, xirr, overlap, expense_ratio_drag, insights
    """

    NAME = "MFPortfolioXRayAgent"

    def __init__(self):
        self.logger = get_logger()

    def run(self, holdings: list) -> dict:
        """Run full portfolio X-ray analysis."""

        if not holdings:
            return {"error": "No holdings data provided."}

        # ── 1. Portfolio value & allocation ───────────────────────────────────
        portfolio = calculate_portfolio_value(holdings)

        self.logger.log(
            agent_name=self.NAME,
            action="calculate_portfolio_value",
            input_data={"fund_count": len(holdings)},
            output_data=portfolio,
            formula="Total = Σ(units × NAV); Weight = fund_value / total_value × 100",
            data_source="CAMS Consolidated Statement",
        )

        # ── 2. Diversification score ──────────────────────────────────────────
        diversification = calculate_diversification_score(portfolio["allocation"])

        self.logger.log(
            agent_name=self.NAME,
            action="calculate_diversification_score",
            input_data=portfolio["allocation"],
            output_data=diversification,
            formula="HHI = Σ(weight²); Score = (1 - normalised_HHI) × 100",
            data_source="CAMS portfolio weights",
        )

        # ── 3. XIRR ───────────────────────────────────────────────────────────
        xirr_result = calculate_portfolio_xirr(holdings)

        self.logger.log(
            agent_name=self.NAME,
            action="calculate_portfolio_xirr",
            input_data={"holdings": [h["fund_name"] for h in holdings]},
            output_data={
                "portfolio_xirr_pct": xirr_result["portfolio_xirr_pct"],
                "total_gain_loss": xirr_result["total_gain_loss"],
            },
            formula="XIRR: solve for r in Σ[CF_t / (1+r)^(t/365)] = 0",
            data_source="CAMS purchase & current NAV data",
        )

        # ── 4. Overlap analysis ───────────────────────────────────────────────
        overlap = analyse_overlap(holdings)

        self.logger.log(
            agent_name=self.NAME,
            action="analyse_overlap",
            input_data={"funds": [h["fund_name"] for h in holdings]},
            output_data={
                "high_overlap_pairs": len(overlap["high_overlap_pairs"]),
                "recommendation": overlap["recommendation"],
            },
            formula="Overlap% = |common stocks| / min(|fund_a|, |fund_b|) × 100",
            data_source="Fund holdings database (AMFI / top-10 holdings)",
        )

        # ── 5. Expense ratio drag ─────────────────────────────────────────────
        er_drag = estimate_expense_ratio_drag(holdings)

        self.logger.log(
            agent_name=self.NAME,
            action="estimate_expense_ratio_drag",
            input_data={"total_value": portfolio["total_value"]},
            output_data=er_drag,
            formula="Drag = portfolio_value × weighted_avg_ER%; Saving vs index (0.10% ER)",
            data_source="SEBI TER disclosure / AMFI data",
        )

        # ── 6. Benchmark comparison ───────────────────────────────────────────
        portfolio_xirr = xirr_result["portfolio_xirr"]
        alpha = portfolio_xirr - NIFTY50_BENCHMARK_XIRR
        benchmark_comparison = {
            "portfolio_xirr_pct": xirr_result["portfolio_xirr_pct"],
            "nifty50_benchmark_pct": f"{NIFTY50_BENCHMARK_XIRR * 100:.1f}%",
            "alpha_pct": f"{alpha * 100:.2f}%",
            "verdict": (
                f"Your portfolio {'beats' if alpha > 0 else 'lags'} the Nifty 50 benchmark "
                f"by {abs(alpha)*100:.2f}%."
            ),
        }

        # ── 7. Actionable insights ────────────────────────────────────────────
        insights = self._generate_insights(portfolio, xirr_result, overlap, er_drag, diversification)

        result = {
            "portfolio_value": portfolio["total_value"],
            "allocation": portfolio["allocation"],
            "diversification": diversification,
            "xirr": xirr_result,
            "overlap": overlap,
            "expense_ratio_drag": er_drag,
            "benchmark_comparison": benchmark_comparison,
            "insights": insights,
            "headline": (
                f"Portfolio worth ₹{portfolio['total_value']:,.0f} | "
                f"XIRR {xirr_result['portfolio_xirr_pct']} | "
                f"Annual fee drag ₹{er_drag['total_annual_drag_inr']:,.0f}"
            ),
        }

        return result

    def _generate_insights(self, portfolio, xirr, overlap, er_drag, diversification) -> list:
        insights = []

        if overlap["high_overlap_pairs"]:
            insights.append({
                "type": "warning",
                "title": "High Fund Overlap Detected",
                "detail": overlap["recommendation"],
            })

        if er_drag["weighted_average_er"] > 1.0:
            insights.append({
                "type": "warning",
                "title": f"High Expense Ratio: {er_drag['weighted_average_er']:.2f}%",
                "detail": er_drag["note"],
            })

        if diversification["diversification_score"] < 50:
            insights.append({
                "type": "info",
                "title": "Concentrated Portfolio",
                "detail": "Consider spreading across more fund categories (debt, international).",
            })

        if xirr["portfolio_xirr"] > NIFTY50_BENCHMARK_XIRR:
            insights.append({
                "type": "success",
                "title": "Outperforming Benchmark",
                "detail": f"Your portfolio XIRR of {xirr['portfolio_xirr_pct']} beats the Nifty 50.",
            })

        return insights
