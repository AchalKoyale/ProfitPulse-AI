"""Stage 5A: RFM Customer Segmentation Engine.

Computes Recency, Frequency, and Monetary metrics per customer, scores customers
into quintiles (1-5), assigns actionable lifecycle segments, and highlights
high-value champions and at-risk revenue cohorts.
"""

from typing import Any, Dict
import numpy as np
import pandas as pd

from app.utils.calculations import safe_div


def _assign_rfm_segment(r_score: int, f_score: int, m_score: int) -> str:
    """Assign an interpretable business segment from 1-5 R/F/M scores."""
    if r_score >= 4 and f_score >= 4 and m_score >= 4:
        return "Champions"
    if r_score >= 3 and f_score >= 3 and m_score >= 3:
        return "Loyal Customers"
    if r_score >= 4 and f_score <= 2:
        return "Recent / Potential Loyalists"
    if r_score <= 2 and f_score >= 3 and m_score >= 3:
        return "At Risk (High Value)"
    if r_score <= 2 and f_score >= 2:
        return "Need Attention / Slipping"
    if r_score <= 2 and f_score == 1:
        return "Hibernating / Lost"
    return "Promising"


def _safe_qcut_score(series: pd.Series, ascending: bool = True) -> pd.Series:
    """Score a series into 1..5 quintiles safely even when ties collapse bin edges."""
    if series.nunique() <= 1:
        return pd.Series(3, index=series.index, dtype=int)
    ranked = series.rank(method="first", ascending=ascending)
    try:
        bins = pd.qcut(ranked, q=5, labels=[1, 2, 3, 4, 5])
        return bins.astype(int)
    except ValueError:
        return pd.Series(3, index=series.index, dtype=int)


