# ProfitPulse AI — Business Capstone Documentation

## 1. Project Abstract

**ProfitPulse AI** is an end-to-end Business Performance Analytics & Strategic Decision Intelligence platform designed for mid-market e-commerce operations experiencing margin compression, volatile sales performance, promo-driven customer churn, regional unit-economics imbalances, and suboptimal inventory working capital allocation. Unlike static visualization dashboards, ProfitPulse AI integrates automated Python/Pandas/NumPy data quality auditing, SQLite relational persistence, 10-dimensional exploratory data analysis (EDA), RFM customer segmentation, leakage-free Scikit-learn churn prediction, time-series revenue forecasting with 95% confidence intervals, evidence-based Root Cause Analysis (RCA), a prioritized consulting Recommendation Engine, an interactive Financial What-If Simulator, and an automated 14-section Executive PDF Report generator.

---

## 2. Business Problem Statement

**NovaCart Commerce** (the simulated mid-market multi-category e-commerce baseline) operates across five regions (`North`, `South`, `East`, `West`, `Central`) and five product categories (`Electronics`, `Home & Living`, `Apparel`, `Beauty & Care`, `Sports & Fitness`). Despite strong gross order volume, the business faces six interconnected challenges:
1. **Declining Profit Margins**: Gross-to-net margin has compressed steadily as promotional discounts escalated.
2. **Unpredictable Sales Performance**: Heavy reliance on ad-hoc discounting causes erratic month-over-month revenue swings.
3. **Poor Customer Retention**: Promo-acquired single-order buyers exhibit high 90-day inactivity churn.
4. **Inefficient Inventory Management**: Working capital is immobilized in slow-moving SKUs (>120 days of supply) while hero SKUs face stockout risk.
5. **High Discount Dependency**: Margin-negative discounting (>=20%) creates direct negative-profit orders on thin-margin flagship SKUs.
6. **Uneven Regional Performance**: Elevated shipping costs, COD payment concentration, and product return rates depress margins in lagging territories (`East` and `Central`).

---

## 3. Business Objectives

| ID | Objective | Target Outcome |
| :--- | :--- | :--- |
| OBJ-1 | Restore Profit Margins | Recover 300–500 bps of net margin by curbing margin-negative discounting and repricing loss-making SKUs. |
| OBJ-2 | Stabilize Revenue & Planning | Establish rolling 6-month forecasts with 95% confidence intervals and backtest accuracy tracking. |
| OBJ-3 | Improve Customer Retention | Identify churn-risk cohorts early via RFM + ML probability scoring and lift repeat purchase rate. |
| OBJ-4 | Optimize Inventory Capital | Reallocate capital from >120-day overstock to imminent stockout-risk SKUs. |
| OBJ-5 | Rebalance Regional Economics | Close shipping-cost and return-rate disparities across territories. |

---

## 4. Scope of the Project

**In Scope:**
- Realistic simulated e-commerce dataset generation (>5,400 clean records, clearly flagged `is_simulated=True`) plus custom CSV & Excel (`.xlsx`) upload support.
- Automated Pandas & NumPy data cleaning with before/after quality metrics and capability detection.
- Interactive 10-page React + Tailwind + Plotly SaaS dashboard with global date, region, and category filters plus chart drill-downs.
- Advanced analytics: RFM segmentation, leakage-free churn classifier, seasonal revenue forecasting, profitability waterfall, inventory optimization, RCA, recommendation matrix, what-if simulator, and PDF/CSV exports.

**Out of Scope (Current Version):**
- Live ERP/Shopify webhook connectors (replaced by CSV/Excel ingestion).
- Multi-tenant authentication/RBAC (single-workspace analytical session).
- Real-time clickstream session tracking or marketing attribution pixel logs.

---

## 5. Stakeholder Analysis

| Stakeholder | Strategic Interest | Primary Platform Modules |
| :--- | :--- | :--- |
| CEO / Managing Director | Blended margin trajectory, turnaround ROI, board reporting | Executive Overview, Financial Simulator, Executive Reports |
| CFO / FP&A Lead | Discount leakage, unit economics, net profit vs. gross profit | Business Performance, Root Cause Analysis, Financial Simulator |
| VP of Growth & CRM | Repeat retention, RFM cohorts, churn win-back targeting | Customer Intelligence, Predictive Analytics, Recommendation Center |
| Head of Supply Chain | SKU stockouts, days of inventory on hand, slow-moving capital | Product & Inventory Analytics, Sales Intelligence |

