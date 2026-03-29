"""
opportunity_radar.py
Opportunity Radar Agent — scans Indian large-cap stocks for technical signals,
scores them, and returns ranked investment opportunities with confidence scores.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools.market_data_fetcher import (
    fetch_stock_data, fetch_sector_performance, WATCHLIST_SYMBOLS
)
from tools.technical_signal_detector import detect_signals
from audit.audit_logger import get_logger


# Risk-based allocation caps per signal strength
ALLOCATION_CAPS = {
    "conservative": {"strong": 3, "moderate": 2, "weak": 1},
    "moderate":     {"strong": 5, "moderate": 3, "weak": 2},
    "aggressive":   {"strong": 8, "moderate": 5, "weak": 3},
}

# Sectors to check for broad opportunity context
OPPORTUNITY_SECTORS = {
    "IT":      ["Infosys", "TCS"],
    "Banking": ["HDFC Bank", "ICICI Bank", "Axis Bank", "Kotak Bank"],
    "Finance": ["Bajaj Finance"],
    "Energy":  ["Reliance"],
    "Infra":   ["L&T"],
}


class OpportunityRadarAgent:
    """
    Agent 6: Opportunity Radar
    Scans the watchlist, computes technical signals, and ranks opportunities.
    Returns top-N actionable investment signals with confidence scores.
    """

    NAME = "OpportunityRadarAgent"

    def __init__(self):
        self.logger = get_logger()

    def run(self, risk_profile: str = "moderate", portfolio_value: float = 0,
            existing_holdings: list | None = None) -> dict:
        """
        Scan all watchlist stocks, detect signals, and rank opportunities.

        Parameters
        ----------
        risk_profile      : conservative / moderate / aggressive
        portfolio_value   : total portfolio value (for allocation sizing)
        existing_holdings : list of fund names already held (to avoid double-counting)
        """
        existing_holdings = existing_holdings or []
        alloc_caps = ALLOCATION_CAPS.get(risk_profile.lower(), ALLOCATION_CAPS["moderate"])

        self.logger.log(
            agent_name=self.NAME,
            action="radar_scan_started",
            input_data={"risk_profile": risk_profile, "watchlist_size": len(WATCHLIST_SYMBOLS)},
            output_data={"status": "scanning"},
            formula="Technical signal detection: SMA/EMA crossovers, RSI, MACD, Bollinger Bands, Volume",
            data_source="yfinance / mock fallback",
        )

        # ── 1. Sector context ─────────────────────────────────────────────────
        sector_perf = fetch_sector_performance()
        strong_sectors = [s for s, d in sector_perf.items() if d["change_pct"] > 1.0]
        weak_sectors   = [s for s, d in sector_perf.items() if d["change_pct"] < -1.5]

        # ── 2. Scan each stock ────────────────────────────────────────────────
        opportunities = []
        for display_name, symbol in WATCHLIST_SYMBOLS.items():
            try:
                stock_data = fetch_stock_data(symbol, period="6mo")
                history    = stock_data.get("history", [])
                if len(history) < 30:
                    continue

                signal_data = detect_signals(history)
                if not signal_data["signals"]:
                    continue

                # Only surface BUY-side opportunities (or NEUTRAL for completeness)
                if signal_data["overall"] not in ("BUY", "STRONG_BUY", "NEUTRAL"):
                    continue

                # Determine sector for this stock
                stock_sector = _infer_sector(display_name)

                # Boost confidence if sector is trending positively
                sector_boost = 0.05 if any(s in stock_sector for s in strong_sectors) else 0.0
                sector_drag  = -0.08 if any(s in stock_sector for s in weak_sectors) else 0.0
                adjusted_conf = min(0.95, signal_data["avg_confidence"] + sector_boost + sector_drag)

                # Suggested allocation %
                dominant_strength = _dominant_strength(signal_data["signals"])
                suggested_alloc_pct = alloc_caps.get(dominant_strength, 2)
                suggested_alloc_inr = round(portfolio_value * suggested_alloc_pct / 100, 0) if portfolio_value else 0

                # Historical success rate (simulated — based on signal type prevalence)
                hist_success = _estimate_hist_success(signal_data["signals"])

                opportunity = {
                    "stock":              display_name,
                    "symbol":             symbol,
                    "sector":             stock_sector,
                    "current_price":      stock_data["current"],
                    "change_pct_today":   stock_data["change_pct"],
                    "overall_signal":     signal_data["overall"],
                    "signal_count":       signal_data["signal_count"],
                    "bullish_signals":    signal_data["bullish_count"],
                    "confidence":         round(adjusted_conf, 3),
                    "historical_success_rate": hist_success,
                    "suggested_allocation_pct": suggested_alloc_pct,
                    "suggested_allocation_inr": suggested_alloc_inr,
                    "top_signals":        signal_data["signals"][:3],
                    "indicators":         signal_data["indicators"],
                    "rsi":                signal_data.get("current_rsi"),
                    "rationale":          _build_rationale(display_name, signal_data, stock_data, stock_sector),
                }
                opportunities.append(opportunity)

            except Exception as e:
                self.logger.log(
                    agent_name=self.NAME,
                    action="stock_scan_error",
                    input_data={"symbol": symbol},
                    output_data={"error": str(e)},
                    formula="N/A", data_source="yfinance",
                )

        # ── 3. Rank by confidence × signal_count ─────────────────────────────
        opportunities.sort(key=lambda x: x["confidence"] * x["bullish_signals"], reverse=True)
        top_opportunities = opportunities[:5]

        # ── 4. Market context ─────────────────────────────────────────────────
        market_context = {
            "sector_performance": sector_perf,
            "strong_sectors":     strong_sectors,
            "weak_sectors":       weak_sectors,
            "market_mood":        _market_mood(sector_perf),
        }

        result = {
            "opportunities":   top_opportunities,
            "total_scanned":   len(WATCHLIST_SYMBOLS),
            "signals_found":   len(opportunities),
            "market_context":  market_context,
            "risk_profile":    risk_profile,
            "headline":        _headline(top_opportunities),
        }

        self.logger.log(
            agent_name=self.NAME,
            action="radar_scan_complete",
            input_data={"risk_profile": risk_profile},
            output_data={
                "total_scanned": len(WATCHLIST_SYMBOLS),
                "opportunities_found": len(top_opportunities),
                "top_stock": top_opportunities[0]["stock"] if top_opportunities else "None",
            },
            formula="Rank = confidence × bullish_signal_count",
            data_source="yfinance technical analysis",
        )

        return result


# ─── Helpers ───────────────────────────────────────────────────────────────────

def _infer_sector(name: str) -> str:
    n = name.lower()
    if any(k in n for k in ["bank", "kotak", "axis", "hdfc bank", "icici"]):
        return "Banking"
    if any(k in n for k in ["bajaj", "finance"]):
        return "Finance"
    if any(k in n for k in ["infosys", "tcs", "wipro", "hcl", "tech mahindra"]):
        return "IT"
    if "reliance" in n:
        return "Energy"
    if "l&t" in n or "larsen" in n:
        return "Infra"
    if "itc" in n:
        return "FMCG"
    return "Diversified"


def _dominant_strength(signals: list) -> str:
    if any(s["strength"] == "strong" for s in signals if s["direction"] == "BULLISH"):
        return "strong"
    if any(s["strength"] == "moderate" for s in signals if s["direction"] == "BULLISH"):
        return "moderate"
    return "weak"


def _estimate_hist_success(signals: list) -> float:
    """Rough empirical success rates per signal type."""
    rates = {
        "GOLDEN_CROSS":      0.68,
        "RSI_OVERSOLD":      0.61,
        "MACD_BULLISH_CROSS":0.63,
        "BB_UPPER_BREAKOUT": 0.58,
        "VOLUME_SPIKE":      0.55,
        "NEAR_52W_HIGH":     0.64,
        "BB_SQUEEZE":        0.52,
    }
    bull_signals = [s for s in signals if s["direction"] == "BULLISH"]
    if not bull_signals:
        return 0.50
    avg = sum(rates.get(s["type"], 0.55) for s in bull_signals) / len(bull_signals)
    return round(avg, 3)


def _build_rationale(name, signal_data, stock_data, sector) -> str:
    lines = []
    if signal_data["overall"] == "STRONG_BUY":
        lines.append(f"{name} shows {signal_data['bullish_count']} bullish signals converging.")
    else:
        lines.append(f"{name} shows a {signal_data['overall']} pattern.")

    rsi = signal_data.get("current_rsi")
    if rsi and rsi < 35:
        lines.append(f"RSI at {rsi:.0f} indicates oversold conditions — mean reversion likely.")
    elif rsi and rsi > 65:
        lines.append(f"RSI at {rsi:.0f} — strong momentum but watch for overbought risk.")

    chg = stock_data.get("change_pct", 0)
    if abs(chg) > 1.5:
        lines.append(f"Stock moved {chg:+.1f}% today — notable price action.")

    lines.append(f"Sector ({sector}) context incorporated in confidence score.")
    return " ".join(lines)


def _market_mood(sector_perf: dict) -> str:
    changes = [v["change_pct"] for v in sector_perf.values()]
    avg = sum(changes) / max(len(changes), 1)
    if avg > 1.0:
        return "Bullish 📈"
    elif avg < -1.0:
        return "Bearish 📉"
    else:
        return "Neutral / Sideways ➡️"


def _headline(opportunities: list) -> str:
    if not opportunities:
        return "No strong signals detected today — market appears range-bound."
    top = opportunities[0]
    return (
        f"Top signal: {top['stock']} ({top['overall_signal']}, "
        f"confidence {top['confidence']*100:.0f}%) — "
        f"suggested allocation {top['suggested_allocation_pct']}% of portfolio."
    )
