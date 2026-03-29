"""
form16_parser.py
Extracts salary, deductions, and TDS from a Form-16 PDF.
Uses pdfplumber for text extraction with regex fallback patterns.
"""

import re
import json
from pathlib import Path

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False


# ─── Regex patterns for common Form-16 layouts ─────────────────────────────────
PATTERNS = {
    "gross_salary": [
        r"gross\s+salary[^₹\d]*[₹\s]*([\d,]+)",
        r"total\s+income[^₹\d]*[₹\s]*([\d,]+)",
        r"salary\s+as\s+per\s+provisions[^₹\d]*[₹\s]*([\d,]+)",
    ],
    "standard_deduction": [
        r"standard\s+deduction[^₹\d]*[₹\s]*([\d,]+)",
    ],
    "80C": [
        r"80\s*C[^₹\d]*[₹\s]*([\d,]+)",
        r"chapter\s+vi.*?80\s*c[^₹\d]*[₹\s]*([\d,]+)",
    ],
    "80D": [
        r"80\s*D[^₹\d]*[₹\s]*([\d,]+)",
    ],
    "80CCD": [
        r"80\s*CCD\s*\(2\)[^₹\d]*[₹\s]*([\d,]+)",
        r"NPS[^₹\d]*[₹\s]*([\d,]+)",
    ],
    "HRA": [
        r"house\s+rent\s+allowance[^₹\d]*[₹\s]*([\d,]+)",
        r"\bHRA\b[^₹\d]*[₹\s]*([\d,]+)",
    ],
    "tax_paid": [
        r"tax\s+deducted\s+at\s+source[^₹\d]*[₹\s]*([\d,]+)",
        r"TDS[^₹\d]*[₹\s]*([\d,]+)",
        r"total\s+tax\s+deducted[^₹\d]*[₹\s]*([\d,]+)",
    ],
}


def _clean_amount(s: str) -> float:
    """Strip commas and convert to float."""
    return float(s.replace(",", "").strip())


def _extract_with_regex(text: str) -> dict:
    """Run all regex patterns against extracted text."""
    text_lower = text.lower()
    result = {}

    for field, patterns in PATTERNS.items():
        for pat in patterns:
            m = re.search(pat, text_lower)
            if m:
                try:
                    result[field] = _clean_amount(m.group(1))
                    break
                except (IndexError, ValueError):
                    continue

    return result


def parse_form16(file_path: str | None = None, file_bytes: bytes | None = None) -> dict:
    """
    Parse a Form-16 PDF and return structured financial data.

    Parameters
    ----------
    file_path  : path to the PDF file
    file_bytes : raw PDF bytes (for Streamlit UploadedFile)

    Returns
    -------
    {
        salary, deductions (dict), tax_paid,
        raw_text (truncated), parsing_method, confidence
    }
    """
    raw_text = ""
    parsing_method = "regex"

    if not PDFPLUMBER_AVAILABLE:
        return _demo_form16()

    try:
        import io
        if file_bytes:
            pdf_stream = io.BytesIO(file_bytes)
            with pdfplumber.open(pdf_stream) as pdf:
                raw_text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        elif file_path:
            with pdfplumber.open(file_path) as pdf:
                raw_text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        else:
            return _demo_form16()

        parsed = _extract_with_regex(raw_text)

        gross_salary = parsed.get("gross_salary", 0)
        deductions = {
            "standard_deduction": parsed.get("standard_deduction", 50_000),
            "80C": parsed.get("80C", 0),
            "80D": parsed.get("80D", 0),
            "80CCD2": parsed.get("80CCD", 0),
            "HRA": parsed.get("HRA", 0),
        }
        tax_paid = parsed.get("tax_paid", 0)
        confidence = "high" if gross_salary > 0 and tax_paid > 0 else "low"

        if confidence == "low":
            # Fallback to demo data with warning
            demo = _demo_form16()
            demo["warning"] = "Could not extract all fields from PDF — using estimated values. Please verify."
            demo["raw_text_sample"] = raw_text[:500]
            return demo

        return {
            "salary": gross_salary,
            "deductions": deductions,
            "tax_paid": tax_paid,
            "raw_text_sample": raw_text[:500],
            "parsing_method": parsing_method,
            "confidence": confidence,
        }

    except Exception as e:
        result = _demo_form16()
        result["error"] = str(e)
        result["warning"] = "PDF parsing failed — using demo data."
        return result


def _demo_form16() -> dict:
    """
    Return realistic demo Form-16 data for a salaried individual
    earning ₹12 LPA (a common test case).
    """
    return {
        "salary": 1_200_000,
        "deductions": {
            "standard_deduction": 50_000,
            "80C": 80_000,        # under-utilised (max ₹1.5L)
            "80D": 0,             # missed health insurance
            "80CCD2": 0,          # missed NPS employer contribution
            "HRA": 0,             # not claimed
        },
        "tax_paid": 42_000,
        "parsing_method": "demo",
        "confidence": "demo",
        "note": "Demo data — upload a real Form-16 PDF for actual analysis.",
    }