---

## 6. Functional Requirements

1. **Data Ingestion & Replacement**: Preload >=5,000 simulated transactions; allow `.csv` and `.xlsx` uploads and 1-click reset to simulated baseline.
2. **Automated Data Cleaning**: Detect and report duplicates, missing cells, invalid values, mixed date/numeric types, and IQR outliers before and after cleaning.
3. **Interactive EDA & Filtering**: Filter all KPIs, charts, ML models, RCA, and exports by Date Range, Region, and Category.
4. **Advanced Analytics**: Execute RFM quintile scoring, temporal-split Churn ML, seasonal Ridge forecasting, SKU profitability, and inventory velocity analysis.
5. **Consulting Outputs**: Surface dynamically calculated Root Causes and structured Short/Medium/Long-Term Recommendations.
6. **Financial What-If Simulator**: Model changes in Price, Discount Rate, Marketing Spend, Retention, and Operating Costs; strictly guard Net Profit and CLV behind data availability checks.
7. **Reporting**: Export a 14-section Executive PDF report and 6 granular analytical CSV files.

---

## 7. Non-Functional Requirements

- **Analytical Integrity**: Zero fabricated insights; graceful capability degradation when optional columns (e.g., `operating_overhead`, `inventory_on_hand`) are absent in uploaded files.
- **Usability & Responsiveness**: Dark-navy enterprise SaaS UI responsive across desktop and mobile viewports.
- **Modularity & Maintainability**: Clean separation between React UI, FastAPI routes, Pandas/Scikit-learn analytics modules, and SQLite persistence.
- **Performance**: Sub-2-second analytical bundle computation on 5,000+ records.

---

## 8. Methodology

ProfitPulse AI follows an adapted **CRISP-DM Consulting Methodology**:
1. **Business Understanding**: Charter, stakeholder mapping, analytical questions, KPI definitions.
2. **Data Collection & Understanding**: Schema mapping, simulated/uploaded ingestion, capability profiling.
3. **Data Preparation**: Deduplication on `(order_id, product_id, order_date)`, mixed-date standardization, numeric coercion, invalid row purging, group-median imputation, IQR winsorization, financial reconciliation.
4. **Exploratory & Diagnostic Modeling**: 10-dimension EDA, profit bridge waterfall, RFM scoring, leakage-free temporal-split ML churn classification, Ridge Fourier forecasting, inventory DOH modeling.
5. **Root Cause & Prescriptive Synthesis**: Automated diagnostic rules translating numeric gaps into consulting recommendations and elasticity-based financial simulations.
6. **Deployment & Reporting**: Interactive web intelligence platform + executive PDF/CSV deliverables.

---

## 9. Data Dictionary

| Column | Type | Description |
| :--- | :--- | :--- |
| `order_id` | String | Unique transaction identifier |
| `order_date` | Date (`YYYY-MM-DD`) | Standardized transaction date |
| `customer_id` | String | Unique customer identifier |
| `customer_segment` | String | `Consumer`, `SMB`, or `Enterprise` |
| `region` | String | Operating territory (`North`, `South`, `East`, `West`, `Central`) |
| `product_id` / `product_name` | String | SKU code and product title |
| `category` | String | Product category |
| `quantity` | Float/Int | Units ordered (`> 0`) |
| `unit_price` | Float | List price per unit (`> 0`) |
| `discount_pct` | Float | Applied promotional discount ratio (`0.00` – `0.85`) |
| `unit_cost` | Float | Unit Cost of Goods Sold (COGS) |
| `shipping_cost` | Float | Order-line fulfillment/logistics cost |
| `marketing_cost` | Float (Nullable) | Attributed campaign acquisition cost |
| `operating_overhead` | Float (Nullable) | Allocated platform & fulfillment overhead |
| `gross_revenue` | Float | `quantity * unit_price` |
| `net_revenue` | Float | Realized sales after discount (adjusted for Returned/Cancelled status) |
| `gross_profit` | Float | `net_revenue - total_cogs - shipping_cost` (with return handling adjustment) |
| `net_profit` | Float (Nullable) | `gross_profit - marketing_cost - operating_overhead` (computed only when full costs exist) |
| `inventory_on_hand` | Float (Nullable) | Current warehouse stock units per SKU |
| `reorder_point` | Float (Nullable) | Safety stock trigger threshold |
| `lead_time_days` | Float (Nullable) | Supplier replenishment lead time in days |
| `order_status` | String | `Delivered`, `Returned`, or `Cancelled` |
| `is_simulated` | Boolean | `True` for synthetic baseline, `False` for user uploads |

