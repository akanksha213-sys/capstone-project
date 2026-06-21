# AI-Powered Marketing Campaign Analyzer

[![Streamlit App](https://static.streamlit.io/badge-colored.svg)](https://share.streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)

An enterprise-grade, modular Business Intelligence (BI) dashboard and predictive analytics engine built with Python and Streamlit. This application ingests raw marketing campaign performance datasets, automates column mappings and data cleaning pipelines, calculates core KPIs, detects daily anomalies, simulates budget optimization scenarios, and outputs executive-level intelligence briefings.

---

## 📖 Problem Statement

Modern marketing departments coordinate ad spend across a fragmented landscape of platforms (Google, Meta, LinkedIn, TikTok, etc.). Each platform exports performance data with different date formats, column names (e.g. `spend` vs `cost`), and metrics. Unifying this data to calculate portfolio-wide Return on Ad Spend (ROAS) and identify budget waste typically requires manual, error-prone spreadsheet manipulation. 

**Solution:** The AI-Powered Marketing Campaign Analyzer resolves this friction by serving as a unified BI entry point. With custom schema auto-validation, a dynamic data cleaning pipeline, a centralized ad health alert scanner, and an AI scenario simulator, it translates messy ad metrics into immediate budget reallocation actions and professional executive intelligence reports.

---

## ✨ Features

- **🏠 Clean Landing Page & Data Ingestion:**
  - Robust column mapping synonym matching engine (detects synonyms for dates, spend, clicks, conversions, revenue, etc.).
  - Automated data cleaning, duplicate removal, date parsing, and null value imputation.
  - Interactive Data Integrity & Imputation Report.

- **🏛️ Executive Command Center (PoP Analytics):**
  - Consolidates the 10 core marketing KPIs (Impressions, Clicks, Spend, Revenue, Conversions, CTR, CPC, CPA, CVR, ROAS).
  - Calculates Period-over-Period (PoP) percentage changes compared to prior durations.
  - Interactive granularity toggle (Monthly/Daily) with rolling average dual-axis Plotly charts.

- **⚖️ Industry Benchmarking Engine:**
  - Automatically compares campaigns, network channels, and country regions against portfolio averages.
  - Outputs above/below average classifications and actionable reallocation targets.

- **🔮 What-If Scenario Simulator:**
  - Simulates ad budget increases/decreases, CVR optimizations, and CPA reductions.
  - Models projected revenues using diminishing marginal returns decay functions.

- **🩺 Diagnostic alerts Board:**
  - Z-Score based daily spend and revenue anomaly detector.
  - Multi-factor campaign health diagnostic scoring (0-100) analyzing margins and traffic flows.
  - Centralized alert console flags zero-conversion cash leaks and CPA spikes.

- **🤖 AI Marketing Copilot:**
  - Chat space with context memory to query platforms, campaigns, or metrics.

- **📥 Automated Reports Exporter:**
  - Compiles current segment summaries directly to formatted PDF files.
  - Compiles full 11-section formal briefings to Word Document (.docx) or PDF format.

---

## 🎨 Screenshots Placeholders

Below are placeholders for the visual layout of the application dashboard.

#### 1. Homepage & Data Import
![Homepage Landing & Schema Mapping](assets/homepage_placeholder.png)

#### 2. Executive Dashboard & Trends
![Executive Overview Dashboard](assets/dashboard_placeholder.png)

#### 3. AI Insights & Diagnostics Panel
![Predictive Forecasting & Health Diagnostics](assets/diagnostics_placeholder.png)

---

## 💻 Technology Stack

- **Framework**: [Streamlit](https://streamlit.io/) (Native Multipage Configuration)
- **Data Engineering**: [Pandas](https://pandas.pydata.org/), [NumPy](https://numpy.org/)
- **Visualizations**: [Plotly Express & Graph Objects](https://plotly.com/python/)
- **Predictive Analytics**: [Scikit-learn](https://scikit-learn.org/) (Linear Regression Models)
- **Document Generation**: [Python-docx](https://python-docx.readthedocs.io/), [ReportLab](https://www.reportlab.com/)

---

## ⚙️ Installation Instructions

Run the application locally in less than 5 minutes.

### Prerequisites
- Python 3.9 or higher installed.

### Setup Steps
1. **Clone the Repository:**
   ```bash
   git clone https://github.com/yourusername/ai-marketing-campaign-analyzer.git
   cd ai-marketing-campaign-analyzer
   ```
2. **Configure Virtual Environment:**
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On MacOS/Linux:
   source venv/bin/activate
   ```
3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Launch Streamlit:**
   ```bash
   streamlit run app.py
   ```

---

## 🚀 Usage Instructions

1. **Load Data:** Click the **Load Demo Dataset** checkbox in the sidebar or download our sample CSV and upload it.
2. **Review Cleaning Report:** Expand the **Data Integrity Report** to view resolved duplicate records and null imputations.
3. **Configure Filters:** Modify dates, channel networks, or target countries in the sidebar filters.
4. **Explore Subpages:** Use the sidebar navigation menu:
   - Go to **Executive Overview** to view PoP trends, benchmarks, and MES ratings.
   - Go to **Campaign Analysis** to view conversion funnels and simulate "What-If" budget adjustments.
   - Go to **AI Insights** to read narrative consulting reports, spot spend anomalies, and compile PDF/Word documents.
   - Go to **AI Copilot** to interactively audit campaigns.

---

## 🏛️ Project Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                       app.py (Home)                         │
└──────────────┬───────────────────────────────┬──────────────┘
               │                               │
               ▼                               ▼
┌──────────────────────────────┐ ┌────────────────────────────┐
│      utils/helpers.py        │ │   utils/calculations.py    │
│  (Mapping, Cleaning, UI)     │ │  (Core Metrics & math)     │
└──────────────┬───────────────┘ └─────────────┬──────────────┘
               │                               │
               ▼                               ▼
┌─────────────────────────────────────────────────────────────┐
│                     services/ (Engines)                     │
│  - analytics_engine.py      - recommendation_engine.py      │
│  - health_score_engine.py   - report_generator.py           │
└──────────────┬───────────────────────────────┬──────────────┘
               │                               │
               ▼                               ▼
┌─────────────────────────────────────────────────────────────┐
│                 pages/ (Multipage Scripts)                  │
│  - Executive_Overview.py    - Campaign_Analysis.py          │
│  - AI_Insights.py           - AI_Copilot.py                 │
└─────────────────────────────────────────────────────────────┘
```

---

## 📂 Folder Structure

```
ai-marketing-analyzer/
├── app.py                      # Application Entry & Data Normalization
├── requirements.txt            # Dependency list
├── README.md                   # Project overview & manual
├── LICENSE                     # MIT License
├── .gitignore                  # Excluded git tracks
│
├── data/                       # Pre-loaded sample datasets
│   └── sample_marketing_data.csv
│
├── assets/                     # Screenshot graphic placeholders
├── reports/                    # Locally generated report output directory
│
├── pages/                      # Multipage UI layers
│   ├── Executive_Overview.py
│   ├── Campaign_Analysis.py
│   ├── AI_Insights.py
│   └── AI_Copilot.py
│
├── services/                   # Business logic engines
│   ├── analytics_engine.py
│   ├── recommendation_engine.py
│   ├── health_score_engine.py
│   └── report_generator.py
│
├── utils/                      # Helper libraries
│   ├── helpers.py
│   └── calculations.py
│
└── docs/                       # Project manuals
    ├── PROJECT_STRUCTURE.md
    └── DEPLOYMENT.md
```

---

## 🔮 Future Enhancements

- **Phase 2:** Integrate LangChain / OpenAI API for LLM-powered natural language copilot conversations.
- **Phase 3:** Create programmatic connector APIs to automatically pull live data from Google Ads, Meta Ads Manager, and LinkedIn Campaign Manager.
- **Phase 4:** Deploy multi-user authentication profiles with role-based access controls.
- **Phase 5:** Build interactive database backends (SQLAlchemy/PostgreSQL) to store campaign snapshot histories.

---

## ✍️ Author Section

Developed by **[Your Name]** - [LinkedIn](https://linkedin.com/in/yourusername) | [GitHub](https://github.com/yourusername)
