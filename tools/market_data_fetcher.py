"""
market_data_fetcher.py
Fetches live and historical market data for Indian markets.
Uses yfinance (no API key needed) with fallback to realistic mock data.
"""

from datetime import date, timedelta
from typing import Optional
import json

try:
    import yfinance as yf
    YFINANCE_AVAILABLE = True
except ImportError:
    YFINANCE_AVAILABLE = False

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False


# ─── Indian market symbols ─────────────────────────────────────────────────────
NIFTY50     = "^NSEI"
SENSEX      = "^BSESN"
NIFTY_BANK  = "^NSEBANK"
NIFTY_IT    = "^CNXIT"
NIFTY_PHARMA = "NIFTY_PHARMA.NS"
NIFTY_AUTO  = "^CNXAUTO"
NIFTY_FMCG  = "^CNXFMCG"

SECTOR_SYMBOLS = {
    "Nifty 50":    NIFTY50,
    "Nifty Bank":  NIFTY_BANK,
    "Nifty IT":    NIFTY_IT,
    "Nifty Auto":  NIFTY_AUTO,
    "Nifty FMCG":  NIFTY_FMCG,
}

# Representative large-cap Indian stocks
WATCHLIST_SYMBOLS = {
    "HDFC Bank":    "HDFCBANK.NS",
    "Reliance":     "RELIANCE.NS",
    "Infosys":      "INFY.NS",
    "TCS":          "TCS.NS",
    "ICICI Bank":   "ICICIBANK.NS",
    "Bajaj Finance":"BAJFINANCE.NS",
    "L&T":          "LT.NS",
    "ITC":          "ITC.NS",
    "Kotak Bank":   "KOTAKBANK.NS",
    "Axis Bank":    "AXISBANK.NS",
}


def fetch_index_data(symbol: str = NIFTY50, period: str = "3mo") -> dict:
    """
    Fetch OHLCV data for an index.
    period: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y
    """
    if not YFINANCE_AVAILABLE:
        return _mock_index_data(symbol)
    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=period)
        if hist.empty:
            return _mock_index_data(symbol)
        latest = hist.iloc[-1]
        prev   = hist.iloc[-2] if len(hist) > 1 else hist.iloc[-1]
        change_pct = ((latest["Close"] - prev["Close"]) / prev["Close"]) * 100

        return {
            "symbol": symbol,
            "current": round(float(latest["Close"]), 2),
            "prev_close": round(float(prev["Close"]), 2),
            "change_pct": round(change_pct, 2),
            "high_52w": round(float(hist["High"].max()), 2),
            "low_52w":  round(float(hist["Low"].min()), 2),
            "volume":   int(latest["Volume"]),
            "history":  _serialize_history(hist),
            "source":   "yfinance",
        }
    except Exception as e:
        data = _mock_index_data(symbol)
        data["error"] = str(e)
        return data


def fetch_stock_data(symbol: str, period: str = "6mo") -> dict:
    """Fetch data for a single stock."""
    if not YFINANCE_AVAILABLE:
        return _mock_stock_data(symbol)
    try:
        ticker = yf.Ticker(symbol)
        hist   = ticker.history(period=period)
        info   = {}
        try:
            info = ticker.info or {}
        except Exception:
            pass

        if hist.empty:
            return _mock_stock_data(symbol)

        latest     = hist.iloc[-1]
        prev       = hist.iloc[-2] if len(hist) > 1 else hist.iloc[-1]
        change_pct = ((latest["Close"] - prev["Close"]) / prev["Close"]) * 100

        return {
            "symbol":      symbol,
            "name":        info.get("shortName", symbol),
            "current":     round(float(latest["Close"]), 2),
            "prev_close":  round(float(prev["Close"]), 2),
            "change_pct":  round(change_pct, 2),
            "high_52w":    round(float(hist["High"].max()), 2),
            "low_52w":     round(float(hist["Low"].min()), 2),
            "volume":      int(latest["Volume"]),
            "avg_volume":  int(hist["Volume"].mean()),
            "pe_ratio":    info.get("trailingPE", None),
            "market_cap":  info.get("marketCap", None),
            "history":     _serialize_history(hist),
            "source":      "yfinance",
        }
    except Exception as e:
        data = _mock_stock_data(symbol)
        data["error"] = str(e)
        return data


