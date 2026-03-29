"""
tax_wizard.py
Tax Wizard Agent — compares Old vs New regime, identifies missed deductions,
and quantifies tax savings opportunities.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools.finance_tools import (
    calculate_tax_old_regime,
    calculate_tax_new_regime,
    identify_missed_deductions,
)
from audit.audit_logger import get_logger


class TaxWizardAgent:
    """
    Agent 1: Tax Wizard
    Inputs  : salary, deductions (dict), tax_paid
    Outputs : old_regime_tax, new_regime_tax, missed_deductions, tax_savings_opportunity
    """

    NAME = "TaxWizardAgent"

    def __init__(self, llm_client=None):
        self.llm = llm_client
        self.logger = get_logger()

    def run(self, salary: float, deductions: dict, tax_paid: float) -> dict:
        """Execute full tax analysis."""

        # ── 1. Old regime tax ─────────────────────────────────────────────────
        old = calculate_tax_old_regime(salary, deductions)
        self.logger.log(
            agent_name=self.NAME,
            action="calculate_tax_old_regime",
            input_data={"salary": salary, "deductions": deductions},
            output_data=old,
            formula="Taxable Income = Salary – Deductions; Tax per slab rates; +4% cess",
            data_source="Form-16 / User input",
        )

        # ── 2. New regime tax ─────────────────────────────────────────────────
        new = calculate_tax_new_regime(salary)
        self.logger.log(
            agent_name=self.NAME,
            action="calculate_tax_new_regime",
            input_data={"salary": salary},
            output_data=new,
            formula="New Regime slabs (FY 2024-25); ₹75k std deduction; 87A rebate ≤₹7L",
            data_source="Income Tax Act / Budget 2024",
        )

        # ── 3. Best regime recommendation ────────────────────────────────────
        if old["total_tax"] < new["total_tax"]:
            recommended_regime = "old"
            regime_saving = new["total_tax"] - old["total_tax"]
            regime_note = (
                f"Old regime saves ₹{regime_saving:,.0f} vs new regime "
                f"(because your deductions of ₹{old['total_deductions']:,.0f} exceed the ₹75,000 "
                f"standard deduction benefit)."
            )
        else:
            recommended_regime = "new"
            regime_saving = old["total_tax"] - new["total_tax"]
            regime_note = (
                f"New regime saves ₹{regime_saving:,.0f} vs old regime "
                f"(simpler — no need to track deductions)."
            )

        # ── 4. Missed deductions ──────────────────────────────────────────────
        missed = identify_missed_deductions(deductions, salary)
        total_missed_savings = sum(m["potential_savings"] for m in missed)

        self.logger.log(
            agent_name=self.NAME,
            action="identify_missed_deductions",
            input_data={"deductions": deductions, "salary": salary},
            output_data=missed,
            formula="Potential saving = (Max allowed – Claimed) × 30% slab rate",
            data_source="Income Tax Act Sections 80C/80D/80CCD(2)/HRA",
        )

        # ── 5. Overpayment / underpayment check ──────────────────────────────
        optimal_tax = min(old["total_tax"], new["total_tax"])
        overpaid = tax_paid - optimal_tax

        result = {
            "old_regime": old,
            "new_regime": new,
            "recommended_regime": recommended_regime,
            "regime_saving": round(regime_saving, 2),
            "regime_note": regime_note,
            "missed_deductions": missed,
            "total_additional_savings": round(total_missed_savings, 2),
            "tax_paid": tax_paid,
            "optimal_tax": round(optimal_tax, 2),
            "overpaid_amount": round(overpaid, 2),
            "headline": (
                f"You could save ₹{total_missed_savings + regime_saving:,.0f} in taxes "
                f"by optimising deductions and choosing the right regime."
            ),
        }

        self.logger.log(
            agent_name=self.NAME,
            action="final_tax_summary",
            input_data={"salary": salary, "tax_paid": tax_paid},
            output_data={
                "recommended_regime": recommended_regime,
                "total_savings_opportunity": result["total_additional_savings"],
                "regime_saving": regime_saving,
            },
            formula="Total savings = Regime difference + Missed deduction savings",
            data_source="Computed from Form-16 data",
        )

        return result
