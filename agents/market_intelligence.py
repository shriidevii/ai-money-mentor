"""
market_intelligence.py
Market Intelligence Agent — explains market events that affected the user's portfolio
and provides actionable context. Uses live index data + LLM narrative (with fallback).
"""

import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools.market_data_fetcher import (
    fetch_index_data, fetch_sector_performance,
    NIFTY50, NIFTY_BANK, NIFTY_IT
)
from tools.overlap_analysis import _infer_category
from audit.audit_logger import get_logger

try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False


# ─── Static macro narratives for fallback ─────────────────────────────────────
SECTOR_NARRATIVES = {
    "IT": {
        "down": "Global tech sell-off driven by US rate-hike concerns and disappointing earnings guidance. Indian IT stocks track Nasdaq closely.",
        "up":   "IT sector rallying on strong deal wins and rupee depreciation (boosts export revenues). Tailwind from global cloud spending.",
    },
    "Banking": {
        "down": "Banking stocks under pressure from rising NPAs, RBI policy uncertainty, or global banking sector concerns.",
        "up":   "Banking sector up on strong credit growth, margin expansion, and RBI policy clarity.",
    },
    "Finance": {
        "down": "NBFC/Finance stocks weak on credit tightening or rising cost of funds.",
        "up":   "Finance stocks rising on improving asset quality, strong AUM growth.",
    },
    "Energy": {
        "down": "Energy sector down on global crude oil price weakness or refining margin compression.",
        "up":   "Energy stocks up on crude price rally, strong refining margins, or new project wins.",
    },
    "FMCG": {
        "down": "FMCG stocks down on margin pressure from elevated input costs or rural slowdown.",
        "up":   "FMCG rally driven by volume recovery, cooling input costs, and rural demand pickup.",
    },
    "Infra": {
        "down": "Infrastructure stocks weak on project delays, rising steel/cement costs, or budget disappointment.",
        "up":   "Infra rally on strong government capex, order inflows, and infrastructure budget push.",
    },
}

MACRO_EVENTS = [
    "RBI monetary policy decision (interest rate impact on equities and debt)",
    "US Fed meeting outcome (global risk-on/risk-off sentiment)",
    "India CPI / WPI inflation data (RBI policy direction)",
    "India GDP growth data",
    "Quarterly corporate earnings season",
    "INR/USD exchange rate movement (impacts IT and import-heavy sectors)",
    "Crude oil price movement (impacts inflation, energy stocks, aviation)",
    "FII net flows into Indian equities (foreign institutional buying/selling)",
]


