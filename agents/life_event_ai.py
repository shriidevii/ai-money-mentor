"""
life_event_ai.py
Life Event AI Agent — LLM-powered personalised financial advice for life events.
Uses Anthropic Claude for structured, SEBI-compliant advisory responses.
"""

import os
import json
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from audit.audit_logger import get_logger

try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False


LIFE_EVENT_TEMPLATES = {
    "bonus": "You received a bonus of ₹{amount}. How should you allocate it?",
    "marriage": "You are planning your wedding in {months} months with a budget of ₹{amount}.",
    "new_child": "You are expecting a new child. Plan for education corpus and insurance needs.",
    "inheritance": "You received an inheritance of ₹{amount}. How should you invest it?",
    "job_change": "You changed jobs with a salary change from ₹{old_salary} to ₹{new_salary}.",
    "home_purchase": "You are planning to buy a home worth ₹{amount} in {years} years.",
    "custom": "{description}",
}

SYSTEM_PROMPT = """You are an expert Indian financial advisor. Your task is to provide clear, 
structured, and actionable financial advice tailored to Indian investors.

IMPORTANT GUIDELINES:
1. Always add this SEBI disclaimer: "This is for illustrative and educational purposes only, 
   not financial advice. Please consult a SEBI-registered financial advisor."
2. Use Indian currency (₹, lakhs, crores) and reference Indian financial instruments 
   (PPF, ELSS, NPS, SGB, etc.)
3. Be specific with numbers and percentages.
4. Structure your response as JSON with keys: 
   immediate_actions, short_term_plan, long_term_plan, risks, disclaimer
5. Keep advice concise and actionable.
6. Never recommend specific fund/stock names — say "diversified equity mutual fund" instead."""


