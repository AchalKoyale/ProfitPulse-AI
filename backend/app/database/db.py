"""SQLite persistence layer for ProfitPulse AI."""

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd


def _json_default(obj: Any) -> Any:
    if isinstance(obj, np.bool_):
        return bool(obj)
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        return float(obj)
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


BASE_DIR = Path(__file__).resolve().parents[3]  # profitpulse-ai/
DB_PATH = BASE_DIR / "backend" / "profitpulse.db"


def get_connection() -> sqlite3.Connection:
    """Create a SQLite connection with row_factory enabled."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Initialize SQLite tables if they do not already exist."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS datasets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                source_type TEXT NOT NULL,
                is_simulated INTEGER NOT NULL DEFAULT 1,
                uploaded_at TEXT NOT NULL,
                raw_row_count INTEGER NOT NULL,
                clean_row_count INTEGER NOT NULL,
                capabilities_json TEXT NOT NULL,
                cleaning_summary_json TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS transactions_clean (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_id INTEGER NOT NULL,
                order_id TEXT NOT NULL,
                order_date TEXT NOT NULL,
                customer_id TEXT NOT NULL,
                customer_segment TEXT,
                customer_signup_date TEXT,
                region TEXT NOT NULL,
                product_id TEXT NOT NULL,
                product_name TEXT NOT NULL,
                category TEXT NOT NULL,
                quantity REAL NOT NULL,
                unit_price REAL NOT NULL,
                discount_pct REAL NOT NULL,
                unit_cost REAL NOT NULL,
                shipping_cost REAL NOT NULL,
                marketing_cost REAL,
                operating_overhead REAL,
                gross_revenue REAL NOT NULL,
                net_revenue REAL NOT NULL,
                total_cogs REAL NOT NULL,
                gross_profit REAL NOT NULL,
                net_profit REAL,
                inventory_on_hand REAL,
                reorder_point REAL,
                lead_time_days REAL,
                payment_method TEXT,
                order_status TEXT NOT NULL,
                is_simulated INTEGER NOT NULL DEFAULT 1,
                FOREIGN KEY(dataset_id) REFERENCES datasets(id)
            )
            """
        )
        cur.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_tx_dataset_date
            ON transactions_clean (dataset_id, order_date)
            """
        )
        cur.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_tx_dataset_region_cat
            ON transactions_clean (dataset_id, region, category)
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS simulation_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_id INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                params_json TEXT NOT NULL,
                result_json TEXT NOT NULL,
                FOREIGN KEY(dataset_id) REFERENCES datasets(id)
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def save_dataset_and_transactions(
    name: str,
    source_type: str,
    is_simulated: bool,
    uploaded_at: str,
    raw_row_count: int,
    clean_df: pd.DataFrame,
    capabilities: Dict[str, Any],
    cleaning_summary: Dict[str, Any],
) -> int:
    """Deactivate prior datasets, insert new dataset metadata, and persist cleaned rows to SQLite."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE datasets SET is_active = 0")
        cur.execute(
            """
            INSERT INTO datasets (
                name, source_type, is_simulated, uploaded_at,
                raw_row_count, clean_row_count, capabilities_json,
                cleaning_summary_json, is_active
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)
            """,
            (
                name,
                source_type,
                1 if is_simulated else 0,
                uploaded_at,
                int(raw_row_count),
                int(len(clean_df)),
                json.dumps(capabilities, default=_json_default),
                json.dumps(cleaning_summary, default=_json_default),
            ),
        )
        dataset_id = int(cur.lastrowid)

        db_df = clean_df.copy()
        db_df["dataset_id"] = dataset_id
        db_df["is_simulated"] = 1 if is_simulated else 0
        expected_cols = [
            "dataset_id",
            "order_id",
            "order_date",
            "customer_id",
            "customer_segment",
            "customer_signup_date",
            "region",
            "product_id",
            "product_name",
            "category",
            "quantity",
            "unit_price",
            "discount_pct",
            "unit_cost",
            "shipping_cost",
            "marketing_cost",
            "operating_overhead",
            "gross_revenue",
            "net_revenue",
            "total_cogs",
            "gross_profit",
            "net_profit",
            "inventory_on_hand",
            "reorder_point",
            "lead_time_days",
            "payment_method",
            "order_status",
            "is_simulated",
        ]
        for col in expected_cols:
            if col not in db_df.columns:
                db_df[col] = None
        db_df = db_df[expected_cols]
        db_df.to_sql("transactions_clean", conn, if_exists="append", index=False, chunksize=1000)
        conn.commit()
        return dataset_id
    finally:
        conn.close()


def get_active_dataset_record() -> Optional[Dict[str, Any]]:
    """Fetch the currently active dataset metadata record."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM datasets WHERE is_active = 1 ORDER BY id DESC LIMIT 1")
        row = cur.fetchone()
        if not row:
            return None
        return {
            "dataset_id": int(row["id"]),
            "name": row["name"],
            "source_type": row["source_type"],
            "is_simulated": bool(row["is_simulated"]),
            "uploaded_at": row["uploaded_at"],
            "raw_row_count": int(row["raw_row_count"]),
            "clean_row_count": int(row["clean_row_count"]),
            "capabilities": json.loads(row["capabilities_json"]),
            "cleaning_summary": json.loads(row["cleaning_summary_json"]),
        }
    finally:
        conn.close()


def load_active_transactions(
    dataset_id: int,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    region: Optional[str] = None,
    category: Optional[str] = None,
) -> pd.DataFrame:
    """Query cleaned transactions from SQLite with optional global dashboard filters."""
    conn = get_connection()
    try:
        clauses = ["dataset_id = ?"]
        params: List[Any] = [dataset_id]
        if start_date:
            clauses.append("order_date >= ?")
            params.append(start_date)
        if end_date:
            clauses.append("order_date <= ?")
            params.append(end_date)
        if region and region != "All":
            clauses.append("region = ?")
            params.append(region)
        if category and category != "All":
            clauses.append("category = ?")
            params.append(category)

        query = f"SELECT * FROM transactions_clean WHERE {' AND '.join(clauses)} ORDER BY order_date ASC"
        df = pd.read_sql_query(query, conn, params=params)
        return df
    finally:
        conn.close()


def save_simulation_run(dataset_id: int, created_at: str, params: Dict[str, Any], result: Dict[str, Any]) -> None:
    """Persist a financial simulation run for auditability."""
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO simulation_runs (dataset_id, created_at, params_json, result_json) VALUES (?, ?, ?, ?)",
            (dataset_id, created_at, json.dumps(params, default=_json_default), json.dumps(result, default=_json_default)),
        )
        conn.commit()
    finally:
        conn.close()