class MarketIntelligenceAgent:
    """
    Agent 8: Market Intelligence
    Fetches live market data, explains movements, quantifies portfolio impact,
    and delivers actionable context for the investor.
    """

    NAME = "MarketIntelligenceAgent"

    def __init__(self, api_key: str = ""):
        self.logger = get_logger()
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")
        self.llm = None
        if ANTHROPIC_AVAILABLE and self.api_key:
            self.llm = anthropic.Anthropic(api_key=self.api_key)

    def run(self, holdings: list, portfolio_value: float = 0) -> dict:
        """
        Analyse current market conditions and explain their impact on the user's portfolio.
        """
        portfolio_value = portfolio_value or sum(h.get("current_value", 0) for h in holdings)

        # ── 1. Fetch live market data ─────────────────────────────────────────
        nifty  = fetch_index_data(NIFTY50,    "5d")
        bank   = fetch_index_data(NIFTY_BANK, "5d")
        it_idx = fetch_index_data(NIFTY_IT,   "5d")
        sector_perf = fetch_sector_performance()

        self.logger.log(
            agent_name=self.NAME,
            action="fetch_market_data",
            input_data={"symbols": ["^NSEI", "^NSEBANK", "^CNXIT"]},
            output_data={
                "nifty_chg":   nifty.get("change_pct", 0),
                "bank_chg":    bank.get("change_pct", 0),
                "it_chg":      it_idx.get("change_pct", 0),
            },
            formula="Price change % = (close - prev_close) / prev_close × 100",
            data_source="yfinance / mock",
        )

        # ── 2. Compute portfolio's sector exposure ────────────────────────────
        sector_exposure = self._compute_sector_exposure(holdings, portfolio_value)

        # ── 3. Estimate portfolio impact ──────────────────────────────────────
        impact = self._estimate_portfolio_impact(sector_exposure, sector_perf, portfolio_value)

        # ── 4. Identify key movers ────────────────────────────────────────────
        movers = sorted(
            [{"sector": k, **v} for k, v in sector_perf.items()],
            key=lambda x: abs(x["change_pct"]), reverse=True
        )[:4]

        # ── 5. Generate narrative (LLM or rule-based) ─────────────────────────
        narrative = self._generate_narrative(
            nifty, sector_perf, impact, holdings, portfolio_value
        )

        # ── 6. Watchpoints for next session ──────────────────────────────────
        watchpoints = self._build_watchpoints(nifty, sector_perf, impact)

        self.logger.log(
            agent_name=self.NAME,
            action="market_intelligence_complete",
            input_data={"portfolio_value": portfolio_value, "holding_count": len(holdings)},
            output_data={
                "estimated_daily_impact_inr": impact.get("total_impact_inr", 0),
                "market_mood": narrative.get("market_mood", ""),
            },
            formula="Impact = Σ(fund_value × sector_weight × sector_change_pct / 100)",
            data_source="yfinance + sector exposure mapping",
        )

        return {
            "market_summary": {
                "nifty50":    nifty,
                "nifty_bank": bank,
                "nifty_it":   it_idx,
            },
            "sector_performance":   sector_perf,
            "sector_exposure":      sector_exposure,
            "portfolio_impact":     impact,
            "top_movers":           movers,
            "narrative":            narrative,
            "watchpoints":          watchpoints,
            "macro_events_to_watch":MACRO_EVENTS[:4],
            "headline":             self._headline(impact, nifty),
        }

    # ─── Helpers ───────────────────────────────────────────────────────────────

    def _compute_sector_exposure(self, holdings, total) -> dict:
        """Map mutual fund holdings to sectors and compute weights."""
        CAT_SECTOR = {
            "large cap":  "Diversified",
            "flexi cap":  "Diversified",
            "index fund": "Diversified",
            "mid cap":    "Mid/Small Cap",
            "small cap":  "Mid/Small Cap",
            "elss":       "Diversified",
            "debt":       "Debt",
        }
        exposure: dict[str, float] = {}
        for h in holdings:
            cat    = _infer_category(h["fund_name"])
            sector = CAT_SECTOR.get(cat, "Diversified")
            val    = h.get("current_value", 0)
            exposure[sector] = exposure.get(sector, 0) + val

        return {
            s: {"value": round(v, 2), "weight_pct": round(v / total * 100, 1) if total else 0}
            for s, v in exposure.items()
        }

    def _estimate_portfolio_impact(self, sector_exposure, sector_perf, total) -> dict:
        """Estimate today's ₹ impact on the portfolio from market movements."""
        # Map broad sector names to Nifty index changes
        INDEX_CHANGE = {
            "Diversified":   next((v["change_pct"] for k, v in sector_perf.items() if "50" in k or "Nifty 5" in k), 0),
            "Mid/Small Cap": next((v["change_pct"] for k, v in sector_perf.items() if "Mid" in k or "Small" in k), 0),
            "Banking":       next((v["change_pct"] for k, v in sector_perf.items() if "Bank" in k), 0),
            "IT":            next((v["change_pct"] for k, v in sector_perf.items() if "IT" in k), 0),
            "Debt":          0.05,  # debt barely moves intraday
        }

        breakdown = []
        total_impact = 0.0
        for sector, data in sector_exposure.items():
            chg = INDEX_CHANGE.get(sector, INDEX_CHANGE.get("Diversified", 0))
            impact_inr = data["value"] * chg / 100
            total_impact += impact_inr
            breakdown.append({
                "sector":        sector,
                "portfolio_pct": data["weight_pct"],
                "market_change_pct": chg,
                "impact_inr":    round(impact_inr, 2),
            })

        return {
            "total_impact_inr":  round(total_impact, 2),
            "total_impact_pct":  round(total_impact / max(total, 1) * 100, 3),
            "breakdown":         breakdown,
            "direction":         "gain" if total_impact >= 0 else "loss",
        }

    def _generate_narrative(self, nifty, sector_perf, impact, holdings, portfolio_value) -> dict:
        """Build a plain-language explanation of today's market moves."""
        nifty_chg = nifty.get("change_pct", 0)
        top_sector = max(sector_perf.items(), key=lambda x: abs(x[1]["change_pct"]), default=("N/A", {"change_pct": 0}))

        mood = (
            "Bullish 📈" if nifty_chg > 1 else
            "Mildly positive" if nifty_chg > 0 else
            "Mildly negative" if nifty_chg > -1 else
            "Bearish 📉"
        )

        ts_name, ts_data = top_sector
        ts_dir = "up" if ts_data["change_pct"] > 0 else "down"
        sector_narrative = SECTOR_NARRATIVES.get(
            _sector_key(ts_name), {}
        ).get(ts_dir, f"{ts_name} moved {ts_data['change_pct']:+.1f}% today.")

        portfolio_line = (
            f"Your portfolio is estimated {'up' if impact['total_impact_inr'] >= 0 else 'down'} "
            f"₹{abs(impact['total_impact_inr']):,.0f} today "
            f"({impact['total_impact_pct']:+.2f}%)."
        )

        return {
            "market_mood":       mood,
            "nifty_change":      nifty_chg,
            "top_mover":         ts_name,
            "top_mover_change":  ts_data["change_pct"],
            "sector_explanation":sector_narrative,
            "portfolio_impact":  portfolio_line,
            "summary": (
                f"Nifty 50 is {nifty_chg:+.2f}% today. "
                f"Biggest mover: {ts_name} ({ts_data['change_pct']:+.1f}%). "
                f"{sector_narrative} {portfolio_line}"
            ),
        }

    def _build_watchpoints(self, nifty, sector_perf, impact) -> list:
        """Generate 3–4 forward-looking watchpoints."""
        points = []
        nifty_chg = nifty.get("change_pct", 0)
        nifty_cur = nifty.get("current", 0)

        if abs(nifty_chg) > 1.5:
            points.append(f"Watch Nifty 50 at {nifty_cur:,.0f} — large move today; look for follow-through or reversal tomorrow.")

        for sector, data in sector_perf.items():
            if data["change_pct"] < -2.5:
                points.append(f"{sector} fell {data['change_pct']:.1f}% — watch for oversold bounce or further downside.")
            elif data["change_pct"] > 2.5:
                points.append(f"{sector} up {data['change_pct']:.1f}% — check if momentum continues or profit-booking sets in.")

        if abs(impact["total_impact_inr"]) > 5000:
            points.append(
                f"Your portfolio moved ₹{abs(impact['total_impact_inr']):,.0f} today — "
                "review if this aligns with your risk tolerance."
            )

        points.append("Track FII/DII data tomorrow for institutional flow direction.")
        return points[:4]

    def _headline(self, impact, nifty) -> str:
        direction = "gained" if impact["total_impact_inr"] >= 0 else "lost"
        return (
            f"Nifty 50 {nifty.get('change_pct', 0):+.2f}% today | "
            f"Your portfolio {direction} ≈ ₹{abs(impact['total_impact_inr']):,.0f}"
        )


def _sector_key(name: str) -> str:
    n = name.lower()
    if "it" in n or "tech" in n:
        return "IT"
    if "bank" in n:
        return "Banking"
    if "fmcg" in n or "consumer" in n:
        return "FMCG"
    if "finance" in n or "nbfc" in n:
        return "Finance"
    if "infra" in n or "realty" in n:
        return "Infra"
    if "energy" in n or "oil" in n:
        return "Energy"
    return ""