def fetch_sector_performance() -> dict:
    """Fetch 1-day performance for major Nifty sectoral indices."""
    results = {}
    for name, sym in SECTOR_SYMBOLS.items():
        data = fetch_index_data(sym, period="5d")
        results[name] = {
            "change_pct": data.get("change_pct", 0),
            "current":    data.get("current", 0),
        }
    # Fill any missing sectors with mock data
    for name in ["Nifty Pharma", "Nifty Metal", "Nifty Realty"]:
        if name not in results:
            import random
            results[name] = {"change_pct": round(random.uniform(-2, 2), 2), "current": 0}
    return results


def fetch_watchlist_data() -> list:
    """Fetch latest data for the standard watchlist."""
    out = []
    for name, sym in WATCHLIST_SYMBOLS.items():
        d = fetch_stock_data(sym, period="3mo")
        d["display_name"] = name
        out.append(d)
    return out


def _serialize_history(hist) -> list:
    """Convert DataFrame history to list of dicts (last 60 rows)."""
    if not PANDAS_AVAILABLE or hist is None or hist.empty:
        return []
    rows = hist.tail(60).reset_index()
    result = []
    for _, row in rows.iterrows():
        result.append({
            "date":   str(row["Date"])[:10],
            "open":   round(float(row["Open"]), 2),
            "high":   round(float(row["High"]), 2),
            "low":    round(float(row["Low"]), 2),
            "close":  round(float(row["Close"]), 2),
            "volume": int(row["Volume"]),
        })
    return result


# ─── Mock data (fallback when yfinance is unavailable / offline) ───────────────

def _mock_index_data(symbol: str) -> dict:
    _defaults = {
        NIFTY50:    {"current": 22_500, "prev_close": 22_350, "high_52w": 24_200, "low_52w": 19_800},
        NIFTY_BANK: {"current": 48_200, "prev_close": 47_900, "high_52w": 52_000, "low_52w": 42_000},
        NIFTY_IT:   {"current": 33_800, "prev_close": 34_900, "high_52w": 38_500, "low_52w": 29_000},
    }
    d = _defaults.get(symbol, {"current": 10_000, "prev_close": 9_950, "high_52w": 11_000, "low_52w": 9_000})
    change = round((d["current"] - d["prev_close"]) / d["prev_close"] * 100, 2)
    return {**d, "symbol": symbol, "change_pct": change, "volume": 1_500_000,
            "history": _mock_history(d["current"]), "source": "mock"}


def _mock_stock_data(symbol: str) -> dict:
    prices = {
        "HDFCBANK.NS": 1650, "RELIANCE.NS": 2820, "INFY.NS": 1520,
        "TCS.NS": 4100, "ICICIBANK.NS": 1090, "BAJFINANCE.NS": 6800,
        "LT.NS": 3600, "ITC.NS": 450, "KOTAKBANK.NS": 1780, "AXISBANK.NS": 1140,
    }
    price = prices.get(symbol, 1000)
    prev  = round(price * 0.988, 2)
    return {
        "symbol": symbol, "name": symbol.replace(".NS", ""),
        "current": price, "prev_close": prev,
        "change_pct": round((price - prev) / prev * 100, 2),
        "high_52w": round(price * 1.35, 2), "low_52w": round(price * 0.72, 2),
        "volume": 2_000_000, "avg_volume": 1_800_000,
        "pe_ratio": 22.5, "market_cap": price * 1e9,
        "history": _mock_history(price), "source": "mock",
    }


def _mock_history(base_price: float, days: int = 60) -> list:
    """Generate plausible random-walk price history."""
    import random, math
    history = []
    price = base_price * 0.88
    today = date.today()
    for i in range(days):
        d = today - timedelta(days=days - i)
        change = random.gauss(0.0004, 0.012)
        price  = max(1, price * math.exp(change))
        history.append({
            "date":   str(d),
            "open":   round(price * random.uniform(0.998, 1.002), 2),
            "high":   round(price * random.uniform(1.002, 1.018), 2),
            "low":    round(price * random.uniform(0.982, 0.998), 2),
            "close":  round(price, 2),
            "volume": random.randint(800_000, 3_000_000),
        })
    return history