---

## 10. KPI Definitions & Formulas

- **Total Revenue (Net Revenue)**: $\sum \text{net\_revenue}$
- **Gross Profit**: $\sum (\text{net\_revenue} - \text{total\_cogs} - \text{shipping\_cost})$ (adjusted for returned/cancelled lines)
- **Net Profit**: $\sum (\text{gross\_profit} - \text{marketing\_cost} - \text{operating\_overhead})$ *(calculated only when all required cost fields exist)*
- **Profit Margin (%)**: $(\text{Total Profit} / \text{Total Net Revenue}) \times 100$
- **Average Order Value (AOV)**: $\text{Total Net Revenue} / \text{Distinct Non-Cancelled Orders}$
- **Customer Retention Rate (%)**: $(\text{Customers with } \ge 2 \text{ Valid Orders} / \text{Total Active Customers}) \times 100$
- **Revenue Growth (%)**: $((\text{Recent Half Revenue} - \text{Prior Half Revenue}) / |\text{Prior Half Revenue}|) \times 100$
- **Days of Inventory on Hand (DOH)**: $\text{Inventory on Hand} / (\text{Units Sold} / \text{Observation Days})$

---

## 11. Technical Architecture

- **Frontend**: React 18, Tailwind CSS 3, Plotly (`plotly.js-dist-min`), Lucide Icons, Vite bundler.
- **Backend**: Python 3.13, FastAPI, Pydantic v2, Uvicorn ASGI server.
- **Analytics & ML**: Pandas, NumPy, Scikit-learn (`LogisticRegression`, `RandomForestClassifier`, `Ridge`).
- **Persistence**: SQLite (`profitpulse.db`) storing dataset metadata, cleaned transactions, and simulation audit runs.
- **Reporting**: ReportLab PDF generator + CSV streaming exports.

---

## 12. Analytical Findings & Recommendations Summary

*(All numeric values update dynamically with active data and filters inside the live application and PDF report.)*
Key structural patterns surfaced on the simulated NovaCart Commerce baseline (>5,300 clean transactions):
- **Discount Margin Cliff**: Orders discounted >=20% suffer severe margin compression and generate hundreds of margin-negative line items, led by thin-margin `Electronics` and `Apparel` SKUs.
- **Regional Logistics & COD Drag**: `East` and `Central` regions carry higher shipping-to-revenue ratios and elevated return rates compared to `West` and `South`.
- **Promo-Cohort Churn**: Customers acquired on deep discounts show elevated 90-day inactivity, captured by the out-of-time Churn Classifier.
- **Working Capital Misalignment**: Excess capital sits in slow-moving Home/Apparel stock (>120d supply) while high-margin Beauty & Care hero SKUs face imminent stockout risk.

---

## 13. Project Limitations

1. **Simulated Baseline**: Default preloaded data is synthetically generated and clearly flagged as `SIMULATED`; production insights require uploading real ERP/CRM exports.
2. **Inactivity-Based Churn Proxy**: Without clickstream, email-open, or support-ticket logs, churn is defined via a 90-day non-purchase horizon.
3. **Static Elasticity Simulator**: The financial what-if model uses fixed cross-category demand elasticity parameters rather than SKU-level experimental A/B price testing.
4. **Extrapolative Forecasting**: Time-series forecasting projects trend and calendar seasonality and cannot foresee external macro shocks.

---

## 14. Conclusion

ProfitPulse AI demonstrates how rigorous data engineering, financial unit-economics analysis, machine learning, and strategic consulting synthesize into an actionable decision-intelligence platform—moving beyond descriptive charts to quantified root causes, prioritized action roadmaps, and scenario-tested profit recovery plans.
