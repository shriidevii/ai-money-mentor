#  AI Money Mentor v2.0

> *9-agent AI financial advisor — Form-16 to full financial plan in 90 seconds.*
> *Built for the ET AI Hackathon.*

---

## What It Does

AI Money Mentor is a **multi-agent AI system** that processes Indian financial documents and user profile data to deliver a complete, quantified, explainable financial plan — at ₹0 cost vs ₹25,000/yr for a human CFP.

### Demo headline numbers (₹12L salary, 5-fund portfolio)
| Output | Value |
|---|---|
| Tax savings identified | ₹2,75,840/yr |
| Portfolio fee drag saving | ₹3,473/yr |
| Total annual value | **₹3,20,329/yr** |
| CFP ROI multiple | **12.8×** |
| Audit entries logged | 24 |
| Time to run | < 90 seconds |

---

## Architecture — 9 Agents, 1 Orchestrator

```
 ┌──────────────────────────────────────────────────────────┐
 │                   USER INPUT LAYER                        │
 │   Form-16 PDF · CAMS PDF · Age · Income · Goals · Risk   │
 └──────────────────────┬───────────────────────────────────┘
                        │
 ┌──────────────────────▼───────────────────────────────────┐
 │           MASTER ORCHESTRATOR (LangGraph)                 │
 │      Routes tasks · Manages state · Audit log            │
 └──┬──────┬──────┬──────┬──────┬──────┬──────┬──────┬─────┘
    │      │      │      │      │      │      │      │
    ▼      ▼      ▼      ▼      ▼      ▼      ▼      ▼
  Tax    MF     FIRE  Health  Life  Radar  Optim  Market
  Wzd   XRay   Plan   Score  Event         izer   Intel
    │      │      │      │      │      │      │      │
    └──────┴──────┴──────┴──────┴──────┴──────┴──────┘
                        │
 ┌──────────────────────▼───────────────────────────────────┐
 │          FINANCIAL IMPACT ANALYZER (Agent 9)              │
 │   Aggregates all outputs → Total Annual Value (₹)        │
 └──────────────────────┬───────────────────────────────────┘
                        │
 ┌──────────────────────▼───────────────────────────────────┐
 │        PERSONALISED REPORT + DOWNLOADABLE .MD             │
 └──────────────────────┬───────────────────────────────────┘
                        │
 ┌──────────────────────▼───────────────────────────────────┐
 │          AUDIT TRAIL + EXPLAINABILITY PANEL               │
 │   Every decision: agent · input · output · formula       │
 └──────────────────────────────────────────────────────────┘
```

---

## 9 Agents

| # | Agent | What it does |
|---|---|---|
| 1 | **Tax Wizard** | Old vs New regime; identifies missed 80C/80D/HRA/NPS deductions |
| 2 | **MF Portfolio X-Ray** | XIRR, fund overlap, expense ratio drag, diversification, benchmark |
| 3 | **FIRE Planner** | Target corpus, required SIP, year-by-year projection |
| 4 | **Money Health Score** | 6-dimension wellness: emergency/insurance/diversification/debt/tax/retirement |
| 5 | **Life Event AI** | Claude-powered advice for bonus, marriage, child, inheritance |
| 6 | **Opportunity Radar** ★ | Scans 10 large-caps; RSI/MACD/BB/Volume signals; ranked by confidence |
| 7 | **Portfolio Optimizer** ★ | Gap analysis vs target allocation; concrete BUY/SELL rebalancing actions |
| 8 | **Market Intelligence** ★ | Live Nifty/sector data; explains market moves; estimates ₹ portfolio impact |
| 9 | **Financial Impact Analyzer** ★ | Total annual value aggregation with CFP ROI comparison |

★ = new in v2

---

## Folder Structure

