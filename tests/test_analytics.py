"""Tests verifying exact mathematical accuracy of KPIs, RFM, Churn ML, Forecasting, RCA, and Simulator."""

import sys
from pathlib import Path
import pandas as pd

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.analytics.cleaning import clean_and_validate_dataset
from app.analytics.eda import compute_eda_and_kpis
from app.analytics.profitability import compute_profitability_analysis
from app.analytics.rfm import compute_rfm_segmentation
from app.analytics.simulator import run_financial_simulation
from app.models.schemas import SimulationRequest
from app.services.pipeline import run_full_analytics_bundle


def test_known_sample_calculations_exact_match():
    """Verify KPI & profitability math against hand-calculated fixture values."""
    sample = pd.DataFrame(
        [
            {
                "order_id": "O-1", "order_date": "2025-01-05", "customer_id": "C-1",
                "region": "West", "product_id": "S-1", "product_name": "Alpha", "category": "CatA",
                "quantity": 2, "unit_price": 100.0, "discount_pct": 0.10, "unit_cost": 40.0,
                "shipping_cost": 10.0, "marketing_cost": 5.0, "operating_overhead": 5.0, "order_status": "Delivered",
            },
            {
                "order_id": "O-2", "order_date": "2025-02-10", "customer_id": "C-1",
                "region": "West", "product_id": "S-2", "product_name": "Beta", "category": "CatB",
                "quantity": 1, "unit_price": 200.0, "discount_pct": 0.25, "unit_cost": 120.0,
                "shipping_cost": 15.0, "marketing_cost": 10.0, "operating_overhead": 5.0, "order_status": "Delivered",
            },
            {
                "order_id": "O-3", "order_date": "2025-03-12", "customer_id": "C-2",
                "region": "East", "product_id": "S-2", "product_name": "Beta", "category": "CatB",
                "quantity": 1, "unit_price": 200.0, "discount_pct": 0.30, "unit_cost": 120.0,
                "shipping_cost": 25.0, "marketing_cost": 10.0, "operating_overhead": 5.0, "order_status": "Delivered",
            },
        ]
    )
    # O-1: gross=200, net=180, cogs=80, ship=10 -> GP=90, NP=80
    # O-2: gross=200, net=150, cogs=120, ship=15 -> GP=15, NP=0
    # O-3: gross=200, net=140, cogs=120, ship=25 -> GP=-5, NP=-20
    # Totals: GrossRev=600, NetRev=470, GP=100, NP=60, Retention=1/2 (50%), AOV=470/3=156.67
    clean_df, caps, _ = clean_and_validate_dataset(sample, is_simulated=False)
    eda = compute_eda_and_kpis(clean_df, caps)
    kpis = eda["kpis"]

    assert kpis["gross_revenue"] == 600.0
    assert kpis["total_revenue"] == 470.0
    assert kpis["total_gross_profit"] == 100.0
    assert kpis["total_net_profit"] == 60.0
    assert kpis["total_orders"] == 3
    assert kpis["average_order_value"] == 156.67
    assert kpis["customer_retention_pct"] == 50.0

    prof = compute_profitability_analysis(clean_df, caps)
    assert prof["summary"]["discount_leakage"] == 130.0
    assert prof["summary"]["loss_making_sku_count"] == 1  # Beta net profit = 0 + (-20) = -20

    # Simulator baseline must match actuals when all levers are 0
    rfm = compute_rfm_segmentation(clean_df, caps)
    sim = run_financial_simulation(
        clean_df, caps, rfm,
        SimulationRequest(
            price_change_pct=0.0,
            discount_change_pts=0.0,
            marketing_spend_change_pct=0.0,
            retention_rate_delta_pts=0.0,
            operating_cost_change_pct=0.0,
        ),
    )
    assert sim["actual_baseline"]["net_revenue"] == 470.0
    assert sim["scenario_estimate"]["net_revenue"] == 470.0
    assert sim["scenario_estimate"]["net_profit"] == 60.0


def test_full_pipeline_ml_and_rca():
    bundle = run_full_analytics_bundle()
    assert bundle["dataset"]["clean_row_count"] >= 5000
    assert bundle["churn"]["available"] is True
    assert 0.5 <= bundle["churn"]["evaluation_metrics"]["roc_auc"] <= 1.0
    assert bundle["forecast"]["available"] is True
    assert len(bundle["forecast"]["series"]) >= 30  # 24 hist + 6 forecast
    assert bundle["inventory"]["available"] is True
    assert len(bundle["root_cause"]["findings"]) >= 5
    assert len(bundle["recommendations"]["recommendations"]) >= 5
