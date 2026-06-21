# Project Structure Directory

This document details the modular layout of the **AI-Powered Marketing Campaign Analyzer** project, outlining the purpose of each folder, service, page, and analytical engine.

---

## Workspace Directory Map

```
capstone project/
├── app.py                     # Primary landing page & campaign import validator
├── requirements.txt           # Standard libraries and dependencies
├── LICENSE                    # MIT Open-Source Software License
├── README.md                  # Unified project overview and manuals
├── .gitignore                 # Files excluded from git tracking
│
├── data/                      # Standard data folder
│   └── sample_marketing_data.csv
│
├── assets/                    # Project UI screenshots and graphics placeholders
├── reports/                   # Compiled PDF/Word report exports
│
├── pages/                     # Streamlit native subpages
│   ├── Executive_Overview.py  # PoP comparisons, benchmarks, and business impact
│   ├── Campaign_Analysis.py   # Rankings, platform/geo donuts, and scenarios
│   ├── AI_Insights.py         # Narrative reports, diagnostics, and reports compiler
│   └── AI_Copilot.py          # Chat interface with AI campaign copilot
│
├── services/                  # Business logic engines
│   ├── analytics_engine.py    # platform, country, category, and benchmarks
│   ├── recommendation_engine.py  # simulation, opportunities, action logs, and copilot
│   ├── health_score_engine.py # Diagnostics health ratings and alerts board
│   └── report_generator.py    # DOCX and PDF document builders
│
├── utils/                     # Generic utility helpers
│   ├── helpers.py             # Synonym mapping, cleaning, and shared filters
│   └── calculations.py        # Math equations (CTR, CVR, ROAS, CPA, CPC)
│
└── docs/                      # Extensive manuals and documentation
    ├── PROJECT_STRUCTURE.md   # Structure map of code files (This file)
    └── DEPLOYMENT.md          # Guide for local run, Streamlit Cloud, and Git
```

---

## Detailed Module Directory

### 🏠 App Entry (`app.py`)
The primary gateway of the Streamlit application.
- Renders the interactive homepage landing screen.
- Handles user-uploaded CSV campaign data.
- Executes automated column synonym mapping and data cleaning.
- Saves standardized dataframes globally inside Streamlit's `st.session_state` to sync across subpages.

### 🔌 Pages (`pages/`)
Native Streamlit subpages loaded automatically by Streamlit's routing framework:
- **`Executive_Overview.py`**: Focuses on senior executives. Displays aggregated portfolio performance, monthly/daily trends, dual-axis line charts, benchmarking status, and the portfolio efficiency showcase.
- **`Campaign_Analysis.py`**: Tailored for tactical channel managers. Contains click-through conversion funnels, campaign rankings selectors, localized country benchmarks, category bubble scatter charts, and "What-If" budget scenario models.
- **`AI_Insights.py`**: Integrates predictive analytics. Lists rule-based narrative reports, anomaly markers, immediate pause actions checklist, prioritized opportunities execution, and the report download panel.
- **`AI_Copilot.py`**: Renders the AI conversation space. Generates context-aware, memory-mapped natural language responses regarding ad channels, platforms, and recommendations.

### ⚙️ Services & Engines (`services/`)
Separates UI representations from core business logic:
- **`analytics_engine.py`**: Aggregates datasets by dimensions. Calculates platform market shares, country rankings, campaign type bubble metrics, and benchmarking gap percentages vs portfolio averages.
- **`recommendation_engine.py`**: Houses the **AI Decision Engine**. Calculates the dynamic *Marketing Efficiency Score (MES)*, models budget shifts utilizing linear decay equations, and handles natural language query mappings for the AI Marketing Copilot.
- **`health_score_engine.py`**: Operates the **Centralized Diagnostics Board**. Measures campaign health grades (0-100) using a multi-factor weighting formula (ROAS, CVR, CTR, CPA, Revenue) and compiles severity-coded alerts.
- **`report_generator.py`**: Features the **Report Export Engine**. Converts current performance tables and briefings into highly styled, presentation-ready Word Document (.docx) files (via `python-docx`) or PDF briefs (via `reportlab`).

### 🛠️ Utilities (`utils/`)
Contains shared helper functions:
- **`helpers.py`**: Standardizes column names against synonyms (e.g. `spend` mapping to `cost`, `adspend`, etc.), performs null-imputation, strips duplicate rows, formats numbers/currencies, and runs the synchronized sidebar filters.
- **`calculations.py`**: Houses base mathematical KPI equations (ROAS, CPA, CPC, CVR, CTR) with division-by-zero guards, daily/weekly trend aggregators, Z-score anomalies detection, and linear regression models.
