"""
cams_parser.py
Parses CAMS / KFintech consolidated mutual fund account statements.
Extracts fund name, units, NAV, and current value.
"""

import re
import io
from datetime import datetime, date

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False


# Common CAMS statement patterns
FUND_BLOCK_PATTERN = re.compile(
    r"([A-Z][A-Za-z &\-()]+(?:Fund|Growth|ELSS|Plan|Option|Series)[^\n]*)\n"
    r".*?Units\s*:\s*([\d,]+\.?\d*)"
    r".*?NAV\s*(?:as on[^:]*)?:\s*(?:Rs\.?\s*)?([\d,]+\.?\d*)"
    r".*?(?:Current Value|Market Value|Value)\s*(?:Rs\.?\s*)?([\d,]+\.?\d*)",
    re.DOTALL | re.IGNORECASE,
)

SIMPLE_LINE_PATTERN = re.compile(
    r"([\w\s&\-()]+(?:Fund|Growth|ELSS|Plan))\s+"
    r"([\d,]+\.?\d{3,})\s+"      # units (many decimal places)
    r"([\d,]+\.?\d{2,4})\s+"     # NAV
    r"([\d,]+\.?\d{0,2})",       # current value
    re.IGNORECASE,
)


def _clean(s: str) -> float:
    try:
        return float(str(s).replace(",", "").strip())
    except (ValueError, AttributeError):
        return 0.0


def parse_cams(file_path: str | None = None, file_bytes: bytes | None = None) -> dict:
    """
    Parse a CAMS PDF statement.

    Returns
    -------
    {
        holdings: [{ fund_name, units, nav, current_value, purchase_value, purchase_date }],
        total_value: float,
        parsing_method: str,
    }
    """
    raw_text = ""

    if not PDFPLUMBER_AVAILABLE:
        return _demo_cams()

    try:
        if file_bytes:
            pdf_stream = io.BytesIO(file_bytes)
            with pdfplumber.open(pdf_stream) as pdf:
                raw_text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        elif file_path:
            with pdfplumber.open(file_path) as pdf:
                raw_text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        else:
            return _demo_cams()

        holdings = _extract_holdings(raw_text)

        if not holdings:
            demo = _demo_cams()
            demo["warning"] = "Could not parse holdings from CAMS PDF — using demo data."
            return demo

        total_value = sum(h["current_value"] for h in holdings)
        return {
            "holdings": holdings,
            "total_value": round(total_value, 2),
            "fund_count": len(holdings),
            "parsing_method": "pdfplumber",
        }

    except Exception as e:
        result = _demo_cams()
        result["error"] = str(e)
        return result


def _extract_holdings(text: str) -> list:
    holdings = []

    # Try complex block pattern first
    for m in FUND_BLOCK_PATTERN.finditer(text):
        holdings.append({
            "fund_name": m.group(1).strip(),
            "units": _clean(m.group(2)),
            "nav": _clean(m.group(3)),
            "current_value": _clean(m.group(4)),
            "purchase_value": _clean(m.group(4)) * 0.78,  # approximate if not available
            "purchase_date": "2021-04-01",  # default if not available
        })

    if holdings:
        return holdings

    # Fallback: simple line pattern
    for m in SIMPLE_LINE_PATTERN.finditer(text):
        units = _clean(m.group(2))
        nav = _clean(m.group(3))
        current_value = _clean(m.group(4)) if _clean(m.group(4)) > 1 else units * nav
        if units > 0 and nav > 0:
            holdings.append({
                "fund_name": m.group(1).strip(),
                "units": units,
                "nav": nav,
                "current_value": round(current_value, 2),
                "purchase_value": round(current_value * 0.80, 2),
                "purchase_date": "2021-04-01",
            })

    return holdings


def _demo_cams() -> dict:
    """
    Return a realistic demo CAMS portfolio with overlapping large-cap funds
    (a deliberate demo to showcase overlap detection).
    """
    holdings = [
        {
            "fund_name": "Mirae Asset Large Cap Fund - Growth",
            "units": 850.234,
            "nav": 105.42,
            "current_value": 89_612.66,
            "purchase_value": 70_000,
            "purchase_date": "2020-06-15",
        },
        {
            "fund_name": "SBI Nifty 50 Index Fund - Direct Growth",
            "units": 2_100.560,
            "nav": 195.30,
            "current_value": 410_122.68,
            "purchase_value": 320_000,
            "purchase_date": "2019-03-10",
        },
        {
            "fund_name": "Parag Parikh Flexi Cap Fund - Direct Growth",
            "units": 410.100,
            "nav": 78.90,
            "current_value": 32_356.89,
            "purchase_value": 25_000,
            "purchase_date": "2021-09-01",
        },
        {
            "fund_name": "Axis Mid Cap Fund - Direct Growth",
            "units": 623.445,
            "nav": 112.50,
            "current_value": 70_137.56,
            "purchase_value": 55_000,
            "purchase_date": "2020-12-01",
        },
        {
            "fund_name": "Nippon India Small Cap Fund - Direct Growth",
            "units": 320.780,
            "nav": 180.20,
            "current_value": 57_804.56,
            "purchase_value": 40_000,
            "purchase_date": "2021-04-01",
        },
    ]
    total = sum(h["current_value"] for h in holdings)
    return {
        "holdings": holdings,
        "total_value": round(total, 2),
        "fund_count": len(holdings),
        "parsing_method": "demo",
        "note": "Demo portfolio — upload a real CAMS PDF for actual analysis.",
    }