```
ai-money-mentor/
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── orchestrator/
│   ├── master_agent.py          # 9-agent coordinator
│   └── workflow_graph.py        # LangGraph StateGraph
├── agents/
│   ├── tax_wizard.py
│   ├── mf_xray.py
│   ├── fire_planner.py
│   ├── money_health.py
│   ├── life_event_ai.py
│   ├── opportunity_radar.py     ★
│   ├── portfolio_optimizer.py   ★
│   ├── market_intelligence.py   ★
│   └── impact_analyzer.py       ★
├── parsers/
│   ├── form16_parser.py
│   └── cams_parser.py
├── tools/
│   ├── finance_tools.py
│   ├── xirr_calculator.py
│   ├── overlap_analysis.py
│   ├── market_data_fetcher.py   ★
│   └── technical_signal_detector.py ★
├── audit/
│   └── audit_logger.py
├── ui/
│   ├── dashboard.py
│   ├── advanced_panels.py       ★
│   └── generate_report.py       ★
└── data/
    ├── demo_profiles.py         ★
    ├── sample_form16.pdf
    └── sample_cams.pdf
```

---

## Quick Start

```bash
git clone https://github.com/your-repo/ai-money-mentor.git
cd ai-money-mentor
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Optional: add Anthropic API key for Life Event AI
cp .env.example .env

streamlit run app.py
```

Open http://localhost:8501 — works fully offline with demo data.

---

## Demo Profiles (for Judges)

Select from the sidebar dropdown — no PDF needed:

| Profile | Scenario | Key Insight |
|---|---|---|
| Fresher (₹6L, 24) | First job, no investments | Start SIP now; new regime better |
| Mid-Career (₹18L, 35) | Under-optimised, fund overlap | ₹40k tax saving; consolidate large-cap |
| Near-Retirement (₹30L, 52) | Needs de-risking | Shift conservative; check corpus gap |
| High EMI (₹12L, 30) | Home loan stress | 42% EMI ratio; emergency fund critical |

---

## Dashboard — 10 Tabs

| Tab | Content |
|---|---|
|  Impact | Total value waterfall chart, cost of inaction, CFP ROI |
|  Health Score | 6-dimension gauge + dimension bars |
|  Tax Insights | Regime comparison, missed deduction cards |
|  Portfolio X-Ray | Allocation pie, XIRR, overlap alerts |
|  Optimiser | Current vs target bar chart, BUY/SELL actions |
|  FIRE Plan | Corpus projection chart |
|  Radar | Signal confidence bars, stock cards |
|  Markets | Sector heatmap, portfolio impact |
|  Life Event | Claude AI advice |
|  Audit Trail | Formula + source for every calculation |

---

## Tech Stack

| Component | Technology |
|---|---|
| Orchestration | LangGraph StateGraph (9 nodes + conditional edges) |
| LLM | Anthropic Claude Sonnet 4 |
| PDF Parsing | pdfplumber + PyMuPDF |
| Market Data | yfinance + realistic mock fallback |
| Technical Analysis | Pure Python (RSI/MACD/Bollinger/SMA/Volume) |
| XIRR | scipy.optimize.brentq — matches Excel |
| Frontend | Streamlit + Plotly |

---

## Impact Model

| Metric | Value |
|---|---|
| India active taxpayers | 8.9 crore |
| Avg missed deduction | ₹28,000 |
| Avg tax saving @ 30% | ₹8,400/user |
| Demat accounts (SEBI 2024) | 14 crore |
| Avg retail MF portfolio | ₹2.8 lakh |
| ER drag saving | ₹840/yr |
| Traditional CFP cost | ₹25,000/yr |
| Report generation time | < 90 seconds |

> "If 1% of India's 8.9 crore taxpayers use this: ₹7,500 crore identified annually."

---

## SEBI Compliance

- Every output carries SEBI educational disclaimer
- Opportunity Radar signals carry "not a buy recommendation" disclaimer
- Life Event AI enforces SEBI disclaimer via system prompt
- Full audit trail for every calculation (formula + source)
- No PII stored or shared

---


