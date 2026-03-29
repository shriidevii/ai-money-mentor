"""
technical_signal_detector.py
Computes technical indicators and detects breakout / trend signals.
Works on any OHLCV history list (from market_data_fetcher).
All calculations are pure Python / numpy — no TA-Lib dependency.
"""

import math
from typing import List, Dict


# ─── Moving averages ───────────────────────────────────────────────────────────

def sma(prices: List[float], period: int) -> List[float]:
    """Simple Moving Average."""
    out = [None] * (period - 1)
    for i in range(period - 1, len(prices)):
        out.append(round(sum(prices[i - period + 1: i + 1]) / period, 4))
    return out


def ema(prices: List[float], period: int) -> List[float]:
    """Exponential Moving Average."""
    k = 2 / (period + 1)
    out = [None] * (period - 1)
    seed = sum(prices[:period]) / period
    out.append(round(seed, 4))
    for p in prices[period:]:
        seed = p * k + seed * (1 - k)
        out.append(round(seed, 4))
    return out


# ─── RSI ───────────────────────────────────────────────────────────────────────

def rsi(prices: List[float], period: int = 14) -> List[float]:
    """Relative Strength Index."""
    out   = [None] * period
    gains = []
    losses = []
    for i in range(1, len(prices)):
        diff = prices[i] - prices[i - 1]
        gains.append(max(diff, 0))
        losses.append(max(-diff, 0))

    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period

    def _rsi_val(ag, al):
        if al == 0:
            return 100.0
        rs = ag / al
        return round(100 - 100 / (1 + rs), 2)

    out.append(_rsi_val(avg_gain, avg_loss))
    for i in range(period, len(gains)):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period
        out.append(_rsi_val(avg_gain, avg_loss))
    return out


# ─── MACD ──────────────────────────────────────────────────────────────────────

def macd(prices: List[float], fast: int = 12, slow: int = 26, signal: int = 9):
    """Returns (macd_line, signal_line, histogram)."""
    ema_fast   = ema(prices, fast)
    ema_slow   = ema(prices, slow)
    macd_line  = [
        round(f - s, 4) if f is not None and s is not None else None
        for f, s in zip(ema_fast, ema_slow)
    ]
    valid = [v for v in macd_line if v is not None]
    sig_raw = ema(valid, signal)
    # Pad signal to match macd_line length
    pad = len(macd_line) - len(sig_raw)
    signal_line = [None] * pad + sig_raw
    histogram = [
        round(m - s, 4) if m is not None and s is not None else None
        for m, s in zip(macd_line, signal_line)
    ]
    return macd_line, signal_line, histogram


# ─── Bollinger Bands ───────────────────────────────────────────────────────────

def bollinger_bands(prices: List[float], period: int = 20, num_std: float = 2.0):
    """Returns (upper, middle, lower)."""
    middle = sma(prices, period)
    upper, lower = [], []
    for i, mid in enumerate(middle):
        if mid is None:
            upper.append(None)
            lower.append(None)
        else:
            window = prices[i - period + 1: i + 1]
            std = math.sqrt(sum((x - mid) ** 2 for x in window) / period)
            upper.append(round(mid + num_std * std, 4))
            lower.append(round(mid - num_std * std, 4))
    return upper, middle, lower


# ─── Volume analysis ───────────────────────────────────────────────────────────

def volume_spike(volumes: List[int], period: int = 20, threshold: float = 1.5) -> List[bool]:
    """True if volume is > threshold × average of last `period` bars."""
    out = [False] * period
    for i in range(period, len(volumes)):
        avg = sum(volumes[i - period: i]) / period
        out.append(volumes[i] > avg * threshold)
    return out


# ─── Signal detection ──────────────────────────────────────────────────────────