class LifeEventAIAgent:
    """
    Agent 5: Life Event AI
    Uses Claude API to generate personalised financial advice for life events.
    Falls back to rule-based advice if API is unavailable.
    """

    NAME = "LifeEventAIAgent"

    def __init__(self, api_key: str | None = None):
        self.logger = get_logger()
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")
        self.client = None
        if ANTHROPIC_AVAILABLE and self.api_key:
            self.client = anthropic.Anthropic(api_key=self.api_key)

    def run(
        self,
        event_type: str,
        user_profile: dict,
        event_params: dict | None = None,
        custom_query: str = "",
    ) -> dict:
        """
        Generate personalised advice for a life event.

        Parameters
        ----------
        event_type   : one of LIFE_EVENT_TEMPLATES keys or "custom"
        user_profile : dict with age, income, risk_profile, portfolio_value etc.
        event_params : event-specific parameters (e.g. amount, months)
        custom_query : free-text query for "custom" event type
        """
        event_params = event_params or {}

        # Build the user message
        if event_type == "custom":
            event_desc = custom_query or "General financial planning advice."
        else:
            template = LIFE_EVENT_TEMPLATES.get(event_type, LIFE_EVENT_TEMPLATES["custom"])
            try:
                event_desc = template.format(**event_params, description=custom_query)
            except KeyError:
                event_desc = template

        user_message = f"""
User Profile:
- Age: {user_profile.get('age', 'N/A')}
- Annual Income: ₹{user_profile.get('income', 0):,.0f}
- Risk Profile: {user_profile.get('risk_profile', 'moderate')}
- Portfolio Value: ₹{user_profile.get('portfolio_value', 0):,.0f}
- Monthly Expenses: ₹{user_profile.get('monthly_expenses', 0):,.0f}

Life Event: {event_desc}

Please provide detailed, actionable financial advice for this situation.
Return your response as valid JSON only.
"""

        self.logger.log(
            agent_name=self.NAME,
            action="life_event_query",
            input_data={"event_type": event_type, "event_desc": event_desc, "user_profile": user_profile},
            output_data={"status": "calling_llm"},
            formula="LLM-generated advice (Claude / rule-based fallback)",
            data_source="User profile + LLM",
        )

        # Try LLM
        if self.client:
            advice = self._call_llm(user_message)
        else:
            advice = self._rule_based_advice(event_type, user_profile, event_params)

        self.logger.log(
            agent_name=self.NAME,
            action="life_event_advice_generated",
            input_data={"event_type": event_type},
            output_data=advice,
            formula="LLM prompt-response" if self.client else "Rule-based template",
            data_source="Anthropic Claude API" if self.client else "Rule-based engine",
        )

        return {
            "event_type": event_type,
            "event_description": event_desc,
            "advice": advice,
            "source": "Claude AI" if self.client else "Rule-based advisor",
        }

    def _call_llm(self, user_message: str) -> dict:
        """Call Anthropic Claude API and parse JSON response."""
        try:
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_message}],
            )
            raw = response.content[0].text.strip()
            # Strip markdown code fences if present
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            return json.loads(raw)
        except json.JSONDecodeError:
            return {"raw_advice": raw, "error": "Could not parse JSON response"}
        except Exception as e:
            return self._rule_based_advice("custom", {}, {})

    def _rule_based_advice(self, event_type: str, profile: dict, params: dict) -> dict:
        """Fallback rule-based advice when LLM is unavailable."""
        income = profile.get("income", 600_000)
        monthly_income = income / 12
        amount = params.get("amount", 0)

        templates = {
            "bonus": {
                "immediate_actions": [
                    f"Deposit 20% (₹{amount*0.20:,.0f}) into your emergency fund if under 6 months.",
                    f"Invest 40% (₹{amount*0.40:,.0f}) in diversified equity mutual funds via lump sum.",
                    f"Prepay high-interest debt with 30% (₹{amount*0.30:,.0f}).",
                    f"Reserve 10% (₹{amount*0.10:,.0f}) for near-term goals.",
                ],
                "short_term_plan": "Increase your monthly SIP by ₹2,000–₹5,000 to maintain the habit.",
                "long_term_plan": "Use this injection to accelerate your FIRE timeline by 1–2 years.",
                "risks": ["Avoid lifestyle inflation from bonus windfall."],
                "disclaimer": "Illustrative allocation only. Consult a SEBI RIA for personalised advice.",
            },
            "marriage": {
                "immediate_actions": [
                    "Open a joint savings account for wedding expenses.",
                    f"Invest ₹{params.get('amount', 500_000) * 0.30:,.0f} in a short-term liquid fund.",
                    "Review and update nominees on all investments and insurance.",
                ],
                "short_term_plan": "Create a wedding budget and track against it monthly.",
                "long_term_plan": "Combine finances and set joint FIRE goals. Increase life cover.",
                "risks": ["Wedding cost overrun is the #1 financial risk — set a hard cap."],
                "disclaimer": "Illustrative advice only. Consult a SEBI RIA.",
            },
            "new_child": {
                "immediate_actions": [
                    "Start a Sukanya Samriddhi Yojana (if girl child) or PPF immediately.",
                    "Increase life insurance cover to 20× annual income.",
                    "Start a child education SIP of ₹5,000–₹10,000/month in ELSS.",
                ],
                "short_term_plan": f"Set aside ₹{monthly_income*0.10:,.0f}/month for child's future corpus.",
                "long_term_plan": "Target ₹50L for graduation (18 years) and ₹25L for post-graduation.",
                "risks": ["Education inflation runs at 10–12% — start early and stay consistent."],
                "disclaimer": "Illustrative advice only. Consult a SEBI RIA.",
            },
            "inheritance": {
                "immediate_actions": [
                    "Park in a liquid fund for 3 months — don't rush to invest.",
                    "Clear all high-interest debt first (credit cards, personal loans).",
                    "Top up life and health insurance to adequate levels.",
                ],
                "short_term_plan": "Create a diversified asset allocation: 60% equity, 30% debt, 10% gold.",
                "long_term_plan": "Use the corpus to achieve FIRE 5–10 years earlier than planned.",
                "risks": ["Lump sum euphoria — avoid single-stock or crypto concentration."],
                "disclaimer": "Illustrative advice only. Consult a SEBI RIA and tax advisor.",
            },
        }

        advice = templates.get(event_type, {
            "immediate_actions": [
                "Review your monthly budget and identify areas to save.",
                "Ensure emergency fund covers 6 months of expenses.",
                "Maximise Section 80C deductions (₹1.5L) and 80D health insurance.",
            ],
            "short_term_plan": "Increase SIP by 10% every year (step-up SIP).",
            "long_term_plan": "Target 30× annual expenses as retirement corpus.",
            "risks": ["Inflation erodes purchasing power — maintain equity exposure."],
            "disclaimer": "Illustrative advice only. Consult a SEBI-registered advisor.",
        })
        return advice
