"""
master_agent.py
Master Orchestrator — coordinates all agents, manages state, and produces final report.
Uses a LangGraph-compatible state machine pattern.
"""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from typing import TypedDict, Optional, Any

from parsers.form16_parser import parse_form16
from parsers.cams_parser import parse_cams
from agents.tax_wizard import TaxWizardAgent
from agents.mf_xray import MFPortfolioXRayAgent
from agents.fire_planner import FIREPlannerAgent
from agents.money_health import MoneyHealthScoreAgent
from agents.life_event_ai import LifeEventAIAgent
from agents.opportunity_radar import OpportunityRadarAgent
from agents.portfolio_optimizer import PortfolioOptimizerAgent
from agents.market_intelligence import MarketIntelligenceAgent
from agents.impact_analyzer import FinancialImpactAnalyzer
from audit.audit_logger import get_logger, reset_logger


# ─── State definition ──────────────────────────────────────────────────────────

class AnalysisState(TypedDict, total=False):
    # Inputs
    form16_bytes: Optional[bytes]
    cams_bytes: Optional[bytes]
    age: int
    salary: float
    monthly_expenses: float
    emergency_fund: float
    has_health_insurance: bool
    has_life_insurance: bool
    total_debt_emi: float
    risk_profile: str
    retirement_age: int
    goals: list
    life_event: Optional[dict]

    # Parsed data
    form16_data: Optional[dict]
    cams_data: Optional[dict]

    # Agent results
    tax_result: Optional[dict]
    mf_result: Optional[dict]
    fire_result: Optional[dict]
    health_result: Optional[dict]
    life_event_result: Optional[dict]

    # Advanced agent results
    radar_result: Optional[dict]
    optimizer_result: Optional[dict]
    intelligence_result: Optional[dict]
    impact_result: Optional[dict]

    # Final
    report: Optional[dict]
    errors: list
    status: str


