"""
impact_analyzer.py
Financial Impact Analyzer — aggregates all agent outputs into a single,
quantified impact statement that answers: "What is this AI worth to me?"
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from audit.audit_logger import get_logger


# ─── Impact benchmark constants ──────────────────────────────────────────────
TRADITIONAL_CFP_COST_PER_YEAR    = 25_000   # ₹ — what a human CFP charges
AVG_INDIAN_TAXPAYER_MISSED       = 28_000   # ₹ — ClearTax estimate
AVG_ER_DRAG_ON_2_8L_PORTFOLIO    =    840   # ₹/yr — 0.3% on ₹2.8L
RETIREMENT_YEAR_VALUE            = 200_000  # ₹ — approx value of retiring 1 yr earlier


class FinancialImpactAnalyzer:
    """
    Agent 9: Financial Impact Analyzer
    Aggregates tax savings, portfolio improvements, retirement gains, and
    opportunity value to produce a total annual financial impact number.
    """

    NAME = "FinancialImpactAnalyzer"

    def __init__(self):
        self.logger = get_logger()

    def run(
        self,
        tax_result:          dict,
        mf_result:           dict,
        fire_result:         dict,
        health_result:       dict,
        optimizer_result:    dict | None = None,
        radar_result:        dict | None = None,
        portfolio_value:     float = 0,
        salary:              float = 0,
    ) -> dict:
        """
        Compute total financial impact from all agent recommendations.
        Returns a structured impact report with per-category breakdowns.
        """

        components = []
        total_impact = 0.0

        # ── 1. Tax savings ────────────────────────────────────────────────────
        tax_saving = self._compute_tax_impact(tax_result)
        components.append(tax_saving)
        total_impact += tax_saving["annual_value_inr"]

        # ── 2. Portfolio optimisation (ER + overlap) ──────────────────────────
        portfolio_gain = self._compute_portfolio_impact(mf_result, optimizer_result, portfolio_value)
        components.append(portfolio_gain)
        total_impact += portfolio_gain["annual_value_inr"]

        # ── 3. Retirement improvement ─────────────────────────────────────────
        retirement_gain = self._compute_retirement_impact(fire_result, health_result, salary)
        components.append(retirement_gain)
        total_impact += retirement_gain["annual_value_inr"]

        # ── 4. Opportunity signals value ──────────────────────────────────────
        if radar_result:
            opp_gain = self._compute_opportunity_impact(radar_result, portfolio_value)
            components.append(opp_gain)
            total_impact += opp_gain["annual_value_inr"]

        # ── 5. Cost of doing nothing ──────────────────────────────────────────
        cost_of_inaction = self._cost_of_inaction(tax_result, mf_result, fire_result)

        # ── 6. CFP comparison ─────────────────────────────────────────────────
        cfp_comparison = {
            "traditional_cfp_cost":   TRADITIONAL_CFP_COST_PER_YEAR,
            "ai_cost":                0,
            "net_saving_vs_cfp":      TRADITIONAL_CFP_COST_PER_YEAR,
            "roi_multiple":           round(total_impact / max(TRADITIONAL_CFP_COST_PER_YEAR, 1), 1),
            "note": (
                f"A human CFP charges ₹{TRADITIONAL_CFP_COST_PER_YEAR:,}/yr for similar analysis. "
                f"AI Money Mentor costs ₹0 and identifies ₹{total_impact:,.0f} in annual value."
            ),
        }

        # ── 7. Impact scorecard ───────────────────────────────────────────────
        scorecard = self._build_scorecard(components, total_impact)

        self.logger.log(
            agent_name=self.NAME,
            action="compute_total_financial_impact",
            input_data={
                "salary": salary,
                "portfolio_value": portfolio_value,
                "component_count": len(components),
            },
            output_data={
                "total_annual_impact_inr": total_impact,
                "cfp_roi_multiple": cfp_comparison["roi_multiple"],
            },
            formula="Total Impact = Tax Savings + Portfolio ER Saving + Retirement Value + Opportunity Value",
            data_source="All agent outputs aggregated",
        )

        return {
            "total_annual_impact_inr": round(total_impact, 2),
            "components":              components,
            "cost_of_inaction":        cost_of_inaction,
            "cfp_comparison":          cfp_comparison,
            "scorecard":               scorecard,
            "headline":                self._headline(total_impact, components),
            "impact_statement":        self._impact_statement(total_impact, components, salary),
        }

    # ─── Component calculators ─────────────────────────────────────────────────

    def _compute_tax_impact(self, tax: dict) -> dict:
        regime_saving    = tax.get("regime_saving", 0)
        deduction_saving = tax.get("total_additional_savings", 0)
        total            = regime_saving + deduction_saving

        detail_lines = []
        if regime_saving > 0:
            rec = tax.get("recommended_regime", "new")
            detail_lines.append(f"Switch to {rec} regime: save ₹{regime_saving:,.0f}/yr")
        for m in tax.get("missed_deductions", []):
            detail_lines.append(
                f"Claim Section {m['section']}: save ₹{m['potential_savings']:,.0f}/yr"
            )

        return {
            "category":        "Tax Optimisation",
            "icon":            "🧮",
            "annual_value_inr": round(total, 2),
            "one_time_value":   0,
            "confidence":       "high",
            "detail_lines":     detail_lines,
            "source_agent":     "TaxWizardAgent",
            "formula":          "Regime diff + Missed deduction savings at 30% slab",
        }

    def _compute_portfolio_impact(self, mf: dict, optimizer: dict | None, portfolio_value: float) -> dict:
        er_drag_current = mf.get("expense_ratio_drag", {}).get("total_annual_drag_inr", 0)
        er_saving_vs_index = mf.get("expense_ratio_drag", {}).get("potential_saving_vs_index", 0)
        optimizer_saving = 0
        detail_lines = []

        if er_saving_vs_index > 0:
            detail_lines.append(f"Consolidate to index funds: save ₹{er_saving_vs_index:,.0f}/yr in fees")

        if optimizer:
            opt_er = optimizer.get("optimized_er", {})
            optimizer_saving = opt_er.get("annual_saving_inr", 0)
            if optimizer_saving > 0:
                detail_lines.append(f"Overlap reduction saves ₹{optimizer_saving:,.0f}/yr")

            for action in optimizer.get("rebalancing_actions", [])[:2]:
                detail_lines.append(action.get("text", ""))

        # Long-term compounding effect (over 10 years, ~1% ER saving = 10% more corpus)
        total_er_saving = max(er_saving_vs_index, optimizer_saving)
        compounding_bonus = round(portfolio_value * 0.10 * (total_er_saving / max(portfolio_value * 0.01, 1)), 2) if portfolio_value else 0

        return {
            "category":         "Portfolio Optimisation",
            "icon":             "📊",
            "annual_value_inr":  round(total_er_saving, 2),
            "compounding_10yr":  round(compounding_bonus, 2),
            "confidence":        "high",
            "detail_lines":      detail_lines,
            "source_agent":      "MFPortfolioXRayAgent + PortfolioOptimizerAgent",
            "formula":           "ER saving = (current ER − 0.10%) × portfolio value",
        }

    def _compute_retirement_impact(self, fire: dict, health: dict, salary: float) -> dict:
        required_sip    = fire.get("required_monthly_sip", 0)
        current_age     = fire.get("current_age", 30)
        fire_age        = fire.get("fire_age", 60)
        retirement_age  = fire.get("retirement_age", 60)
        years_earlier   = max(0, retirement_age - fire_age)

        health_dims = health.get("dimensions", {})
        ret_score   = health_dims.get("retirement_readiness", {}).get("score", 50)

        # Value: each year of earlier retirement is worth ~₹2L in freedom/income
        retirement_value = years_earlier * RETIREMENT_YEAR_VALUE

        detail_lines = [
            f"FIRE achievable at age {fire_age} (target was {retirement_age})"
            if years_earlier > 0 else
            f"On track to retire at {retirement_age} — start SIP of ₹{required_sip:,.0f}/month",
            f"Retirement readiness score: {ret_score:.0f}/100",
        ]
        if ret_score < 60:
            detail_lines.append(f"Increase monthly SIP to ₹{required_sip:,.0f} to close corpus gap")

        return {
            "category":           "Retirement Planning",
            "icon":               "🔥",
            "annual_value_inr":    round(required_sip * 12 * 0.15, 2),  # 15% improvement in corpus via optimisation
            "years_earlier":       years_earlier,
            "retirement_freedom_value": retirement_value,
            "confidence":          "medium",
            "detail_lines":        detail_lines,
            "source_agent":        "FIREPlannerAgent",
            "formula":             "Retirement value = years earlier × ₹2L per year; SIP optimised for target corpus",
        }

    def _compute_opportunity_impact(self, radar: dict, portfolio_value: float) -> dict:
        opportunities = radar.get("opportunities", [])
        if not opportunities:
            return {
                "category": "Investment Opportunities",
                "icon": "🎯",
                "annual_value_inr": 0,
                "confidence": "low",
                "detail_lines": ["No strong signals detected at this time"],
                "source_agent": "OpportunityRadarAgent",
                "formula": "N/A",
            }

        top = opportunities[0]
        # Conservative estimate: top signal adds 2–3% alpha on suggested allocation
        suggested_alloc = top.get("suggested_allocation_inr", 0)
        alpha_est = suggested_alloc * 0.03   # 3% alpha on the suggested position

        detail_lines = [
            f"Top signal: {top['stock']} ({top['overall_signal']}, {top['confidence']*100:.0f}% confidence)",
        ]
        for s in top.get("top_signals", [])[:2]:
            detail_lines.append(f"  → {s.get('description', '')}")

        return {
            "category":         "Market Opportunities",
            "icon":             "🎯",
            "annual_value_inr":  round(alpha_est, 2),
            "signals_found":     len(opportunities),
            "confidence":        "medium",
            "detail_lines":      detail_lines,
            "source_agent":      "OpportunityRadarAgent",
            "formula":           "Opportunity value = suggested allocation × 3% estimated alpha",
        }

    def _cost_of_inaction(self, tax, mf, fire) -> dict:
        """What does the user lose every year they don't act?"""
        tax_loss    = tax.get("total_additional_savings", 0) + tax.get("regime_saving", 0)
        er_loss     = mf.get("expense_ratio_drag", {}).get("potential_saving_vs_index", 0)
        sip_gap     = fire.get("required_monthly_sip", 0) * 12 * 0.10  # 10% corpus shortfall
        total_loss  = tax_loss + er_loss + sip_gap

        return {
            "annual_loss_inr": round(total_loss, 2),
            "tax_loss":        round(tax_loss, 2),
            "er_loss":         round(er_loss, 2),
            "retirement_loss": round(sip_gap, 2),
            "message": (
                f"Every year you delay these optimisations costs you ≈ ₹{total_loss:,.0f} — "
                f"₹{tax_loss:,.0f} in taxes, ₹{er_loss:,.0f} in fund fees, "
                f"₹{sip_gap:,.0f} in retirement corpus shortfall."
            ),
        }

    def _build_scorecard(self, components: list, total: float) -> list:
        """Build a ranked scorecard of impact categories."""
        scored = sorted(components, key=lambda c: c["annual_value_inr"], reverse=True)
        return [
            {
                "rank":       i + 1,
                "category":   c["category"],
                "icon":       c["icon"],
                "value":      c["annual_value_inr"],
                "confidence": c["confidence"],
                "share_pct":  round(c["annual_value_inr"] / max(total, 1) * 100, 1),
            }
            for i, c in enumerate(scored)
        ]

    def _headline(self, total: float, components: list) -> str:
        top = max(components, key=lambda c: c["annual_value_inr"], default={})
        return (
            f"Total estimated annual value: ₹{total:,.0f} | "
            f"Biggest opportunity: {top.get('category', 'N/A')} (₹{top.get('annual_value_inr', 0):,.0f})"
        )

    def _impact_statement(self, total: float, components: list, salary: float) -> str:
        pct_of_salary = round(total / max(salary, 1) * 100, 1) if salary else 0
        lines = [
            f"AI Money Mentor identified ₹{total:,.0f} in annual financial value for you.",
            f"That is {pct_of_salary:.1f}% of your annual income — at zero advisor cost.",
            "",
        ]
        for c in sorted(components, key=lambda x: x["annual_value_inr"], reverse=True):
            if c["annual_value_inr"] > 0:
                lines.append(f"{c['icon']} {c['category']}: ₹{c['annual_value_inr']:,.0f}/yr")
        lines.append("")
        lines.append(
            f"A traditional CFP charges ₹{TRADITIONAL_CFP_COST_PER_YEAR:,}/yr for similar analysis. "
            f"This system costs ₹0."
        )
        return "\n".join(lines)
