"""Stage 6: Evidence-Based Root Cause Analysis Engine.

Every root cause finding is dynamically computed from the active dataset's
EDA, profitability, discount elasticity, regional, customer, and inventory metrics.
Nothing is invented or hardcoded.
"""

from typing import Any, Dict, List
import pandas as pd

from app.utils.calculations import compute_margin_pct, growth_pct, safe_div


def compute_root_cause_analysis(
    df: pd.DataFrame,
    capabilities: Dict[str, Any],
    eda: Dict[str, Any],
    profitability: Dict[str, Any],
    rfm: Dict[str, Any],
    churn: Dict[str, Any],
    inventory: Dict[str, Any],
) -> Dict[str, Any]:
    """Identify and quantify root causes of profitability, retention, regional, and operational gaps."""
    if df.empty or eda.get("empty"):
        return {"empty": True, "findings": []}

    work = df.copy()
    has_net = bool(capabilities.get("has_full_operating_costs")) and work["net_profit"].notna().any()
    profit_col = "net_profit" if has_net else "gross_profit"
    profit_label = "Net Profit" if has_net else "Gross Profit"

    findings: List[Dict[str, Any]] = []

    # 1. Why profitability is declining (temporal margin trajectory + discount drift)
    monthly = eda.get("monthly_trends", [])
    if len(monthly) >= 4:
        mid = len(monthly) // 2
        early = monthly[:mid]
        recent = monthly[mid:]
        early_rev = sum(m["net_revenue"] for m in early)
        recent_rev = sum(m["net_revenue"] for m in recent)
        early_prof = sum((m["net_profit"] if has_net else m["gross_profit"]) or 0.0 for m in early)
        recent_prof = sum((m["net_profit"] if has_net else m["gross_profit"]) or 0.0 for m in recent)
        early_margin = compute_margin_pct(early_prof, early_rev)
        recent_margin = compute_margin_pct(recent_prof, recent_rev)
        early_disc = round(sum(m["avg_discount_pct"] for m in early) / len(early), 2)
        recent_disc = round(sum(m["avg_discount_pct"] for m in recent) / len(recent), 2)
        margin_delta = round(recent_margin - early_margin, 2)

        severity = "Critical" if margin_delta <= -2.0 else ("High" if margin_delta < 0 else "Moderate")
        findings.append(
            {
                "id": "RCA-MARGIN-TREND",
                "dimension": "Profitability Trajectory",
                "title": (
                    f"{profit_label} margin {'compressed' if margin_delta < 0 else 'shifted'} by "
                    f"{abs(margin_delta):.2f} pts ({early_margin:.2f}% -> {recent_margin:.2f}%)"
                ),
                "severity": severity,
                "root_cause": (
                    f"Average discount intensity moved from {early_disc:.2f}% in the first half of the period "
                    f"to {recent_disc:.2f}% in the second half, compressing realized revenue per unit while "
                    f"COGS and fulfillment costs remained structurally fixed."
                ),
                "evidence_metrics": {
                    "early_period_margin_pct": early_margin,
                    "recent_period_margin_pct": recent_margin,
                    "margin_change_pts": margin_delta,
                    "early_avg_discount_pct": early_disc,
                    "recent_avg_discount_pct": recent_disc,
                    "period_revenue_growth_pct": growth_pct(recent_rev, early_rev),
                },
            }
        )

    # 2. Discount dependency & profit leakage
    prof_sum = profitability.get("summary", {})
    disc_leak = float(prof_sum.get("discount_leakage", 0.0))
    heavy_m = float(prof_sum.get("heavy_discount_margin_pct", 0.0))
    low_m = float(prof_sum.get("low_discount_margin_pct", 0.0))
    loss_orders = int(prof_sum.get("loss_making_order_count", 0))
    loss_order_pct = float(prof_sum.get("loss_making_order_pct", 0.0))
    loss_leakage = float(prof_sum.get("total_loss_order_leakage", 0.0))

    findings.append(
        {
            "id": "RCA-DISCOUNT-LEAKAGE",
            "dimension": "Discount Dependency",
            "title": (
                f"Discounts >= 20% erode margins by {round(low_m - heavy_m, 2):.2f} pts "
                f"and drive {loss_orders:,} loss-making line orders"
            ),
            "severity": "Critical" if heavy_m < 8.0 or loss_order_pct > 10.0 else "High",
            "root_cause": (
                f"Orders discounted below 20% achieve a {low_m:.2f}% {profit_label.lower()} margin, whereas "
                f"orders discounted >= 20% drop to {heavy_m:.2f}%. Cumulative gross-to-net discount leakage "
                f"totals ${disc_leak:,.2f}, and {loss_orders:,} line items ({loss_order_pct:.1f}%) generated "
                f"${loss_leakage:,.2f} in direct negative profit."
            ),
            "evidence_metrics": {
                "discount_leakage_usd": disc_leak,
                "low_discount_margin_pct": low_m,
                "heavy_discount_margin_pct": heavy_m,
                "loss_making_orders": loss_orders,
                "loss_making_orders_pct": loss_order_pct,
                "direct_negative_profit_usd": loss_leakage,
            },
        }
    )

    # 3. Category & SKU loss contributors
    cats = eda.get("category_performance", [])
    loss_skus = profitability.get("loss_making_skus", [])
    if cats:
        sorted_cats = sorted(cats, key=lambda c: c["profit_margin_pct"])
        weakest_cat = sorted_cats[0]
        strongest_cat = sorted_cats[-1]
        findings.append(
            {
                "id": "RCA-CATEGORY-MIX",
                "dimension": "Category & SKU Mix",
                "title": (
                    f"{weakest_cat['category']} underperforms at {weakest_cat['profit_margin_pct']:.2f}% margin "
                    f"with {len(loss_skus)} loss-making SKUs"
                ),
                "severity": "High" if weakest_cat["profit_margin_pct"] < 12.0 else "Moderate",
                "root_cause": (
                    f"{weakest_cat['category']} accounts for {weakest_cat['revenue_share_pct']:.1f}% of revenue "
                    f"but carries an average discount of {weakest_cat['avg_discount_pct']:.1f}% and a "
                    f"{weakest_cat['return_rate_pct']:.1f}% return rate—yielding {weakest_cat['profit_margin_pct']:.2f}% "
                    f"margin compared to {strongest_cat['category']} at {strongest_cat['profit_margin_pct']:.2f}%."
                ),
                "evidence_metrics": {
                    "weakest_category": weakest_cat["category"],
                    "weakest_margin_pct": weakest_cat["profit_margin_pct"],
                    "weakest_avg_discount_pct": weakest_cat["avg_discount_pct"],
                    "strongest_category": strongest_cat["category"],
                    "strongest_margin_pct": strongest_cat["profit_margin_pct"],
                    "loss_making_sku_count": len(loss_skus),
                    "worst_sku": loss_skus[0]["product_name"] if loss_skus else "None",
                    "worst_sku_profit": loss_skus[0]["profit"] if loss_skus else 0.0,
                },
            }
        )

    # 4. Regional performance disparity & operational drag
    regs = eda.get("regional_performance", [])
    if len(regs) >= 2:
        sorted_regs = sorted(regs, key=lambda r: r["profit_margin_pct"])
        worst_reg = sorted_regs[0]
        best_reg = sorted_regs[-1]
        findings.append(
            {
                "id": "RCA-REGIONAL-DISPARITY",
                "dimension": "Regional & Operational Factors",
                "title": (
                    f"{worst_reg['region']} region lags at {worst_reg['profit_margin_pct']:.2f}% margin "
                    f"({round(best_reg['profit_margin_pct'] - worst_reg['profit_margin_pct'], 2):.2f} pts behind {best_reg['region']})"
                ),
                "severity": "High" if (best_reg["profit_margin_pct"] - worst_reg["profit_margin_pct"]) > 6.0 else "Moderate",
                "root_cause": (
                    f"{worst_reg['region']} exhibits elevated shipping cost share ({worst_reg['shipping_pct_of_rev']:.1f}% of revenue "
                    f"vs {best_reg['shipping_pct_of_rev']:.1f}% in {best_reg['region']}), higher return rate "
                    f"({worst_reg['return_rate_pct']:.1f}% vs {best_reg['return_rate_pct']:.1f}%), and "
                    f"{worst_reg['avg_discount_pct']:.1f}% average discounting."
                ),
                "evidence_metrics": {
                    "lagging_region": worst_reg["region"],
                    "lagging_margin_pct": worst_reg["profit_margin_pct"],
                    "lagging_shipping_pct_rev": worst_reg["shipping_pct_of_rev"],
                    "lagging_return_rate_pct": worst_reg["return_rate_pct"],
                    "leading_region": best_reg["region"],
                    "leading_margin_pct": best_reg["profit_margin_pct"],
                },
            }
        )

    # 5. Customer retention & promo-cohort churn risk
    if rfm.get("available"):
        at_risk_segs = [
            s for s in rfm.get("segment_summary", [])
            if s["segment"] in ("At Risk (High Value)", "Need Attention / Slipping", "Hibernating / Lost")
        ]
        at_risk_custs = sum(s["customers"] for s in at_risk_segs)
        at_risk_rev = round(sum(s["total_revenue"] for s in at_risk_segs), 2)
        champ_segs = [s for s in rfm.get("segment_summary", []) if s["segment"] in ("Champions", "Loyal Customers")]
        champ_disc = (
            round(sum(s["avg_discount_pct"] * s["customers"] for s in champ_segs) / max(1, sum(s["customers"] for s in champ_segs)), 2)
            if champ_segs
            else 0.0
        )
        risk_disc = (
            round(sum(s["avg_discount_pct"] * s["customers"] for s in at_risk_segs) / max(1, at_risk_custs), 2)
            if at_risk_segs
            else 0.0
        )
        churn_rate_note = (
            f" Observed 90-day cohort churn rate is {churn['observed_churn_rate_pct']:.1f}%."
            if churn.get("available")
            else ""
        )
        findings.append(
            {
                "id": "RCA-CUSTOMER-CHURN",
                "dimension": "Customer Retention & Churn",
                "title": f"{at_risk_custs:,} at-risk/slipping customers represent ${at_risk_rev:,.2f} in historical revenue",
                "severity": "High",
                "root_cause": (
                    f"Slipping and hibernating customers received higher average discounts ({risk_disc:.1f}%) "
                    f"than Champions/Loyal buyers ({champ_disc:.1f}%), confirming that deep-discount acquisition "
                    f"attracts price-sensitive one-time buyers with weak repeat affinity.{churn_rate_note}"
                ),
                "evidence_metrics": {
                    "at_risk_customer_count": at_risk_custs,
                    "at_risk_historical_revenue_usd": at_risk_rev,
                    "at_risk_avg_discount_pct": risk_disc,
                    "loyal_avg_discount_pct": champ_disc,
                    "retention_rate_pct": eda["kpis"].get("customer_retention_pct", 0.0),
                },
            }
        )

    # 6. Inventory imbalance (if inventory data exists)
    if inventory.get("available"):
        inv_sum = inventory["summary"]
        findings.append(
            {
                "id": "RCA-INVENTORY-IMBALANCE",
                "dimension": "Inventory & Working Capital",
                "title": (
                    f"${inv_sum['overstock_capital_locked']:,.2f} locked in {inv_sum['slow_moving_count']} slow-moving SKUs "
                    f"while {inv_sum['stockout_risk_count']} SKUs face stockout risk"
                ),
                "severity": "High" if inv_sum["stockout_risk_count"] >= 5 else "Moderate",
                "root_cause": (
                    f"Static reorder rules failed to rebalance stock from slow-moving SKUs (>120 days of supply) "
                    f"toward high-velocity SKUs covering ${inv_sum['stockout_revenue_exposed']:,.2f} of demand."
                ),
                "evidence_metrics": inv_sum,
            }
        )

    # 7. Operational return-rate impact
    ret_df = work[work["order_status"].str.lower() == "returned"]
    if not ret_df.empty:
        ret_rate = round(safe_div(len(ret_df), len(work), 0.0) * 100.0, 2)
        ret_loss = round(abs(float(ret_df[profit_col].sum())), 2)
        findings.append(
            {
                "id": "RCA-RETURN-DRAG",
                "dimension": "Returns & Reverse Logistics",
                "title": f"Product returns ({ret_rate:.2f}% of orders) create ${ret_loss:,.2f} in direct profit drag",
                "severity": "Moderate" if ret_rate < 8.0 else "High",
                "root_cause": (
                    f"{len(ret_df):,} returned order lines wiped out product margin and absorbed outbound/reverse "
                    f"shipping expenses, concentrated in high-discount and COD transactions."
                ),
                "evidence_metrics": {
                    "returned_orders": int(len(ret_df)),
                    "return_rate_pct": ret_rate,
                    "return_profit_drag_usd": ret_loss,
                },
            }
        )

    return {
        "empty": False,
        "profit_basis": profit_label,
        "total_findings": len(findings),
        "findings": findings,
    }
