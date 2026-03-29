"""
demo_profiles.py
Pre-built demo profiles for hackathon judges.
Lets judges test the system with realistic Indian investor scenarios
without needing to upload any PDFs.

Usage in Streamlit:
    from data.demo_profiles import DEMO_PROFILES, load_profile
"""

DEMO_PROFILES = {
    "🧑‍💻 Fresher (₹6L, Age 24)": {
        "label": "Fresher — first job, no investments yet",
        "description": "Software engineer, 24 years old, ₹6L salary. No investments, no insurance, high tax to pay.",
        "age": 24,
        "salary": 600_000,
        "monthly_expenses": 25_000,
        "retirement_age": 55,
        "risk_profile": "aggressive",
        "emergency_fund": 30_000,
        "total_debt_emi": 0,
        "has_health_insurance": False,
        "has_life_insurance": False,
        "expected_insights": [
            "New regime likely better (simpler, no deductions to track)",
            "Start ₹5,000/month SIP immediately — time is the biggest asset",
            "Buy health insurance — critical at this stage",
            "Emergency fund dangerously low (1.2 months coverage)",
        ],
    },

    "👨‍👩‍👧 Mid-Career (₹18L, Age 35)": {
        "label": "Mid-Career — under-optimised, overlapping funds",
        "description": "Product manager, 35 years old, ₹18L salary. Has investments but under-utilising deductions and has overlapping large-cap funds.",
        "age": 35,
        "salary": 1_800_000,
        "monthly_expenses": 65_000,
        "retirement_age": 60,
        "risk_profile": "moderate",
        "emergency_fund": 200_000,
        "total_debt_emi": 25_000,
        "has_health_insurance": True,
        "has_life_insurance": False,
        "expected_insights": [
            "Old regime saves ₹40,000+ vs new regime (high deductions)",
            "Missing 80CCD(2) NPS employer contribution — ₹18,000 saving",
            "Portfolio has high large-cap overlap — paying 2× fees",
            "No life insurance — critical with dependents",
        ],
    },

    "👴 Near-Retirement (₹30L, Age 52)": {
        "label": "Near-Retirement — corpus gap, needs rebalancing",
        "description": "Senior executive, 52 years old, ₹30L salary. Good corpus but aggressive allocation — needs to de-risk urgently.",
        "age": 52,
        "salary": 3_000_000,
        "monthly_expenses": 120_000,
        "retirement_age": 60,
        "risk_profile": "conservative",
        "emergency_fund": 800_000,
        "total_debt_emi": 0,
        "has_health_insurance": True,
        "has_life_insurance": True,
        "expected_insights": [
            "Switch to conservative allocation — 8 years to retirement",
            "Shift SIP from small/mid cap to large cap + debt",
            "Target corpus ₹8Cr+ for ₹1.2L/month post-retirement expenses",
            "Review tax regime — likely old regime with senior deductions",
        ],
    },

    "🏠 Home Loan Stress (₹12L, Age 30)": {
        "label": "High EMI burden — debt health at risk",
        "description": "Marketing manager, 30 years old, ₹12L salary. Recently took ₹50L home loan, EMI eating into savings.",
        "age": 30,
        "salary": 1_200_000,
        "monthly_expenses": 45_000,
        "retirement_age": 60,
        "risk_profile": "moderate",
        "emergency_fund": 100_000,
        "total_debt_emi": 42_000,
        "has_health_insurance": True,
        "has_life_insurance": True,
        "expected_insights": [
            "EMI/income ratio at 42% — above 40% danger threshold",
            "Claim HRA + home loan interest (Section 24b) deductions",
            "Emergency fund critically low — 2.2 months coverage",
            "Reduce discretionary spend to rebuild emergency buffer",
        ],
    },
}


def load_profile(profile_name: str) -> dict:
    """Return the state inputs dict for a named demo profile."""
    return DEMO_PROFILES.get(profile_name, {})


def get_profile_names() -> list:
    return list(DEMO_PROFILES.keys())
