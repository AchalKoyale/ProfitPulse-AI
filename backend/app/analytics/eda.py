"""Stage 4: Exploratory Data Analysis (EDA) & Executive KPI Engine.

Computes all 8 required Dashboard KPI cards and all 10 required EDA dimensions:
1. Sales trends
2. Revenue growth
3. Profit and profit margins
4. Product performance
5. Category performance
6. Customer purchasing patterns
7. Regional performance
8. Discount impact
9. Monthly and seasonal trends
10. Inventory efficiency
"""

from typing import Any, Dict, List
import numpy as np
import pandas as pd

from app.utils.calculations import compute_margin_pct, growth_pct, round_currency, safe_div


def compute_eda_and_kpis(df: pd.DataFrame, capabilities: Dict[str, Any]) -> Dict[str, Any]:
    """Compute filtered KPIs and all 10 EDA breakdown views from cleaned transactions."""
    if df.empty:
        return {
            "empty": True,
            "kpis": {},
            "filter_options": {"regions": [], "categories": [], "min_date": None, "max_date": None},
        }

    work = df.copy()
    work["order_dt"] = pd.to_datetime(work["order_date"])
    work["year_month"] = work["order_dt"].dt.to_period("M").astype(str)
    work["month_num"] = work["order_dt"].dt.month
    work["month_name"] = work["order_dt"].dt.strftime("%b")
    work["quarter"] = work["order_dt"].dt.to_period("Q").astype(str)
    work["day_of_week"] = work["order_dt"].dt.day_name()

    has_net = bool(capabilities.get("has_full_operating_costs")) and work["net_profit"].notna().any()
    profit_col = "net_profit" if has_net else "gross_profit"
    profit_label = "Net Profit" if has_net else "Gross Profit (Operating Costs Incomplete)"

    # ------------------------------------------------------------------
    # KPI CARDS (8 Required Metrics)
    # ------------------------------------------------------------------
    total_revenue = float(work["net_revenue"].sum())
    gross_revenue = float(work["gross_revenue"].sum())
    total_gross_profit = float(work["gross_profit"].sum())
    total_net_profit = float(work["net_profit"].sum()) if has_net else None
    headline_profit = total_net_profit if has_net else total_gross_profit
    profit_margin = compute_margin_pct(headline_profit, total_revenue)
    gross_margin = compute_margin_pct(total_gross_profit, total_revenue)

    active_orders_df = work[work["order_status"].str.lower() != "cancelled"]
    total_orders = int(work["order_id"].nunique())
    valid_order_count = int(active_orders_df["order_id"].nunique()) or 1
    aov = round(safe_div(total_revenue, valid_order_count, 0.0), 2)

    cust_orders = active_orders_df.groupby("customer_id")["order_id"].nunique()
    total_customers = int(len(cust_orders))
    repeat_customers = int((cust_orders >= 2).sum())
    retention_rate = round(safe_div(repeat_customers, total_customers, 0.0) * 100.0, 2)

    # Revenue Growth: compare latest half of selected window vs prior half (by monthly periods)
    monthly_rev = (
        work.groupby("year_month", as_index=False)
        .agg(
            net_revenue=("net_revenue", "sum"),
            gross_revenue=("gross_revenue", "sum"),
            gross_profit=("gross_profit", "sum"),
            net_profit=("net_profit", "sum") if has_net else ("gross_profit", "sum"),
            orders=("order_id", "nunique"),
            units=("quantity", "sum"),
            avg_discount=("discount_pct", "mean"),
        )
        .sort_values("year_month")
    )
    if not has_net:
        monthly_rev["net_profit"] = None

    rev_growth_pct = 0.0
    if len(monthly_rev) >= 2:
        mid = len(monthly_rev) // 2
        prior_half = float(monthly_rev.iloc[:mid]["net_revenue"].sum())
        recent_half = float(monthly_rev.iloc[mid:]["net_revenue"].sum())
        rev_growth_pct = growth_pct(recent_half, prior_half)

    # At-risk customers: inactive > 90 days from max date OR avg discount >= 25% with <= 2 orders
    max_dt = work["order_dt"].max()
    cust_summary = work.groupby("customer_id", as_index=False).agg(
        last_order=("order_dt", "max"),
        order_count=("order_id", "nunique"),
        total_spend=("net_revenue", "sum"),
        avg_disc=("discount_pct", "mean"),
    )
    cust_summary["recency_days"] = (max_dt - cust_summary["last_order"]).dt.days
    at_risk_mask = (cust_summary["recency_days"] > 90) | (
        (cust_summary["order_count"] == 1) & (cust_summary["avg_disc"] >= 0.25)
    )
    at_risk_count = int(at_risk_mask.sum())

    kpis = {
        "total_revenue": round_currency(total_revenue),
        "gross_revenue": round_currency(gross_revenue),
        "total_profit": round_currency(headline_profit),
        "total_gross_profit": round_currency(total_gross_profit),
        "total_net_profit": round_currency(total_net_profit),
        "profit_basis": profit_label,
        "profit_margin_pct": profit_margin,
        "gross_margin_pct": gross_margin,
        "total_orders": total_orders,
        "average_order_value": aov,
        "customer_retention_pct": retention_rate,
        "revenue_growth_pct": rev_growth_pct,
        "at_risk_customers": at_risk_count,
        "total_customers": total_customers,
        "avg_discount_pct": round(float(work["discount_pct"].mean()) * 100.0, 2),
        "return_rate_pct": round(
            safe_div((work["order_status"].str.lower() == "returned").sum(), len(work), 0.0) * 100.0, 2
        ),
    }

    # ------------------------------------------------------------------
    # 1, 2, 3: Monthly Sales Trends, Revenue Growth, Profit & Margin
    # ------------------------------------------------------------------
    monthly_records: List[Dict[str, Any]] = []
    prev_rev = None
    for _, row in monthly_rev.iterrows():
        rev = float(row["net_revenue"])
        gp = float(row["gross_profit"])
        np_val = float(row["net_profit"]) if has_net and pd.notna(row["net_profit"]) else None
        p_used = np_val if has_net else gp
        mom_growth = growth_pct(rev, prev_rev) if prev_rev is not None else 0.0
        prev_rev = rev
        monthly_records.append(
            {
                "year_month": row["year_month"],
                "net_revenue": round(rev, 2),
                "gross_revenue": round(float(row["gross_revenue"]), 2),
                "gross_profit": round(gp, 2),
                "net_profit": round(np_val, 2) if np_val is not None else None,
                "profit_margin_pct": compute_margin_pct(p_used, rev),
                "gross_margin_pct": compute_margin_pct(gp, rev),
                "mom_growth_pct": mom_growth,
                "orders": int(row["orders"]),
                "units": int(row["units"]),
                "avg_discount_pct": round(float(row["avg_discount"]) * 100.0, 2),
            }
        )

    # ------------------------------------------------------------------
    # 4. Product Performance
    # ------------------------------------------------------------------
    prod_agg = (
        work.groupby(["product_id", "product_name", "category"], as_index=False)
        .agg(
            net_revenue=("net_revenue", "sum"),
            gross_revenue=("gross_revenue", "sum"),
            gross_profit=("gross_profit", "sum"),
            profit=(profit_col, "sum"),
            units_sold=("quantity", "sum"),
            orders=("order_id", "nunique"),
            avg_discount=("discount_pct", "mean"),
            return_count=("order_status", lambda s: int((s.str.lower() == "returned").sum())),
        )
        .sort_values("net_revenue", ascending=False)
    )
    product_records = []
    for _, row in prod_agg.iterrows():
        rev = float(row["net_revenue"])
        prof = float(row["profit"])
        product_records.append(
            {
                "product_id": row["product_id"],
                "product_name": row["product_name"],
                "category": row["category"],
                "net_revenue": round(rev, 2),
                "gross_profit": round(float(row["gross_profit"]), 2),
                "profit": round(prof, 2),
                "profit_margin_pct": compute_margin_pct(prof, rev),
                "units_sold": int(row["units_sold"]),
                "orders": int(row["orders"]),
                "avg_discount_pct": round(float(row["avg_discount"]) * 100.0, 2),
                "return_rate_pct": round(safe_div(int(row["return_count"]), int(row["orders"]), 0.0) * 100.0, 2),
            }
        )

    # ------------------------------------------------------------------
    # 5. Category Performance
    # ------------------------------------------------------------------
    cat_agg = (
        work.groupby("category", as_index=False)
        .agg(
            net_revenue=("net_revenue", "sum"),
            gross_revenue=("gross_revenue", "sum"),
            gross_profit=("gross_profit", "sum"),
            profit=(profit_col, "sum"),
            units_sold=("quantity", "sum"),
            orders=("order_id", "nunique"),
            avg_discount=("discount_pct", "mean"),
            return_count=("order_status", lambda s: int((s.str.lower() == "returned").sum())),
        )
        .sort_values("net_revenue", ascending=False)
    )
    category_records = []
    for _, row in cat_agg.iterrows():
        rev = float(row["net_revenue"])
        prof = float(row["profit"])
        category_records.append(
            {
                "category": row["category"],
                "net_revenue": round(rev, 2),
                "revenue_share_pct": round(safe_div(rev, total_revenue, 0.0) * 100.0, 2),
                "gross_profit": round(float(row["gross_profit"]), 2),
                "profit": round(prof, 2),
                "profit_margin_pct": compute_margin_pct(prof, rev),
                "units_sold": int(row["units_sold"]),
                "orders": int(row["orders"]),
                "avg_discount_pct": round(float(row["avg_discount"]) * 100.0, 2),
                "return_rate_pct": round(safe_div(int(row["return_count"]), int(row["orders"]), 0.0) * 100.0, 2),
            }
        )

    # ------------------------------------------------------------------
    # 6. Customer Purchasing Patterns (by Segment, Frequency & Payment)
    # ------------------------------------------------------------------
    seg_agg = (
        work.groupby("customer_segment", as_index=False)
        .agg(
            customers=("customer_id", "nunique"),
            orders=("order_id", "nunique"),
            net_revenue=("net_revenue", "sum"),
            profit=(profit_col, "sum"),
            avg_discount=("discount_pct", "mean"),
        )
        .sort_values("net_revenue", ascending=False)
    )
    segment_records = [
        {
            "segment": row["customer_segment"],
            "customers": int(row["customers"]),
            "orders": int(row["orders"]),
            "orders_per_customer": round(safe_div(int(row["orders"]), int(row["customers"]), 0.0), 2),
            "net_revenue": round(float(row["net_revenue"]), 2),
            "profit": round(float(row["profit"]), 2),
            "profit_margin_pct": compute_margin_pct(float(row["profit"]), float(row["net_revenue"])),
            "avg_order_value": round(safe_div(float(row["net_revenue"]), int(row["orders"]), 0.0), 2),
            "avg_discount_pct": round(float(row["avg_discount"]) * 100.0, 2),
        }
        for _, row in seg_agg.iterrows()
    ]

    pay_agg = (
        work.groupby("payment_method", as_index=False)
        .agg(
            orders=("order_id", "nunique"),
            net_revenue=("net_revenue", "sum"),
            return_count=("order_status", lambda s: int((s.str.lower() == "returned").sum())),
        )
        .sort_values("orders", ascending=False)
    )
    payment_records = [
        {
            "payment_method": row["payment_method"],
            "orders": int(row["orders"]),
            "net_revenue": round(float(row["net_revenue"]), 2),
            "return_rate_pct": round(safe_div(int(row["return_count"]), int(row["orders"]), 0.0) * 100.0, 2),
        }
        for _, row in pay_agg.iterrows()
    ]

    # Purchase frequency distribution
    freq_bins = pd.cut(cust_orders, bins=[0, 1, 2, 4, 7, 999], labels=["1 Order", "2 Orders", "3-4 Orders", "5-7 Orders", "8+ Orders"])
    freq_dist = freq_bins.value_counts().sort_index()
    frequency_distribution = [{"bucket": str(k), "customers": int(v)} for k, v in freq_dist.items()]

    # ------------------------------------------------------------------
    # 7. Regional Performance
    # ------------------------------------------------------------------
    reg_agg = (
        work.groupby("region", as_index=False)
        .agg(
            net_revenue=("net_revenue", "sum"),
            gross_profit=("gross_profit", "sum"),
            profit=(profit_col, "sum"),
            shipping_cost=("shipping_cost", "sum"),
            orders=("order_id", "nunique"),
            customers=("customer_id", "nunique"),
            avg_discount=("discount_pct", "mean"),
            return_count=("order_status", lambda s: int((s.str.lower() == "returned").sum())),
        )
        .sort_values("net_revenue", ascending=False)
    )
    regional_records = []
    for _, row in reg_agg.iterrows():
        rev = float(row["net_revenue"])
        prof = float(row["profit"])
        regional_records.append(
            {
                "region": row["region"],
                "net_revenue": round(rev, 2),
                "revenue_share_pct": round(safe_div(rev, total_revenue, 0.0) * 100.0, 2),
                "gross_profit": round(float(row["gross_profit"]), 2),
                "profit": round(prof, 2),
                "profit_margin_pct": compute_margin_pct(prof, rev),
                "shipping_pct_of_rev": round(safe_div(float(row["shipping_cost"]), rev, 0.0) * 100.0, 2),
                "orders": int(row["orders"]),
                "customers": int(row["customers"]),
                "avg_discount_pct": round(float(row["avg_discount"]) * 100.0, 2),
                "return_rate_pct": round(safe_div(int(row["return_count"]), int(row["orders"]), 0.0) * 100.0, 2),
            }
        )

    # ------------------------------------------------------------------
    # 8. Discount Impact Analysis
    # ------------------------------------------------------------------
    work["discount_band"] = pd.cut(
        work["discount_pct"] * 100.0,
        bins=[-0.01, 0.01, 10.0, 20.0, 30.0, 100.0],
        labels=["0% (No Discount)", "1-10%", "10-20%", "20-30%", "30%+ (Heavy)"],
    )
    disc_agg = (
        work.groupby("discount_band", observed=False, as_index=False)
        .agg(
            orders=("order_id", "nunique"),
            gross_revenue=("gross_revenue", "sum"),
            net_revenue=("net_revenue", "sum"),
            profit=(profit_col, "sum"),
            return_count=("order_status", lambda s: int((s.str.lower() == "returned").sum())),
        )
    )
    discount_records = []
    for _, row in disc_agg.iterrows():
        rev = float(row["net_revenue"])
        prof = float(row["profit"])
        discount_records.append(
            {
                "discount_band": str(row["discount_band"]),
                "orders": int(row["orders"]),
                "gross_revenue": round(float(row["gross_revenue"]), 2),
                "net_revenue": round(rev, 2),
                "discount_given": round(float(row["gross_revenue"]) - rev, 2),
                "profit": round(prof, 2),
                "profit_margin_pct": compute_margin_pct(prof, rev),
                "return_rate_pct": round(safe_div(int(row["return_count"]), int(row["orders"]), 0.0) * 100.0, 2),
            }
        )

    # ------------------------------------------------------------------
    # 9. Seasonal & Day-of-Week Trends
    # ------------------------------------------------------------------
    seasonal_agg = (
        work.groupby(["month_num", "month_name"], as_index=False)
        .agg(net_revenue=("net_revenue", "sum"), profit=(profit_col, "sum"), orders=("order_id", "nunique"))
        .sort_values("month_num")
    )
    seasonal_records = [
        {
            "month_num": int(row["month_num"]),
            "month": row["month_name"],
            "net_revenue": round(float(row["net_revenue"]), 2),
            "profit": round(float(row["profit"]), 2),
            "profit_margin_pct": compute_margin_pct(float(row["profit"]), float(row["net_revenue"])),
            "orders": int(row["orders"]),
        }
        for _, row in seasonal_agg.iterrows()
    ]

    dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    dow_agg = work.groupby("day_of_week", as_index=False).agg(
        net_revenue=("net_revenue", "sum"), orders=("order_id", "nunique")
    )
    dow_agg["sort_idx"] = dow_agg["day_of_week"].map({d: i for i, d in enumerate(dow_order)})
    dow_agg = dow_agg.sort_values("sort_idx")
    dow_records = [
        {"day": row["day_of_week"], "net_revenue": round(float(row["net_revenue"]), 2), "orders": int(row["orders"])}
        for _, row in dow_agg.iterrows()
    ]

    # ------------------------------------------------------------------
    # 10. Inventory Efficiency Summary (if available)
    # ------------------------------------------------------------------
    inventory_efficiency: Dict[str, Any] = {"available": False, "reason": "Inventory columns not present in dataset."}
    if capabilities.get("has_inventory_data") and work["inventory_on_hand"].notna().any():
        span_days = max(30, (work["order_dt"].max() - work["order_dt"].min()).days + 1)
        inv_sku = work.groupby(["product_id", "product_name", "category"], as_index=False).agg(
            units_sold=("quantity", "sum"),
            inventory_on_hand=("inventory_on_hand", "last"),
            unit_cost=("unit_cost", "mean"),
        )
        inv_sku["daily_velocity"] = inv_sku["units_sold"] / span_days
        inv_sku["days_of_supply"] = inv_sku.apply(
            lambda r: round(r["inventory_on_hand"] / r["daily_velocity"], 1) if r["daily_velocity"] > 0 else 999.0,
            axis=1,
        )
        inv_sku["stock_value"] = inv_sku["inventory_on_hand"] * inv_sku["unit_cost"]
        inventory_efficiency = {
            "available": True,
            "total_skus": int(len(inv_sku)),
            "total_inventory_units": int(inv_sku["inventory_on_hand"].sum()),
            "total_inventory_value": round(float(inv_sku["stock_value"].sum()), 2),
            "avg_days_of_supply": round(float(inv_sku["days_of_supply"].clip(upper=365).mean()), 1),
            "slow_moving_sku_count": int((inv_sku["days_of_supply"] > 120).sum()),
            "stockout_risk_sku_count": int((inv_sku["days_of_supply"] < 21).sum()),
        }

    return {
        "empty": False,
        "kpis": kpis,
        "monthly_trends": monthly_records,
        "product_performance": product_records,
        "category_performance": category_records,
        "customer_segments": segment_records,
        "payment_methods": payment_records,
        "frequency_distribution": frequency_distribution,
        "regional_performance": regional_records,
        "discount_impact": discount_records,
        "seasonal_trends": seasonal_records,
        "day_of_week_trends": dow_records,
        "inventory_efficiency": inventory_efficiency,
    }
