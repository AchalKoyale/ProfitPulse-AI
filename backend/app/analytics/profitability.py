"""Stage 5D: Profitability, Discount Elasticity, and Margin Leakage Engine."""

from typing import Any, Dict, List
import pandas as pd

from app.utils.calculations import compute_margin_pct, safe_div


def compute_profitability_analysis(df: pd.DataFrame, capabilities: Dict[str, Any]) -> Dict[str, Any]:
    """Identify loss-making SKUs, high-margin categories, discount leakage, and profit bridge."""
    if df.empty:
        return {"empty": True}

    work = df.copy()
    has_net = bool(capabilities.get("has_full_operating_costs")) and work["net_profit"].notna().any()
    profit_col = "net_profit" if has_net else "gross_profit"

    gross_rev = float(work["gross_revenue"].sum())
    net_rev = float(work["net_revenue"].sum())
    discount_leakage = float((work["gross_revenue"] - work["net_revenue"]).sum())
    cogs = float(work["total_cogs"].sum())
    shipping = float(work["shipping_cost"].sum())
    gross_profit = float(work["gross_profit"].sum())
    marketing = float(work["marketing_cost"].sum()) if has_net else 0.0
    overhead = float(work["operating_overhead"].sum()) if has_net else 0.0
    net_profit = float(work["net_profit"].sum()) if has_net else None

    # Loss-making SKUs (aggregate profit < 0 OR gross profit < 0)
    sku_agg = (
        work.groupby(["product_id", "product_name", "category"], as_index=False)
        .agg(
            gross_revenue=("gross_revenue", "sum"),
            net_revenue=("net_revenue", "sum"),
            total_cogs=("total_cogs", "sum"),
            shipping_cost=("shipping_cost", "sum"),
            gross_profit=("gross_profit", "sum"),
            profit=(profit_col, "sum"),
            units_sold=("quantity", "sum"),
            orders=("order_id", "nunique"),
            avg_discount=("discount_pct", "mean"),
            return_count=("order_status", lambda s: int((s.str.lower() == "returned").sum())),
        )
    )
    sku_agg["profit_margin_pct"] = sku_agg.apply(
        lambda r: compute_margin_pct(float(r["profit"]), float(r["net_revenue"])), axis=1
    )
    sku_agg["discount_leakage"] = (sku_agg["gross_revenue"] - sku_agg["net_revenue"]).round(2)

    loss_making_df = sku_agg[sku_agg["profit"] < 0].sort_values("profit", ascending=True)
    # Also surface thin-margin SKUs (< 5%) if few SKUs are strictly negative
    thin_margin_df = sku_agg[(sku_agg["profit"] >= 0) & (sku_agg["profit_margin_pct"] < 8.0)].sort_values(
        "profit_margin_pct", ascending=True
    )

    def _serialize_skus(sub: pd.DataFrame) -> List[Dict[str, Any]]:
        return [
            {
                "product_id": r["product_id"],
                "product_name": r["product_name"],
                "category": r["category"],
                "net_revenue": round(float(r["net_revenue"]), 2),
                "profit": round(float(r["profit"]), 2),
                "gross_profit": round(float(r["gross_profit"]), 2),
                "profit_margin_pct": float(r["profit_margin_pct"]),
                "discount_leakage": float(r["discount_leakage"]),
                "avg_discount_pct": round(float(r["avg_discount"]) * 100.0, 2),
                "units_sold": int(r["units_sold"]),
                "return_rate_pct": round(safe_div(int(r["return_count"]), int(r["orders"]), 0.0) * 100.0, 2),
            }
            for _, r in sub.iterrows()
        ]

    # Profit Leakage from heavy discounts (>= 20%)
    heavy_disc = work[work["discount_pct"] >= 0.20]
    normal_disc = work[work["discount_pct"] < 0.20]
    heavy_disc_margin = compute_margin_pct(float(heavy_disc[profit_col].sum()), float(heavy_disc["net_revenue"].sum()))
    normal_disc_margin = compute_margin_pct(
        float(normal_disc[profit_col].sum()), float(normal_disc["net_revenue"].sum())
    )
    loss_order_count = int((work[profit_col] < 0).sum())
    loss_order_total = float(work.loc[work[profit_col] < 0, profit_col].sum())

    # Profit Waterfall Breakdown
    waterfall = [
        {"stage": "Gross Revenue", "amount": round(gross_rev, 2), "type": "total"},
        {"stage": "Discount Leakage", "amount": round(-discount_leakage, 2), "type": "deduction"},
        {"stage": "Net Revenue", "amount": round(net_rev, 2), "type": "subtotal"},
        {"stage": "COGS", "amount": round(-cogs, 2), "type": "deduction"},
        {"stage": "Shipping & Returns", "amount": round(-shipping, 2), "type": "deduction"},
        {"stage": "Gross Profit", "amount": round(gross_profit, 2), "type": "subtotal"},
    ]
    if has_net:
        waterfall.extend(
            [
                {"stage": "Marketing Spend", "amount": round(-marketing, 2), "type": "deduction"},
                {"stage": "Operating Overhead", "amount": round(-overhead, 2), "type": "deduction"},
                {"stage": "Net Profit", "amount": round(float(net_profit), 2), "type": "total"},
            ]
        )

    # Category profitability ranking
    cat_df = (
        work.groupby("category", as_index=False)
        .agg(
            net_revenue=("net_revenue", "sum"),
            gross_profit=("gross_profit", "sum"),
            profit=(profit_col, "sum"),
            discount_given=("gross_revenue", "sum"),
            avg_discount=("discount_pct", "mean"),
        )
    )
    cat_df["discount_given"] = cat_df["discount_given"] - cat_df["net_revenue"]
    cat_df["margin_pct"] = cat_df.apply(
        lambda r: compute_margin_pct(float(r["profit"]), float(r["net_revenue"])), axis=1
    )
    cat_df = cat_df.sort_values("margin_pct", ascending=False)

    return {
        "empty": False,
        "profit_basis": "Net Profit" if has_net else "Gross Profit",
        "summary": {
            "gross_revenue": round(gross_rev, 2),
            "discount_leakage": round(discount_leakage, 2),
            "discount_leakage_pct_of_gross": round(safe_div(discount_leakage, gross_rev, 0.0) * 100.0, 2),
            "net_revenue": round(net_rev, 2),
            "gross_profit": round(gross_profit, 2),
            "net_profit": round(float(net_profit), 2) if net_profit is not None else None,
            "loss_making_sku_count": int(len(loss_making_df)),
            "loss_making_order_count": loss_order_count,
            "loss_making_order_pct": round(safe_div(loss_order_count, len(work), 0.0) * 100.0, 2),
            "total_loss_order_leakage": round(abs(loss_order_total), 2),
            "heavy_discount_margin_pct": heavy_disc_margin,
            "low_discount_margin_pct": normal_disc_margin,
            "margin_spread_bps": round((normal_disc_margin - heavy_disc_margin) * 100.0, 0),
        },
        "waterfall": waterfall,
        "loss_making_skus": _serialize_skus(loss_making_df),
        "thin_margin_skus": _serialize_skus(thin_margin_df.head(10)),
        "top_profit_skus": _serialize_skus(sku_agg.sort_values("profit", ascending=False).head(10)),
        "category_margin_ranking": [
            {
                "category": r["category"],
                "net_revenue": round(float(r["net_revenue"]), 2),
                "profit": round(float(r["profit"]), 2),
                "margin_pct": float(r["margin_pct"]),
                "discount_given": round(float(r["discount_given"]), 2),
                "avg_discount_pct": round(float(r["avg_discount"]) * 100.0, 2),
            }
            for _, r in cat_df.iterrows()
        ],
    }
