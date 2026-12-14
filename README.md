# ProfitPulse AI — Business Performance Analytics & Strategic Decision Intelligence Platform

An end-to-end Business Capstone & Decision Intelligence SaaS platform combining **Python, FastAPI, SQLite, Pandas, NumPy, Scikit-learn, ReportLab, React, Tailwind CSS, and Plotly** to diagnose e-commerce margin erosion, customer churn, discount leakage, regional unit economics, and inventory bottlenecks.

---

## Key Capabilities (9-Stage Consulting Workflow)

1. **Business Understanding**: Company charter, objectives, stakeholders, analytical questions, and KPI framework.
2. **Data Collection & Ingestion**: Preloaded **5,400+ clean simulated e-commerce records** (`NovaCart Commerce`, explicitly labeled `SIMULATED`) plus **CSV & Excel (`.xlsx`) upload** with flexible column mapping and 1-click reset.
3. **Automated Data Cleaning (Pandas & NumPy)**: Deduplication, mixed-date/numeric type coercion, invalid-row filtering, group-median imputation, IQR outlier winsorization, and before/after quality scorecards.
4. **Exploratory Data Analysis (10 Dimensions)**: Monthly trends, growth, gross/net margins, product & category P&L, customer segments, regional disparities, discount bands, seasonality, day-of-week velocity, and inventory efficiency.
5. **Advanced Analytics & ML**:
   - **RFM Customer Segmentation** (Champions, Loyalists, At-Risk, Hibernating) & historical CLV estimation.
   - **Customer Churn Risk ML** (Leakage-free temporal split comparing Logistic Regression vs. Random Forest with ROC-AUC, Precision, Recall, F1, Confusion Matrix, Feature Importances, and explicit limitations).
   - **Sales Revenue Forecasting** (Ridge Regression with linear trend + Fourier seasonality, holdout backtest MAPE/RMSE, and 95% confidence intervals).
   - **Profitability & Discount Leakage Waterfall** (Loss-making SKUs & margin spread).
   - **Inventory Optimization** (Days of Inventory on Hand, Stockout Risk alerts, Overstock capital lockup).
6. **Root Cause Analysis Engine**: Dynamically calculates data-backed root causes directly from active metrics.
7. **Strategic Recommendation Engine**: Short-, medium-, and long-term recommendations with evidence, expected benefit, difficulty, priority, timeline, and KPI to monitor.
8. **Financial Impact What-If Simulator**: Interactive sliders for Price, Discount Rate, Marketing Spend, Retention Lift, and Operating Costs—explicitly distinguishing **Actual Baseline** vs. **Scenario Estimate** and enforcing cost/CLV data guards.
9. **Executive Reporting**: 14-section downloadable **PDF Consulting Report** + 6 granular **CSV Exports**.

---

## Project Folder Structure

```text
profitpulse-ai/
├── backend/
│   ├── app/
│   │   ├── api/routes.py
│   │   ├── analytics/ (cleaning, eda, rfm, churn, forecasting, profitability, inventory, root_cause, recommendations, simulator)
│   │   ├── database/db.py
│   │   ├── models/schemas.py
│   │   ├── services/ (business_context, dataset_generator, pipeline, reporting)
│   │   ├── utils/calculations.py
│   │   └── main.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── charts/chartTheme.js
│   │   ├── components/ (DataTable, DataUploadModal, FilterBar, GlassCard, KpiCard, PlotlyChart)
│   │   ├── layouts/DashboardLayout.jsx
│   │   ├── pages/ (10 interactive dashboard pages)
│   │   ├── services/api.js
│   │   ├── styles/index.css
│   │   ├── App.jsx
│   │   └── main.jsx
│   └── package.json
├── data/ (raw/, processed/, sample/)
├── reports/
├── tests/
├── docs/CAPSTONE_DOCUMENTATION.md
└── README.md
```

---

## Installation & Execution

### Prerequisites
- Python 3.11+ (tested on Python 3.13.2)
- Node.js 18+ and npm (tested on Node v22.14.0)

### 1. Backend Setup (FastAPI + SQLite)

```powershell
cd profitpulse-ai\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
Backend API docs will be available at `http://127.0.0.1:8000/docs`.

### 2. Frontend Setup (React + Tailwind + Plotly)

```powershell
cd profitpulse-ai\frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser. Vite automatically proxies `/api/*` requests to `http://127.0.0.1:8000`.

### 3. Running Automated Tests

```powershell
cd profitpulse-ai
.\backend\.venv\Scripts\python.exe -m pytest tests -v
```
