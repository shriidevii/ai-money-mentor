"""
workflow_graph.py
LangGraph StateGraph definition for the AI Money Mentor pipeline.
Each node corresponds to one stage of the analysis.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from typing import TypedDict, Optional, Any

try:
    from langgraph.graph import StateGraph, END
    LANGGRAPH_AVAILABLE = True
except ImportError:
    LANGGRAPH_AVAILABLE = False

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
from audit.audit_logger import get_logger


# ─── Shared state ──────────────────────────────────────────────────────────────

class WorkflowState(TypedDict, total=False):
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
    api_key: str

    # Intermediate
    form16_data: Optional[dict]
    cams_data: Optional[dict]
    tax_result: Optional[dict]
    mf_result: Optional[dict]
    fire_result: Optional[dict]
    health_result: Optional[dict]
    life_event_result: Optional[dict]

    # Output
    report: Optional[dict]
    errors: list
    status: str


# ─── Node functions ────────────────────────────────────────────────────────────

def node_parse_documents(state: WorkflowState) -> WorkflowState:
    """Parse Form-16 and CAMS PDFs."""
    errors = state.get("errors", [])
    try:
        if state.get("form16_bytes"):
            state["form16_data"] = parse_form16(file_bytes=state["form16_bytes"])
        else:
            state["form16_data"] = parse_form16()

        if state.get("salary") and state["salary"] > 0:
            state["form16_data"]["salary"] = state["salary"]

        if state.get("cams_bytes"):
            state["cams_data"] = parse_cams(file_bytes=state["cams_bytes"])
        else:
            state["cams_data"] = parse_cams()
    except Exception as e:
        errors.append(f"Parser error: {e}")
    state["errors"] = errors
    return state


def node_tax_wizard(state: WorkflowState) -> WorkflowState:
    """Run Tax Wizard Agent."""
    errors = state.get("errors", [])
    try:
        agent = TaxWizardAgent()
        form16 = state.get("form16_data", {})
        state["tax_result"] = agent.run(
            salary=form16.get("salary", state.get("salary", 600_000)),
            deductions=form16.get("deductions", {}),
            tax_paid=form16.get("tax_paid", 0),
        )
    except Exception as e:
        errors.append(f"TaxWizard: {e}")
        state["tax_result"] = {"error": str(e)}
    state["errors"] = errors
    return state


def node_mf_xray(state: WorkflowState) -> WorkflowState:
    """Run MF Portfolio X-Ray Agent."""
    errors = state.get("errors", [])
    try:
        agent = MFPortfolioXRayAgent()
        holdings = state.get("cams_data", {}).get("holdings", [])
        state["mf_result"] = agent.run(holdings)
    except Exception as e:
        errors.append(f"MF XRay: {e}")
        state["mf_result"] = {"error": str(e)}
    state["errors"] = errors
    return state


def node_fire_planner(state: WorkflowState) -> WorkflowState:
    """Run FIRE Planner Agent."""
    errors = state.get("errors", [])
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
        errors.append(f"FIRE Planner: {e}")
        state["fire_result"] = {"error": str(e)}
    state["errors"] = errors
    return state


def node_money_health(state: WorkflowState) -> WorkflowState:
    """Run Money Health Score Agent."""
    errors = state.get("errors", [])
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
        errors.append(f"Money Health: {e}")
        state["health_result"] = {"error": str(e)}
    state["errors"] = errors
    return state


def node_life_event(state: WorkflowState) -> WorkflowState:
    """Run Life Event AI Agent (only if a life event is specified)."""
    if not state.get("life_event"):
        return state
    errors = state.get("errors", [])
    try:
        agent = LifeEventAIAgent(api_key=state.get("api_key", ""))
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
        errors.append(f"Life Event AI: {e}")
        state["life_event_result"] = {"error": str(e)}
    state["errors"] = errors
    return state


def node_opportunity_radar(state: WorkflowState) -> WorkflowState:
    """Run Opportunity Radar Agent."""
    errors = state.get("errors", [])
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
        errors.append(f"Opportunity Radar: {e}")
        state["radar_result"] = {"error": str(e)}
    state["errors"] = errors
    return state


def node_portfolio_optimizer(state: WorkflowState) -> WorkflowState:
    """Run Portfolio Optimizer Agent."""
    errors = state.get("errors", [])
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
        errors.append(f"Portfolio Optimizer: {e}")
        state["optimizer_result"] = {"error": str(e)}
    state["errors"] = errors
    return state


def node_market_intelligence(state: WorkflowState) -> WorkflowState:
    """Run Market Intelligence Agent."""
    errors = state.get("errors", [])
    try:
        agent = MarketIntelligenceAgent(api_key=state.get("api_key", ""))
        holdings = state.get("cams_data", {}).get("holdings", [])
        portfolio_value = state.get("mf_result", {}).get("portfolio_value", 0)
        state["intelligence_result"] = agent.run(
            holdings=holdings,
            portfolio_value=portfolio_value,
        )
    except Exception as e:
        errors.append(f"Market Intelligence: {e}")
        state["intelligence_result"] = {"error": str(e)}
    state["errors"] = errors
    return state


def node_impact_analyzer(state: WorkflowState) -> WorkflowState:
    """Run Financial Impact Analyzer."""
    errors = state.get("errors", [])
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
        errors.append(f"Impact Analyzer: {e}")
        state["impact_result"] = {"error": str(e)}
    state["errors"] = errors
    return state


def node_compile_report(state: WorkflowState) -> WorkflowState:
    """Merge all agent outputs into the final report."""
    form16 = state.get("form16_data", {})
    salary = form16.get("salary", state.get("salary", 0))
    logger = get_logger()

    report = {
        "summary": {
            "salary": salary,
            "portfolio_value":   state.get("mf_result", {}).get("portfolio_value", 0),
            "health_score":      state.get("health_result", {}).get("overall_score", 0),
            "health_grade":      state.get("health_result", {}).get("grade", "N/A"),
            "total_impact_inr":  state.get("impact_result", {}).get("total_annual_impact_inr", 0),
        },
        "tax_insights":        state.get("tax_result", {}),
        "portfolio_xray":      state.get("mf_result", {}),
        "fire_plan":           state.get("fire_result", {}),
        "money_health":        state.get("health_result", {}),
        "life_event_advice":   state.get("life_event_result"),
        "opportunity_radar":   state.get("radar_result", {}),
        "portfolio_optimizer": state.get("optimizer_result", {}),
        "market_intelligence": state.get("intelligence_result", {}),
        "financial_impact":    state.get("impact_result", {}),
        "audit_trail":         logger.get_all(),
        "errors":              state.get("errors", []),
    }
    state["report"] = report
    state["status"] = "complete"
    return state


def _has_life_event(state: WorkflowState) -> str:
    """Conditional edge: route to life_event node only if an event is specified."""
    return "life_event" if state.get("life_event") else "opportunity_radar"


# ─── Graph builder ─────────────────────────────────────────────────────────────

def build_workflow():
    """
    Build and compile the LangGraph StateGraph.
    Falls back gracefully if LangGraph is not installed.
    """
    if not LANGGRAPH_AVAILABLE:
        # Return a simple sequential runner as fallback
        class FallbackWorkflow:
            def invoke(self, state):
                for fn in [
                    node_parse_documents,
                    node_tax_wizard,
                    node_mf_xray,
                    node_fire_planner,
                    node_money_health,
                    node_life_event,
                    node_opportunity_radar,
                    node_portfolio_optimizer,
                    node_market_intelligence,
                    node_impact_analyzer,
                    node_compile_report,
                ]:
                    state = fn(state)
                return state
        return FallbackWorkflow()

    graph = StateGraph(WorkflowState)

    # Add nodes
    graph.add_node("parse_documents",     node_parse_documents)
    graph.add_node("tax_wizard",          node_tax_wizard)
    graph.add_node("mf_xray",             node_mf_xray)
    graph.add_node("fire_planner",        node_fire_planner)
    graph.add_node("money_health",        node_money_health)
    graph.add_node("life_event",          node_life_event)
    graph.add_node("opportunity_radar",   node_opportunity_radar)
    graph.add_node("portfolio_optimizer", node_portfolio_optimizer)
    graph.add_node("market_intelligence", node_market_intelligence)
    graph.add_node("impact_analyzer",     node_impact_analyzer)
    graph.add_node("compile_report",      node_compile_report)

    # Linear pipeline: parse → core agents
    graph.set_entry_point("parse_documents")
    graph.add_edge("parse_documents", "tax_wizard")
    graph.add_edge("tax_wizard",      "mf_xray")
    graph.add_edge("mf_xray",         "fire_planner")
    graph.add_edge("fire_planner",    "money_health")

    # Conditional: life event only if specified
    graph.add_conditional_edges(
        "money_health",
        _has_life_event,
        {"life_event": "life_event", "opportunity_radar": "opportunity_radar"},
    )
    graph.add_edge("life_event",          "opportunity_radar")

    # Advanced agents run sequentially after core
    graph.add_edge("opportunity_radar",   "portfolio_optimizer")
    graph.add_edge("portfolio_optimizer", "market_intelligence")
    graph.add_edge("market_intelligence", "impact_analyzer")
    graph.add_edge("impact_analyzer",     "compile_report")
    graph.add_edge("compile_report",      END)

    return graph.compile()


# Module-level compiled graph
workflow = build_workflow()
