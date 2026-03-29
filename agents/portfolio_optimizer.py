"""
portfolio_optimizer.py
Portfolio Optimizer Agent — detects inefficiencies and generates
a concrete rebalancing strategy with buy/sell actions.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools.overlap_analysis import analyse_overlap, estimate_expense_ratio_drag, _infer_category
from audit.audit_logger import get_logger


# ─── Target allocations by risk profile ───────────────────────────────────────
TARGET_ALLOCATION = {
    "conservative": {
        "large cap":  35, "mid cap": 10, "small cap":  5,
        "debt":       35, "gold":    10, "international": 5,
    },
    "moderate": {
        "large cap":  40, "mid cap": 20, "small cap": 10,
        "debt":       20, "gold":     5, "international": 5,
    },
    "aggressive": {
        "large cap":  35, "mid cap": 25, "small cap": 20,
        "debt":        5, "gold":     5, "international": 10, "elss": 5,
    },
}

# Category → broad asset class mapping
CAT_TO_CLASS = {
    "large cap":    "large cap",
    "mid cap":      "mid cap",
    "small cap":    "small cap",
    "flexi cap":    "large cap",   # treated as large cap proxy
    "elss":         "elss",
    "index fund":   "large cap",
    "debt":         "debt",
    "gold":         "gold",
    "international":"international",
}

# Sensible fund recommendations (non-specific category suggestions)
FUND_SUGGESTIONS = {
    "large cap":    "A Nifty 50 index fund (direct plan, ~0.10% TER)",
    "mid cap":      "A diversified mid-cap active fund (direct plan)",
    "small cap":    "A well-rated small-cap fund (direct plan, staggered entry)",
    "debt":         "A short-duration debt fund or liquid fund (for stability)",
    "gold":         "A Gold ETF or Sovereign Gold Bond (SGB)",
    "international":"A fund-of-funds tracking NASDAQ 100 or global diversified index",
    "elss":         "An ELSS (tax-saving) fund to max Section 80C",
}


class PortfolioOptimizerAgent:
    """
    Agent 7: Portfolio Optimizer
    Inputs : holdings (from CAMS), risk_profile, portfolio_value
    Outputs: current_allocation, target_allocation, rebalancing_actions,
             estimated_savings, optimized_er
    """

    NAME = "PortfolioOptimizerAgent"

    def __init__(self):
        self.logger = get_logger()

    def run(self, holdings: list, risk_profile: str = "moderate",
            portfolio_value: float = 0) -> dict:
        """Run full portfolio optimization analysis."""

        if not holdings:
            return {"error": "No holdings provided for optimization."}

        portfolio_value = portfolio_value or sum(h.get("current_value", 0) for h in holdings)
        target = TARGET_ALLOCATION.get(risk_profile.lower(), TARGET_ALLOCATION["moderate"])

        # ── 1. Current allocation by broad asset class ────────────────────────
        current_alloc = self._compute_current_allocation(holdings, portfolio_value)

        self.logger.log(
            agent_name=self.NAME,
            action="compute_current_allocation",
            input_data={"fund_count": len(holdings), "portfolio_value": portfolio_value},
            output_data=current_alloc,
            formula="weight = fund_value / total_value × 100; class = inferred from fund name",
            data_source="CAMS holdings",
        )

        # ── 2. Gap analysis ───────────────────────────────────────────────────
        gaps = self._compute_gaps(current_alloc, target, portfolio_value)

        # ── 3. Rebalancing actions ────────────────────────────────────────────
        actions = self._generate_rebalancing_actions(gaps, holdings, portfolio_value)

        # ── 4. Overlap and ER analysis ────────────────────────────────────────
        overlap   = analyse_overlap(holdings)
        er_result = estimate_expense_ratio_drag(holdings)

        # Compute optimized ER if overlap funds are consolidated
        optimized_er = self._estimate_optimized_er(holdings, overlap, er_result)

        # ── 5. Risk concentration check ───────────────────────────────────────
        concentration_warnings = self._check_concentration(current_alloc, target)

        self.logger.log(
            agent_name=self.NAME,
            action="generate_rebalancing_plan",
            input_data={"risk_profile": risk_profile, "gap_count": len(gaps)},
            output_data={
                "actions": len(actions),
                "annual_er_saving": er_result.get("potential_saving_vs_index", 0),
            },
            formula="Gap = target% − current%; Action = SELL if over-weight, BUY if under-weight",
            data_source="CAMS holdings + target allocation model",
        )

        result = {
            "current_allocation":    current_alloc,
            "target_allocation":     target,
            "gaps":                  gaps,
            "rebalancing_actions":   actions,
            "overlap_analysis":      overlap,
            "expense_ratio":         er_result,
            "optimized_er":          optimized_er,
            "concentration_warnings":concentration_warnings,
            "headline":              self._headline(actions, er_result, concentration_warnings),
        }

        return result

    # ─── Internal helpers ──────────────────────────────────────────────────────

    def _compute_current_allocation(self, holdings, total) -> dict:
        """Map holdings to broad asset classes and compute weights."""
        class_values: dict[str, float] = {}
        for h in holdings:
            cat   = _infer_category(h["fund_name"])
            cls   = CAT_TO_CLASS.get(cat, "large cap")
            val   = h.get("current_value", 0)
            class_values[cls] = class_values.get(cls, 0) + val

        return {
            cls: {
                "value":  round(val, 2),
                "weight": round(val / total * 100, 1) if total else 0,
            }
            for cls, val in class_values.items()
        }

    def _compute_gaps(self, current: dict, target: dict, total: float) -> list:
        """Compute over/under-weight gaps for each asset class."""
        all_classes = set(list(current.keys()) + list(target.keys()))
        gaps = []
        for cls in sorted(all_classes):
            curr_pct   = current.get(cls, {}).get("weight", 0)
            target_pct = target.get(cls, 0)
            gap_pct    = target_pct - curr_pct
            gap_inr    = round(total * gap_pct / 100, 0)
            if abs(gap_pct) >= 2:   # only surface meaningful gaps
                gaps.append({
                    "asset_class":  cls,
                    "current_pct":  curr_pct,
                    "target_pct":   target_pct,
                    "gap_pct":      round(gap_pct, 1),
                    "gap_inr":      gap_inr,
                    "status":       "OVERWEIGHT" if gap_pct < 0 else "UNDERWEIGHT",
                })
        return sorted(gaps, key=lambda x: abs(x["gap_pct"]), reverse=True)

    def _generate_rebalancing_actions(self, gaps, holdings, total) -> list:
        """Convert gaps into concrete buy/sell instructions."""
        actions = []
        for gap in gaps:
            cls = gap["asset_class"]
            if gap["status"] == "OVERWEIGHT":
                # Find which fund to reduce
                fund_to_reduce = self._find_fund_for_class(holdings, cls)
                action_text = (
                    f"REDUCE {cls.upper()} exposure by {abs(gap['gap_pct']):.0f}% "
                    f"(₹{abs(gap['gap_inr']):,.0f})"
                )
                detail = (
                    f"Sell a portion of '{fund_to_reduce}' — you are {abs(gap['gap_pct']):.0f}% "
                    f"overweight in {cls} vs your {gap['target_pct']}% target."
                    if fund_to_reduce else
                    f"You are overweight {cls} — trim the largest fund in this category."
                )
                actions.append({
                    "action":      "SELL",
                    "asset_class": cls,
                    "fund":        fund_to_reduce or "(largest fund in this class)",
                    "amount_inr":  abs(gap["gap_inr"]),
                    "amount_pct":  abs(gap["gap_pct"]),
                    "text":        action_text,
                    "detail":      detail,
                    "suggestion":  None,
                })
            else:
                suggestion = FUND_SUGGESTIONS.get(cls, f"A diversified {cls} fund")
                action_text = (
                    f"ADD {cls.upper()} exposure by {gap['gap_pct']:.0f}% "
                    f"(₹{gap['gap_inr']:,.0f})"
                )
                detail = (
                    f"You are underweight {cls} by {gap['gap_pct']:.0f}% vs your "
                    f"{gap['target_pct']}% target. Start a SIP or lump sum."
                )
                actions.append({
                    "action":      "BUY",
                    "asset_class": cls,
                    "fund":        None,
                    "amount_inr":  gap["gap_inr"],
                    "amount_pct":  gap["gap_pct"],
                    "text":        action_text,
                    "detail":      detail,
                    "suggestion":  suggestion,
                })
        return actions

    def _find_fund_for_class(self, holdings, asset_class) -> str | None:
        """Find the largest fund belonging to an asset class."""
        class_map = {v: k for k, v in CAT_TO_CLASS.items()}
        target_cats = [k for k, v in CAT_TO_CLASS.items() if v == asset_class]
        matching = [
            h for h in holdings
            if _infer_category(h["fund_name"]) in target_cats
        ]
        if not matching:
            return None
        return max(matching, key=lambda h: h.get("current_value", 0))["fund_name"]

    def _estimate_optimized_er(self, holdings, overlap, er_result) -> dict:
        """Estimate ER after consolidating overlapping funds into index funds."""
        high_overlap = overlap.get("high_overlap_pairs", [])
        funds_to_replace = set()
        for pair in high_overlap:
            # Replace the higher-ER fund with an index fund
            funds_to_replace.add(pair["fund_b"])

        total_value    = sum(h.get("current_value", 0) for h in holdings)
        overlap_value  = sum(
            h.get("current_value", 0) for h in holdings
            if h["fund_name"] in funds_to_replace
        )
        remaining_er   = er_result.get("weighted_average_er", 1.0)
        # Assume replaced funds get 0.10% ER (index fund)
        saving_pct     = (remaining_er - 0.10) * (overlap_value / max(total_value, 1))
        annual_saving  = total_value * saving_pct / 100

        return {
            "funds_to_consolidate": list(funds_to_replace),
            "current_weighted_er":  er_result.get("weighted_average_er", 0),
            "optimized_weighted_er": round(remaining_er - saving_pct, 3),
            "annual_saving_inr":    round(annual_saving, 2),
            "note": (
                f"Consolidating {len(funds_to_replace)} overlapping fund(s) into index funds "
                f"could save ₹{annual_saving:,.0f}/yr in fees."
                if funds_to_replace else
                "Portfolio already well-optimised for expense ratios."
            ),
        }

    def _check_concentration(self, current: dict, target: dict) -> list:
        warnings = []
        for cls, data in current.items():
            w = data.get("weight", 0)
            t = target.get(cls, 0)
            if w > 60:
                warnings.append({
                    "type":    "HIGH_CONCENTRATION",
                    "class":   cls,
                    "current": w,
                    "message": f"⚠️ {w:.0f}% in {cls} — highly concentrated. Target is {t}%.",
                })
            elif w > t + 15:
                warnings.append({
                    "type":    "OVERWEIGHT",
                    "class":   cls,
                    "current": w,
                    "message": f"⚠️ {w:.0f}% in {cls} vs target {t}% — consider trimming.",
                })
        return warnings

    def _headline(self, actions, er_result, warnings) -> str:
        sells = [a for a in actions if a["action"] == "SELL"]
        buys  = [a for a in actions if a["action"] == "BUY"]
        parts = []
        if sells:
            parts.append(f"Reduce {len(sells)} overweight position(s)")
        if buys:
            parts.append(f"Add {len(buys)} underweight class(es)")
        saving = er_result.get("potential_saving_vs_index", 0)
        if saving > 0:
            parts.append(f"save ₹{saving:,.0f}/yr in fees")
        return " · ".join(parts) if parts else "Portfolio is well-balanced for your risk profile."