class MasterOrchestratorAgent:
    """
    Orchestrates the full analysis pipeline:
    parse → tax → mf_xray → fire → health → life_event → report
    """

    def __init__(self, anthropic_api_key: str = ""):
        self.logger = get_logger()
        self.api_key = anthropic_api_key or os.environ.get("ANTHROPIC_API_KEY", "")

    def run(self, state: AnalysisState) -> dict:
        """Execute the full analysis pipeline and return a complete report."""

        reset_logger()
        state["errors"] = []
        state["status"] = "running"

        # ── Stage 1: Parse documents ──────────────────────────────────────────
        state = self._parse_documents(state)

        # ── Stage 2: Run agents ───────────────────────────────────────────────
        state = self._run_tax_wizard(state)
        state = self._run_mf_xray(state)
        state = self._run_fire_planner(state)
        state = self._run_money_health(state)

        if state.get("life_event"):
            state = self._run_life_event_ai(state)

        # ── Stage 3: Advanced agents ──────────────────────────────────────────
        state = self._run_opportunity_radar(state)
        state = self._run_portfolio_optimizer(state)
        state = self._run_market_intelligence(state)
        state = self._run_impact_analyzer(state)

        # ── Stage 4: Compile report ───────────────────────────────────────────
        state = self._compile_report(state)
        state["status"] = "complete"

        return state

    # ─── Stage implementations ─────────────────────────────────────────────────

    def _parse_documents(self, state: AnalysisState) -> AnalysisState:
        self.logger.log(
            agent_name="Orchestrator",
            action="parse_documents",
            input_data={"form16_provided": state.get("form16_bytes") is not None,
                        "cams_provided": state.get("cams_bytes") is not None},
            output_data={"status": "starting"},
            formula="PDF text extraction via pdfplumber",
            data_source="User uploads",
        )

        # Form-16
        if state.get("form16_bytes"):
            state["form16_data"] = parse_form16(file_bytes=state["form16_bytes"])
        else:
            state["form16_data"] = parse_form16()  # demo data

        # Override salary from user input if provided
        if state.get("salary") and state["salary"] > 0:
            state["form16_data"]["salary"] = state["salary"]

        # CAMS
        if state.get("cams_bytes"):
            state["cams_data"] = parse_cams(file_bytes=state["cams_bytes"])
        else:
            state["cams_data"] = parse_cams()  # demo data

        return state

    def _run_tax_wizard(self, state: AnalysisState) -> AnalysisState:
        try:
            agent = TaxWizardAgent()
            form16 = state.get("form16_data", {})
            state["tax_result"] = agent.run(
                salary=form16.get("salary", state.get("salary", 600_000)),
                deductions=form16.get("deductions", {}),
                tax_paid=form16.get("tax_paid", 0),
            )
        except Exception as e:
            state["errors"].append(f"TaxWizard error: {e}")
            state["tax_result"] = {"error": str(e)}
        return state

    def _run_mf_xray(self, state: AnalysisState) -> AnalysisState:
        try:
            agent = MFPortfolioXRayAgent()
            holdings = state.get("cams_data", {}).get("holdings", [])
            state["mf_result"] = agent.run(holdings)
        except Exception as e:
            state["errors"].append(f"MF XRay error: {e}")
            state["mf_result"] = {"error": str(e)}
        return state

    def _run_fire_planner(self, state: AnalysisState) -> AnalysisState:
        try:
            agent = FIREPlannerAgent()
            form16 = state.get("form16_data", {})
            salary = form16.get("salary", state.get("salary", 600_000))
            state["fire_result"] = agent.run(
                age=state.get("age", 30),
                income=salary,
                monthly_expenses=state.get("monthly_expenses", salary / 12 * 0.60),
                retirement_age=state.get("retirement_age", 60),
                risk_profile=state.get("risk_profile", "moderate"),
                goals=state.get("goals", []),
            )
        except Exception as e:
            state["errors"].append(f"FIRE Planner error: {e}")
            state["fire_result"] = {"error": str(e)}
        return state

    def _run_money_health(self, state: AnalysisState) -> AnalysisState:
        try:
            agent = MoneyHealthScoreAgent()
            form16 = state.get("form16_data", {})
            salary = form16.get("salary", state.get("salary", 600_000))
            monthly_expenses = state.get("monthly_expenses", salary / 12 * 0.60)

            mf_result = state.get("mf_result", {})
            portfolio_value = mf_result.get("portfolio_value", 0)
            diversification_score = mf_result.get("diversification", {}).get("diversification_score", 50)

            tax_result = state.get("tax_result", {})
            old_tax = tax_result.get("old_regime", {}).get("total_tax", 1)
            optimal_tax = tax_result.get("optimal_tax", old_tax)
            tax_eff = round((1 - optimal_tax / max(old_tax, 1)) * 100, 1) if old_tax else 50

            fire_result = state.get("fire_result", {})
            target_corpus = fire_result.get("target_corpus", 1)
            corpus_gap_pct = round(max(0, (target_corpus - portfolio_value) / max(target_corpus, 1) * 100), 1)

            state["health_result"] = agent.run(
                salary=salary,
                monthly_expenses=monthly_expenses,
                emergency_fund=state.get("emergency_fund", monthly_expenses * 3),
                has_health_insurance=state.get("has_health_insurance", False),
                has_life_insurance=state.get("has_life_insurance", False),
                total_debt_emi=state.get("total_debt_emi", 0),
                portfolio_value=portfolio_value,
                diversification_score=diversification_score,
                tax_efficiency_pct=tax_eff,
                retirement_corpus_gap_pct=corpus_gap_pct,
            )
        except Exception as e:
            state["errors"].append(f"Money Health error: {e}")
            state["health_result"] = {"error": str(e)}
        return state

    def _run_life_event_ai(self, state: AnalysisState) -> AnalysisState:
        try:
            agent = LifeEventAIAgent(api_key=self.api_key)
            event = state["life_event"]
            form16 = state.get("form16_data", {})
            salary = form16.get("salary", state.get("salary", 600_000))
            user_profile = {
                "age": state.get("age", 30),
                "income": salary,
                "risk_profile": state.get("risk_profile", "moderate"),
                "portfolio_value": state.get("mf_result", {}).get("portfolio_value", 0),
                "monthly_expenses": state.get("monthly_expenses", salary / 12 * 0.60),
            }
            state["life_event_result"] = agent.run(
                event_type=event.get("type", "custom"),
                user_profile=user_profile,
                event_params=event.get("params", {}),
                custom_query=event.get("query", ""),
            )
        except Exception as e:
            state["errors"].append(f"Life Event AI error: {e}")
            state["life_event_result"] = {"error": str(e)}
        return state

    def _run_opportunity_radar(self, state: AnalysisState) -> AnalysisState:
        try:
            agent = OpportunityRadarAgent()
            holdings = state.get("cams_data", {}).get("holdings", [])
            portfolio_value = state.get("mf_result", {}).get("portfolio_value", 0)
            state["radar_result"] = agent.run(
                risk_profile=state.get("risk_profile", "moderate"),
                portfolio_value=portfolio_value,
                existing_holdings=[h["fund_name"] for h in holdings],
            )
        except Exception as e:
            state["errors"].append(f"Opportunity Radar error: {e}")
            state["radar_result"] = {"error": str(e)}
        return state

    def _run_portfolio_optimizer(self, state: AnalysisState) -> AnalysisState:
        try:
            agent = PortfolioOptimizerAgent()
            holdings = state.get("cams_data", {}).get("holdings", [])
            portfolio_value = state.get("mf_result", {}).get("portfolio_value", 0)
            state["optimizer_result"] = agent.run(
                holdings=holdings,
                risk_profile=state.get("risk_profile", "moderate"),
                portfolio_value=portfolio_value,
            )
        except Exception as e:
            state["errors"].append(f"Portfolio Optimizer error: {e}")
            state["optimizer_result"] = {"error": str(e)}
        return state

    def _run_market_intelligence(self, state: AnalysisState) -> AnalysisState:
        try:
            agent = MarketIntelligenceAgent(api_key=self.api_key)
            holdings = state.get("cams_data", {}).get("holdings", [])
            portfolio_value = state.get("mf_result", {}).get("portfolio_value", 0)
            state["intelligence_result"] = agent.run(
                holdings=holdings,
                portfolio_value=portfolio_value,
            )
        except Exception as e:
            state["errors"].append(f"Market Intelligence error: {e}")
            state["intelligence_result"] = {"error": str(e)}
        return state

    def _run_impact_analyzer(self, state: AnalysisState) -> AnalysisState:
        try:
            agent = FinancialImpactAnalyzer()
            form16 = state.get("form16_data", {})
            salary = form16.get("salary", state.get("salary", 0))
            state["impact_result"] = agent.run(
                tax_result=state.get("tax_result", {}),
                mf_result=state.get("mf_result", {}),
                fire_result=state.get("fire_result", {}),
                health_result=state.get("health_result", {}),
                optimizer_result=state.get("optimizer_result"),
                radar_result=state.get("radar_result"),
                portfolio_value=state.get("mf_result", {}).get("portfolio_value", 0),
                salary=salary,
            )
        except Exception as e:
            state["errors"].append(f"Impact Analyzer error: {e}")
            state["impact_result"] = {"error": str(e)}
        return state

    def _compile_report(self, state: AnalysisState) -> AnalysisState:
        """Merge all agent outputs into a unified financial report."""
        form16 = state.get("form16_data", {})
        salary = form16.get("salary", state.get("salary", 0))

        report = {
            "summary": {
                "salary": salary,
                "portfolio_value": state.get("mf_result", {}).get("portfolio_value", 0),
                "health_score": state.get("health_result", {}).get("overall_score", 0),
                "health_grade": state.get("health_result", {}).get("grade", "N/A"),
                "total_impact_inr": state.get("impact_result", {}).get("total_annual_impact_inr", 0),
            },
            "tax_insights": state.get("tax_result", {}),
            "portfolio_xray": state.get("mf_result", {}),
            "fire_plan": state.get("fire_result", {}),
            "money_health": state.get("health_result", {}),
            "life_event_advice": state.get("life_event_result"),
            "opportunity_radar": state.get("radar_result", {}),
            "portfolio_optimizer": state.get("optimizer_result", {}),
            "market_intelligence": state.get("intelligence_result", {}),
            "financial_impact": state.get("impact_result", {}),
            "audit_trail": self.logger.get_all(),
            "errors": state.get("errors", []),
        }

        state["report"] = report
        return state