def detect_signals(history: list) -> dict:
    """
    Run all indicators on a history list and emit structured signals.
    history: list of {date, open, high, low, close, volume}
    """
    if len(history) < 30:
        return {"signals": [], "summary": "Insufficient data for signal detection"}

    closes  = [h["close"] for h in history]
    volumes = [h["volume"] for h in history]
    dates   = [h["date"] for h in history]

    # Compute indicators
    sma20   = sma(closes, 20)
    sma50   = sma(closes, 50) if len(closes) >= 50 else [None] * len(closes)
    ema12   = ema(closes, 12)
    rsi14   = rsi(closes, 14)
    macd_l, signal_l, hist_macd = macd(closes)
    bb_up, bb_mid, bb_low = bollinger_bands(closes, 20)
    vol_spike = volume_spike(volumes, 20, 1.5)

    signals = []
    n = len(closes) - 1   # last index

    current_price = closes[n]
    current_rsi   = rsi14[n]
    current_macd  = macd_l[n]
    current_sig   = signal_l[n]
    prev_macd     = macd_l[n - 1] if n > 0 else None
    prev_sig      = signal_l[n - 1] if n > 0 else None

    # ── Golden Cross (SMA20 > SMA50) ──────────────────────────────────────────
    if sma20[n] and sma50[n]:
        if sma20[n] > sma50[n] and (n < 2 or (sma20[n - 2] and sma50[n - 2] and sma20[n - 2] <= sma50[n - 2])):
            signals.append({
                "type": "GOLDEN_CROSS",
                "direction": "BULLISH",
                "description": "SMA20 crossed above SMA50 — classic bullish momentum signal",
                "strength": "strong",
                "confidence": 0.72,
            })

    # ── Death Cross ───────────────────────────────────────────────────────────
    if sma20[n] and sma50[n]:
        if sma20[n] < sma50[n] and (n < 2 or (sma20[n - 2] and sma50[n - 2] and sma20[n - 2] >= sma50[n - 2])):
            signals.append({
                "type": "DEATH_CROSS",
                "direction": "BEARISH",
                "description": "SMA20 crossed below SMA50 — bearish trend reversal",
                "strength": "strong",
                "confidence": 0.70,
            })

    # ── RSI Oversold / Overbought ─────────────────────────────────────────────
    if current_rsi is not None:
        if current_rsi < 32:
            signals.append({
                "type": "RSI_OVERSOLD",
                "direction": "BULLISH",
                "description": f"RSI at {current_rsi:.1f} — stock in oversold territory, potential reversal",
                "strength": "moderate",
                "confidence": 0.62,
                "value": current_rsi,
            })
        elif current_rsi > 70:
            signals.append({
                "type": "RSI_OVERBOUGHT",
                "direction": "BEARISH",
                "description": f"RSI at {current_rsi:.1f} — overbought, potential pullback ahead",
                "strength": "moderate",
                "confidence": 0.58,
                "value": current_rsi,
            })

    # ── MACD Crossover ────────────────────────────────────────────────────────
    if all(v is not None for v in [current_macd, current_sig, prev_macd, prev_sig]):
        if current_macd > current_sig and prev_macd <= prev_sig:
            signals.append({
                "type": "MACD_BULLISH_CROSS",
                "direction": "BULLISH",
                "description": "MACD line crossed above signal line — bullish momentum building",
                "strength": "moderate",
                "confidence": 0.65,
            })
        elif current_macd < current_sig and prev_macd >= prev_sig:
            signals.append({
                "type": "MACD_BEARISH_CROSS",
                "direction": "BEARISH",
                "description": "MACD line crossed below signal line — momentum weakening",
                "strength": "moderate",
                "confidence": 0.63,
            })

    # ── Bollinger Band Squeeze / Breakout ─────────────────────────────────────
    if bb_up[n] and bb_low[n] and bb_mid[n]:
        band_width = (bb_up[n] - bb_low[n]) / bb_mid[n]
        if band_width < 0.04:
            signals.append({
                "type": "BB_SQUEEZE",
                "direction": "NEUTRAL",
                "description": f"Bollinger Band squeeze (width {band_width*100:.1f}%) — breakout imminent",
                "strength": "moderate",
                "confidence": 0.60,
            })
        if current_price > bb_up[n]:
            signals.append({
                "type": "BB_UPPER_BREAKOUT",
                "direction": "BULLISH",
                "description": "Price broke above upper Bollinger Band — strong upside momentum",
                "strength": "strong",
                "confidence": 0.68,
            })
        elif current_price < bb_low[n]:
            signals.append({
                "type": "BB_LOWER_BREAKDOWN",
                "direction": "BEARISH",
                "description": "Price broke below lower Bollinger Band — downside pressure",
                "strength": "strong",
                "confidence": 0.66,
            })

    # ── Volume Spike ──────────────────────────────────────────────────────────
    if vol_spike[n]:
        direction = "BULLISH" if closes[n] > closes[n - 1] else "BEARISH"
        signals.append({
            "type": "VOLUME_SPIKE",
            "direction": direction,
            "description": f"Volume spike detected on {dates[n]} — institutional activity likely",
            "strength": "moderate",
            "confidence": 0.55,
        })

    # ── Near 52-week high ─────────────────────────────────────────────────────
    high_52w = max(closes)
    if current_price >= high_52w * 0.97:
        signals.append({
            "type": "NEAR_52W_HIGH",
            "direction": "BULLISH",
            "description": "Trading near 52-week high — breakout potential if volume confirms",
            "strength": "moderate",
            "confidence": 0.64,
        })

    # Composite score
    bullish = sum(1 for s in signals if s["direction"] == "BULLISH")
    bearish = sum(1 for s in signals if s["direction"] == "BEARISH")
    avg_conf = round(sum(s["confidence"] for s in signals) / max(len(signals), 1), 3)

    overall = (
        "STRONG_BUY"  if bullish >= 3 and bearish == 0 else
        "BUY"         if bullish > bearish else
        "STRONG_SELL" if bearish >= 3 and bullish == 0 else
        "SELL"        if bearish > bullish else
        "NEUTRAL"
    )

    return {
        "signals":         signals,
        "signal_count":    len(signals),
        "bullish_count":   bullish,
        "bearish_count":   bearish,
        "overall":         overall,
        "avg_confidence":  avg_conf,
        "current_price":   current_price,
        "current_rsi":     current_rsi,
        "latest_date":     dates[n],
        "indicators": {
            "sma20":  sma20[n],
            "sma50":  sma50[n],
            "ema12":  ema12[n],
            "rsi14":  current_rsi,
            "macd":   current_macd,
            "bb_upper": bb_up[n],
            "bb_lower": bb_low[n],
        },
    }
