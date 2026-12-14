"""Automated tests for Stage 2 dataset generation & Stage 3 data cleaning."""

import sys
from pathlib import Path
import pandas as pd

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.analytics.cleaning import clean_and_validate_dataset
from app.services.dataset_generator import generate_simulated_dataset


def test_simulated_dataset_exceeds_5000_clean_rows():
    raw_df, _ = generate_simulated_dataset(n_clean_target=5450, seed=42, save_to_disk=False)
    assert len(raw_df) >= 5500
    assert raw_df["is_simulated"].all()

    clean_df, capabilities, summary = clean_and_validate_dataset(raw_df, is_simulated=True)
    assert len(clean_df) >= 5000
    assert summary["before"]["duplicate_rows"] > 0
    assert summary["before"]["missing_values"] > 0
    assert summary["before"]["invalid_values"] > 0
    assert summary["after"]["missing_values"] == 0
    assert summary["after"]["duplicate_rows"] == 0
    assert all(chk["passed"] for chk in summary["validation_checks"])
    assert capabilities["has_full_operating_costs"] is True
    assert capabilities["has_inventory_data"] is True


def test_cleaning_pipeline_handles_minimal_custom_schema_safely():
    custom_df = pd.DataFrame(
        [
            {"Order Date": "2025-01-10", "Product": "Widget A", "Category": "Gadgets", "Region": " north ", "Quantity": 2, "Price": 50.0, "Discount": 10},
            {"Order Date": "2025-01-10", "Product": "Widget A", "Category": "Gadgets", "Region": " north ", "Quantity": 2, "Price": 50.0, "Discount": 10},  # duplicate
            {"Order Date": "01/15/2025", "Product": "Widget B", "Category": "Gadgets", "Region": "South", "Quantity": -1, "Price": 40.0, "Discount": 0},  # invalid qty
            {"Order Date": "2025-02-01", "Product": "Widget B", "Category": "Gadgets", "Region": "South", "Quantity": 3, "Price": 40.0, "Discount": 0},
        ]
    )
    clean_df, capabilities, summary = clean_and_validate_dataset(custom_df, is_simulated=False)
    assert len(clean_df) == 2
    assert clean_df["region"].tolist() == ["North", "South"]
    assert clean_df["discount_pct"].iloc[0] == 0.10
    assert capabilities["has_full_operating_costs"] is False
    assert capabilities["has_inventory_data"] is False
    assert clean_df["net_profit"].isna().all()
    assert summary["after"]["duplicate_rows"] == 0
