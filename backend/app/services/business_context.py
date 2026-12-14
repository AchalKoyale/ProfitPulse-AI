"""Stage 1: Business Understanding definitions, stakeholders, KPIs, and analytical questions."""

from typing import Any, Dict


def get_business_understanding() -> Dict[str, Any]:
    """Return structured Stage 1 Business Understanding metadata for the consulting workflow."""
    return {
        "company_profile": {
            "name": "NovaCart Commerce (Simulated Mid-Market E-Commerce Baseline)",
            "industry": "Direct-to-Consumer & Multi-Category Online Retail",
            "operating_regions": ["North", "South", "East", "West", "Central"],
            "product_categories": [
                "Electronics",
                "Home & Living",
                "Apparel",
                "Beauty & Care",
                "Sports & Fitness",
            ],
            "background": (
                "NovaCart Commerce is a multi-category online retailer generating multi-million dollar "
                "annual gross merchandise value across five geographic regions. Over the past 12 months, "
                "top-line order volume expanded through aggressive promotional campaigns, yet net profitability "
                "compressed sharply, customer repeat purchase rates weakened, and working capital became locked "
                "in slow-moving inventory while top-selling SKUs experienced recurring stockouts."
            ),
        },
        "core_business_problem": (
            "Despite steady top-line order activity, operating profitability is eroding due to uncalibrated "
            "discounting, rising regional fulfillment and return leakage, low second-order retention among "
            "promo-acquired cohorts, and misaligned SKU-level inventory replenishment."
        ),
        "business_objectives": [
            {
                "id": "OBJ-1",
                "title": "Restore Profit Margins",
                "target": "Recover 300–500 bps of net profit margin by eliminating margin-negative discounting and loss-making SKU promotions.",
            },
            {
                "id": "OBJ-2",
                "title": "Stabilize Revenue & Forecast Accuracy",
                "target": "Reduce monthly revenue volatility and establish rolling 90-day forecasts with quantified uncertainty bands.",
            },
            {
                "id": "OBJ-3",
                "title": "Improve Customer Retention & LTV",
                "target": "Identify churn-risk cohorts early and lift repeat purchase rate among high-value and at-risk segments.",
            },
            {
                "id": "OBJ-4",
                "title": "Optimize Inventory Working Capital",
                "target": "Clear excess slow-moving stock (>120 days of supply) and prevent stockouts on high-velocity core SKUs.",
            },
            {
                "id": "OBJ-5",
                "title": "Rebalance Regional Unit Economics",
                "target": "Diagnose regional fulfillment, return-rate, and discount leakage gaps across all five operating territories.",
            },
        ],
        "stakeholders": [
            {
                "role": "Chief Executive Officer / Managing Director",
                "focus": "Company-wide margin trajectory, sustainable growth, strategic trade-offs, and capital allocation.",
                "primary_pages": ["Executive Overview", "Financial Scenario Simulator", "Executive Reports"],
            },
            {
                "role": "Chief Financial Officer / FP&A Lead",
                "focus": "Discount leakage, COGS vs. net revenue spread, operating overhead impact, and what-if profit modeling.",
                "primary_pages": ["Business Performance", "Root Cause Analysis", "Financial Scenario Simulator"],
            },
            {
                "role": "VP of Growth & CRM",
                "focus": "RFM segmentation, churn risk prevention, promo-cohort retention, and customer lifetime value.",
                "primary_pages": ["Customer Intelligence", "Predictive Analytics", "Recommendation Center"],
            },
            {
                "role": "Head of Merchandising & Supply Chain",
                "focus": "SKU profitability, category mix, slow-moving inventory liquidation, and stockout risk mitigation.",
                "primary_pages": ["Product & Inventory Analytics", "Sales Intelligence", "Recommendation Center"],
            },
        ],
        "analytical_questions": [
            "Which product categories, individual SKUs, and discount tiers are actively destroying gross and net margin?",
            "How much profit leakage is directly attributable to discounts exceeding 20% versus rising fulfillment/return rates?",
            "Which geographic regions underperform on unit economics despite high order volume?",
            "Do customers acquired via deep discounts exhibit measurably higher churn risk than organic/low-discount buyers?",
            "Which SKUs face imminent stockout risk (<14 days of supply) versus dead-stock capital lockup (>120 days of supply)?",
            "What quantified revenue, margin, and CLV uplift can management expect by adjusting pricing, discounting, and retention?",
        ],
        "kpi_framework": [
            {
                "name": "Total Revenue (Net Revenue)",
                "formula": "SUM(quantity * unit_price * (1 - discount_pct))",
                "purpose": "Measures realized top-line sales after promotional price reductions.",
            },
            {
                "name": "Gross Profit & Net Profit",
                "formula": "Gross = Net Revenue - COGS - Shipping; Net = Gross - Marketing - Operating Overhead",
                "purpose": "Separates unit-level product economics from full operating profitability (Net computed only when all cost columns exist).",
            },
            {
                "name": "Profit Margin (%)",
                "formula": "(Profit / Net Revenue) * 100",
                "purpose": "Core efficiency metric measuring cents of profit retained per dollar of realized sales.",
            },
            {
                "name": "Average Order Value (AOV)",
                "formula": "Total Net Revenue / Distinct Delivered+Active Orders",
                "purpose": "Tracks basket size and discount compression per checkout.",
            },
            {
                "name": "Customer Retention Rate",
                "formula": "(Repeat Customers with >= 2 Valid Orders / Total Active Customers) * 100",
                "purpose": "Measures cohort stickiness and dependence on continuous new-customer acquisition.",
            },
            {
                "name": "Revenue Growth (%)",
                "formula": "((Recent Period Revenue - Prior Period Revenue) / Prior Period Revenue) * 100",
                "purpose": "Compares second-half vs. first-half (or latest complete quarter vs. prior quarter) momentum.",
            },
            {
                "name": "At-Risk Customers",
                "formula": "Count of customers in RFM 'At Risk'/'Hibernating' or ML Churn Probability >= 0.60",
                "purpose": "Quantifies immediate revenue base exposed to customer defection.",
            },
        ],
    }
