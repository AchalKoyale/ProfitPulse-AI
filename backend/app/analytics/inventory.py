"""Stage 5E: Inventory Optimization & Stockout Risk Engine."""

from typing import Any, Dict, List
import pandas as pd

from app.utils.calculations import safe_div


def compute_inventory_analysis(df: pd.DataFrame, capabilities: Dict[str, Any]) -> Dict[str, Any]:
    """Identify slow-moving SKUs, stockout risks, and replenishment actions when inventory data exists."""
    if df.empty:
        return {"available": False, "reason": "No transactions available."}

    if not capabilities.get("has_inventory_data") or not df["inventory_on_hand"].notna().any():
        return {
            "available": False,
            "reason": (
                "The active dataset does not include inventory_on_hand stock levels. "
                "Upload a dataset with stock quantities to unlock stockout risk and days-of-supply analysis."
            ),
        }

    work = df[df["order_status"].str.lower() != "cancelled"].copy()
    work["order_dt"] = pd.to_datetime(work["order_date"])
    span_days = max(30, int((work["order_dt"].max() - work["order_dt"].min()).days) + 1)

    has_reorder = "reorder_point" in work.columns and work["reorder_point"].notna().any()
    has_lead = "lead_time_days" in work.columns and work["lead_time_days"].notna().any()

    sku_df = work.groupby(["product_id", "product_name", "category"], as_index=False).agg(
        units_sold=("quantity", "sum"),
        net_revenue=("net_revenue", "sum"),
        gross_profit=("gross_profit", "sum"),
        unit_cost=("unit_cost", "mean"),
        inventory_on_hand=("inventory_on_hand", "last"),
        reorder_point=("reorder_point", "last") if has_reorder else ("inventory_on_hand", lambda _: 20.0),
        lead_time_days=("lead_time_days", "last") if has_lead else ("inventory_on_hand", lambda _: 10.0),
    )

    sku_df["reorder_point"] = sku_df["reorder_point"].fillna(20.0)
    sku_df["lead_time_days"] = sku_df["lead_time_days"].fillna(10.0)
    sku_df["daily_velocity"] = sku_df["units_sold"] / float(span_days)
    sku_df["days_of_supply"] = sku_df.apply(
        lambda r: round(r["inventory_on_hand"] / r["daily_velocity"], 1) if r["daily_velocity"] > 0 else 999.0,
        axis=1,
    )
    sku_df["stock_value"] = (sku_df["inventory_on_hand"] * sku_df["unit_cost"]).round(2)
    sku_df["annual_turnover"] = sku_df.apply(
        lambda r: round(safe_div((r["units_sold"] * (365.0 / span_days)), max(r["inventory_on_hand"], 1.0), 0.0), 2),
        axis=1,
    )

    def _classify_status(row: pd.Series) -> str:
        dos = float(row["days_of_supply"])
        inv = float(row["inventory_on_hand"])
        rop = float(row["reorder_point"])
        lead = float(row["lead_time_days"])
        if inv <= rop or dos <= max(14.0, lead * 1.4):
            return "Stockout Risk"
        if dos > 120.0:
            return "Slow-Moving / Overstock"
        return "Healthy"

    def _recommend_action(row: pd.Series) -> str:
        status = row["inventory_status"]
        vel = float(row["daily_velocity"])
        inv = float(row["inventory_on_hand"])
        lead = float(row["lead_time_days"])
        if status == "Stockout Risk":
            target_units = max(10, int(round(vel * (lead + 45) - inv)))
            return f"Expedite PO for ~{target_units} units immediately (cover {int(lead)}+45d demand)."
        if status == "Slow-Moving / Overstock":
            excess = max(0, int(round(inv - vel * 75)))
            return f"Bundle or run targeted clearance on ~{excess} excess units to release working capital."
        return "Maintain automated reorder point replenishment."

    sku_df["inventory_status"] = sku_df.apply(_classify_status, axis=1)
    sku_df["recommended_action"] = sku_df.apply(_recommend_action, axis=1)

    stockout_df = sku_df[sku_df["inventory_status"] == "Stockout Risk"].sort_values("days_of_supply", ascending=True)
    slow_df = sku_df[sku_df["inventory_status"] == "Slow-Moving / Overstock"].sort_values(
        "stock_value", ascending=False
    )

    def _serialize(sub: pd.DataFrame) -> List[Dict[str, Any]]:
        return [
            {
                "product_id": r["product_id"],
                "product_name": r["product_name"],
                "category": r["category"],
                "inventory_on_hand": int(r["inventory_on_hand"]),
                "reorder_point": int(r["reorder_point"]),
                "lead_time_days": int(r["lead_time_days"]),
                "units_sold": int(r["units_sold"]),
                "daily_velocity": round(float(r["daily_velocity"]), 2),
                "days_of_supply": float(r["days_of_supply"]),
                "stock_value": float(r["stock_value"]),
                "annual_turnover": float(r["annual_turnover"]),
                "inventory_status": r["inventory_status"],
                "recommended_action": r["recommended_action"],
            }
            for _, r in sub.iterrows()
        ]

    excess_capital = float(slow_df["stock_value"].sum())
    at_risk_rev = float(stockout_df["net_revenue"].sum())

    return {
        "available": True,
        "observation_days": span_days,
        "summary": {
            "total_skus": int(len(sku_df)),
            "total_units_on_hand": int(sku_df["inventory_on_hand"].sum()),
            "total_stock_value": round(float(sku_df["stock_value"].sum()), 2),
            "stockout_risk_count": int(len(stockout_df)),
            "slow_moving_count": int(len(slow_df)),
            "healthy_count": int((sku_df["inventory_status"] == "Healthy").sum()),
            "overstock_capital_locked": round(excess_capital, 2),
            "stockout_revenue_exposed": round(at_risk_rev, 2),
        },
        "stockout_risk_skus": _serialize(stockout_df),
        "slow_moving_skus": _serialize(slow_df),
        "all_skus": _serialize(sku_df.sort_values("days_of_supply", ascending=True)),
    }
