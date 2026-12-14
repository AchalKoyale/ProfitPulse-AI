"""End-to-End Analytics Pipeline Orchestrator & Dataset Ingestion Service."""

from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, Optional
import pandas as pd

from app.analytics.churn import compute_churn_risk_model
from app.analytics.cleaning import clean_and_validate_dataset
from app.analytics.eda import compute_eda_and_kpis
from app.analytics.forecasting import compute_sales_forecast
from app.analytics.inventory import compute_inventory_analysis
from app.analytics.profitability import compute_profitability_analysis
from app.analytics.recommendations import generate_recommendations
from app.analytics.rfm import compute_rfm_segmentation
from app.analytics.root_cause import compute_root_cause_analysis
from app.database.db import (
    get_active_dataset_record,
    init_db,
    load_active_transactions,
    save_dataset_and_transactions,
)
from app.services.dataset_generator import BASE_DIR, generate_simulated_dataset


PROCESSED_DIR = BASE_DIR / "data" / "processed"


def initialize_simulated_dataset_if_needed() -> Dict[str, Any]:
    """Ensure SQLite is initialized and contains the simulated baseline dataset on first launch."""
    init_db()
    active = get_active_dataset_record()
    if active is not None:
        return active
    return load_simulated_baseline()


def load_simulated_baseline() -> Dict[str, Any]:
    """Generate/load the 5,400+ record simulated NovaCart Commerce dataset into SQLite."""
    raw_df, _ = generate_simulated_dataset(n_clean_target=5450, seed=42, save_to_disk=True)
    clean_df, capabilities, cleaning_summary = clean_and_validate_dataset(raw_df, is_simulated=True)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(PROCESSED_DIR / "novacart_simulated_clean.csv", index=False)

    now_iso = datetime.now(timezone.utc).isoformat()
    save_dataset_and_transactions(
        name="NovaCart Commerce — Simulated E-Commerce Dataset",
        source_type="simulated_csv",
        is_simulated=True,
        uploaded_at=now_iso,
        raw_row_count=len(raw_df),
        clean_df=clean_df,
        capabilities=capabilities,
        cleaning_summary=cleaning_summary,
    )
    return get_active_dataset_record()


def ingest_uploaded_file(filename: str, content: bytes) -> Dict[str, Any]:
    """Parse uploaded CSV or Excel file, clean/validate with Pandas/NumPy, and persist to SQLite."""
    ext = Path(filename).suffix.lower()
    if ext == ".csv":
        raw_df = pd.read_csv(BytesIO(content))
        source_type = "uploaded_csv"
    elif ext in (".xlsx", ".xls"):
        raw_df = pd.read_excel(BytesIO(content), engine="openpyxl")
        source_type = "uploaded_excel"
    else:
        raise ValueError("Unsupported file format. Please upload a .csv or .xlsx file.")

    # Save raw uploaded file for traceability
    raw_dir = BASE_DIR / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    safe_name = Path(filename).name
    (raw_dir / f"uploaded_{safe_name}").write_bytes(content)

    clean_df, capabilities, cleaning_summary = clean_and_validate_dataset(raw_df, is_simulated=False)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(PROCESSED_DIR / "active_uploaded_clean.csv", index=False)

    now_iso = datetime.now(timezone.utc).isoformat()
    save_dataset_and_transactions(
        name=safe_name,
        source_type=source_type,
        is_simulated=False,
        uploaded_at=now_iso,
        raw_row_count=len(raw_df),
        clean_df=clean_df,
        capabilities=capabilities,
        cleaning_summary=cleaning_summary,
    )
    return get_active_dataset_record()


def get_filter_options(dataset_id: int) -> Dict[str, Any]:
    """Return distinct regions, categories, and date bounds for the active dataset."""
    df = load_active_transactions(dataset_id)
    if df.empty:
        return {"regions": [], "categories": [], "min_date": None, "max_date": None}
    return {
        "regions": sorted(df["region"].dropna().unique().tolist()),
        "categories": sorted(df["category"].dropna().unique().tolist()),
        "min_date": str(df["order_date"].min()),
        "max_date": str(df["order_date"].max()),
    }


def run_full_analytics_bundle(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    region: Optional[str] = None,
    category: Optional[str] = None,
) -> Dict[str, Any]:
    """Execute the full analytical pipeline for the active dataset under current global filters."""
    dataset = initialize_simulated_dataset_if_needed()
    dataset_id = dataset["dataset_id"]
    capabilities = dataset["capabilities"]

    df = load_active_transactions(
        dataset_id=dataset_id,
        start_date=start_date,
        end_date=end_date,
        region=region,
        category=category,
    )
    filter_options = get_filter_options(dataset_id)

    eda = compute_eda_and_kpis(df, capabilities)
    rfm = compute_rfm_segmentation(df, capabilities)
    churn = compute_churn_risk_model(df)
    forecast = compute_sales_forecast(df)
    profitability = compute_profitability_analysis(df, capabilities)
    inventory = compute_inventory_analysis(df, capabilities)
    root_cause = compute_root_cause_analysis(df, capabilities, eda, profitability, rfm, churn, inventory)
    recommendations = generate_recommendations(capabilities, eda, profitability, rfm, churn, inventory)

    return {
        "dataset": {
            "dataset_id": dataset["dataset_id"],
            "name": dataset["name"],
            "source_type": dataset["source_type"],
            "is_simulated": dataset["is_simulated"],
            "uploaded_at": dataset["uploaded_at"],
            "raw_row_count": dataset["raw_row_count"],
            "clean_row_count": dataset["clean_row_count"],
            "filtered_row_count": int(len(df)),
            "capabilities": capabilities,
        },
        "filter_options": filter_options,
        "cleaning_summary": dataset["cleaning_summary"],
        "eda": eda,
        "rfm": rfm,
        "churn": churn,
        "forecast": forecast,
        "profitability": profitability,
        "inventory": inventory,
        "root_cause": root_cause,
        "recommendations": recommendations,
    }