def compute_rfm_segmentation(df: pd.DataFrame, capabilities: Dict[str, Any]) -> Dict[str, Any]:
    """Perform RFM segmentation on active customer orders."""
    if df.empty:
        return {"available": False, "reason": "No transactions available after filtering."}

    work = df[df["order_status"].str.lower() != "cancelled"].copy()
    if work.empty or work["customer_id"].nunique() < 5:
        return {
            "available": False,
            "reason": "At least 5 distinct customers are required for meaningful RFM quintile segmentation.",
        }

    has_net = bool(capabilities.get("has_full_operating_costs")) and work["net_profit"].notna().any()
    profit_col = "net_profit" if has_net else "gross_profit"

    work["order_dt"] = pd.to_datetime(work["order_date"])
    ref_date = work["order_dt"].max() + pd.Timedelta(days=1)

    rfm = work.groupby("customer_id", as_index=False).agg(
        last_order=("order_dt", "max"),
        first_order=("order_dt", "min"),
        frequency=("order_id", "nunique"),
        monetary=("net_revenue", "sum"),
        profit=(profit_col, "sum"),
        avg_discount=("discount_pct", "mean"),
        region=("region", "last"),
        customer_segment=("customer_segment", "last"),
    )
    rfm["recency_days"] = (ref_date - rfm["last_order"]).dt.days
    rfm["tenure_days"] = (rfm["last_order"] - rfm["first_order"]).dt.days

    # Higher R score = MORE recent (smaller recency_days)
    rfm["r_score"] = _safe_qcut_score(rfm["recency_days"], ascending=False)
    rfm["f_score"] = _safe_qcut_score(rfm["frequency"], ascending=True)
    rfm["m_score"] = _safe_qcut_score(rfm["monetary"], ascending=True)
    rfm["rfm_score"] = rfm["r_score"] + rfm["f_score"] + rfm["m_score"]

    rfm["segment"] = rfm.apply(
        lambda row: _assign_rfm_segment(int(row["r_score"]), int(row["f_score"]), int(row["m_score"])),
        axis=1,
    )

    total_rev = float(rfm["monetary"].sum())
    total_cust = int(len(rfm))

    seg_summary_df = (
        rfm.groupby("segment", as_index=False)
        .agg(
            customers=("customer_id", "count"),
            total_revenue=("monetary", "sum"),
            total_profit=("profit", "sum"),
            avg_recency_days=("recency_days", "mean"),
            avg_frequency=("frequency", "mean"),
            avg_monetary=("monetary", "mean"),
            avg_discount=("avg_discount", "mean"),
        )
        .sort_values("total_revenue", ascending=False)
    )
    segment_summary = [
        {
            "segment": row["segment"],
            "customers": int(row["customers"]),
            "customer_share_pct": round(safe_div(int(row["customers"]), total_cust, 0.0) * 100.0, 2),
            "total_revenue": round(float(row["total_revenue"]), 2),
            "revenue_share_pct": round(safe_div(float(row["total_revenue"]), total_rev, 0.0) * 100.0, 2),
            "total_profit": round(float(row["total_profit"]), 2),
            "avg_recency_days": round(float(row["avg_recency_days"]), 1),
            "avg_frequency": round(float(row["avg_frequency"]), 2),
            "avg_monetary": round(float(row["avg_monetary"]), 2),
            "avg_discount_pct": round(float(row["avg_discount"]) * 100.0, 2),
        }
        for _, row in seg_summary_df.iterrows()
    ]

    # Top High-Value Champions & Loyalists
    high_value_df = (
        rfm[rfm["segment"].isin(["Champions", "Loyal Customers"])]
        .sort_values("monetary", ascending=False)
        .head(20)
    )
    high_value_customers = [
        {
            "customer_id": r["customer_id"],
            "segment": r["segment"],
            "region": r["region"],
            "recency_days": int(r["recency_days"]),
            "frequency": int(r["frequency"]),
            "monetary": round(float(r["monetary"]), 2),
            "profit": round(float(r["profit"]), 2),
            "avg_discount_pct": round(float(r["avg_discount"]) * 100.0, 1),
            "rfm_code": f"{int(r['r_score'])}-{int(r['f_score'])}-{int(r['m_score'])}",
        }
        for _, r in high_value_df.iterrows()
    ]

    # Priority At-Risk Customers (high historical spend, slipping recency)
    at_risk_df = (
        rfm[rfm["segment"].isin(["At Risk (High Value)", "Need Attention / Slipping", "Hibernating / Lost"])]
        .sort_values("monetary", ascending=False)
        .head(25)
    )
    at_risk_customers = [
        {
            "customer_id": r["customer_id"],
            "segment": r["segment"],
            "region": r["region"],
            "recency_days": int(r["recency_days"]),
            "frequency": int(r["frequency"]),
            "monetary": round(float(r["monetary"]), 2),
            "profit": round(float(r["profit"]), 2),
            "avg_discount_pct": round(float(r["avg_discount"]) * 100.0, 1),
            "rfm_code": f"{int(r['r_score'])}-{int(r['f_score'])}-{int(r['m_score'])}",
        }
        for _, r in at_risk_df.iterrows()
    ]

    # Sample scatter points (capped to 400 for clean frontend rendering)
    scatter_sample = rfm.sample(n=min(400, len(rfm)), random_state=42)
    customer_points = [
        {
            "customer_id": r["customer_id"],
            "segment": r["segment"],
            "recency_days": int(r["recency_days"]),
            "frequency": int(r["frequency"]),
            "monetary": round(float(r["monetary"]), 2),
        }
        for _, r in scatter_sample.iterrows()
    ]

    # CLV availability check (requires multi-period customer activity)
    avg_freq = float(rfm["frequency"].mean())
    avg_order_val = safe_div(total_rev, float(rfm["frequency"].sum()), 0.0)
    span_months = max(1.0, (work["order_dt"].max() - work["order_dt"].min()).days / 30.4)
    has_clv_data = bool(span_months >= 3.0 and (rfm["frequency"] >= 2).sum() >= 10)
    estimated_clv = None
    if has_clv_data:
        avg_margin_ratio = safe_div(float(rfm["profit"].sum()), total_rev, 0.0)
        # Historical realized 12-month annualized gross/net profit per customer
        annual_factor = 12.0 / span_months
        estimated_clv = round(float(rfm["monetary"].mean()) * annual_factor * max(avg_margin_ratio, 0.05) * 1.5, 2)

    return {
        "available": True,
        "total_customers": total_cust,
        "segment_summary": segment_summary,
        "high_value_customers": high_value_customers,
        "at_risk_customers": at_risk_customers,
        "customer_scatter": customer_points,
        "clv_available": has_clv_data,
        "avg_historical_clv": estimated_clv,
        "avg_customer_spend": round(float(rfm["monetary"].mean()), 2),
        "avg_orders_per_customer": round(avg_freq, 2),
        "avg_order_value": round(avg_order_val, 2),
    }
