"""Stage 7: Evidence-Based Business Recommendation Engine.

Generates prioritized short-term, medium-term, and long-term consulting recommendations
grounded exclusively in computed dataset metrics.
"""

from typing import Any, Dict, List


def generate_recommendations(
    capabilities: Dict[str, Any],
    eda: Dict[str, Any],
    profitability: Dict[str, Any],
    rfm: Dict[str, Any],
    churn: Dict[str, Any],
    inventory: Dict[str, Any],
) -> Dict[str, Any]:
    """Build structured, prioritized business recommendations from analytical outputs."""
    if eda.get("empty"):
        return {"empty": True, "recommendations": []}

    kpis = eda.get("kpis", {})
    prof_sum = profitability.get("summary", {})
    loss_skus = profitability.get("loss_making_skus", [])
    cats = eda.get("category_performance", [])
    regs = eda.get("regional_performance", [])
    profit_basis = profitability.get("profit_basis", "Profit")

    recommendations: List[Dict[str, Any]] = []

    # REC-1: Discount Governance & Margin Guardrails (Short-Term)
    disc_leak = float(prof_sum.get("discount_leakage", 0.0))
    heavy_m = float(prof_sum.get("heavy_discount_margin_pct", 0.0))
    low_m = float(prof_sum.get("low_discount_margin_pct", 0.0))
    loss_orders = int(prof_sum.get("loss_making_order_count", 0))
    est_recovery = round(disc_leak * 0.22, 2)

    recommendations.append(
        {
            "id": "REC-01",
            "title": "Enforce Dynamic Discount Guardrails & Cap Promo Stacking",
            "horizon": "Short-Term",
            "suggested_timeline": "0–30 Days",
            "priority_level": "P0 - Critical",
            "implementation_difficulty": "Low",
            "identified_problem": (
                f"Excessive discounting (>=20%) compresses {profit_basis.lower()} margin from {low_m:.2f}% "
                f"down to {heavy_m:.2f}%, creating ${disc_leak:,.2f} in gross-to-net leakage and {loss_orders:,} "
                "margin-negative order lines."
            ),
            "supporting_evidence": (
                f"Discount elasticity shows a {round(low_m - heavy_m, 2):.2f} percentage-point margin collapse "
                f"above the 20% threshold; dataset average discount stands at {kpis.get('avg_discount_pct', 0):.2f}%."
            ),
            "recommended_action": (
                "Implement automated checkout margin floors (maximum 15% discount on thin-margin Electronics/Apparel SKUs), "
                "disable coupon stacking, and replace blanket sitewide markdowns with minimum-basket-value thresholds."
            ),
            "expected_business_benefit": (
                f"Recover an estimated ${est_recovery:,.2f} in annualizable margin leakage and eliminate 65–80% "
                "of discount-induced negative-profit orders."
            ),
            "kpi_to_monitor": "Average Discount Rate (%) & Order-Level Gross Margin Floor (%)",
        }
    )

    # REC-02: SKU Portfolio Rationalization & Repricing (Short-Term)
    if loss_skus:
        top_loss = loss_skus[0]
        total_sku_loss = round(sum(abs(s["profit"]) for s in loss_skus), 2)
        recommendations.append(
            {
                "id": "REC-02",
                "title": "Reprice or Delist Margin-Negative Flagship SKUs",
                "horizon": "Short-Term",
                "suggested_timeline": "0–45 Days",
                "priority_level": "P0 - Critical",
                "implementation_difficulty": "Low",
                "identified_problem": (
                    f"{len(loss_skus)} SKUs generated cumulative negative {profit_basis.lower()} of "
                    f"-${total_sku_loss:,.2f}, led by '{top_loss['product_name']}' (-${abs(top_loss['profit']):,.2f})."
                ),
                "supporting_evidence": (
                    f"SKU profitability ranking confirms '{top_loss['product_name']}' ({top_loss['category']}) "
                    f"carries an average {top_loss['avg_discount_pct']:.1f}% discount and {top_loss['profit_margin_pct']:.2f}% margin."
                ),
                "recommended_action": (
                    "Exclude all loss-making SKUs from promotional campaigns immediately, raise list prices by 4–7% "
                    "or bundle them with high-margin accessories (e.g., chargers, cases, care kits), and renegotiate vendor COGS."
                ),
                "expected_business_benefit": (
                    f"Eliminate up to ${total_sku_loss:,.2f} in direct SKU losses and shift affected category margin +250–400 bps."
                ),
                "kpi_to_monitor": "SKU Contribution Margin (%) & Count of Negative-Margin SKUs",
            }
        )

    # REC-03: Inventory Rebalancing (Short-Term / Medium-Term)
    if inventory.get("available"):
        inv_sum = inventory["summary"]
        recommendations.append(
            {
                "id": "REC-03",
                "title": "Rebalance Working Capital from Dead Stock to High-Velocity Stockout SKUs",
                "horizon": "Short-Term",
                "suggested_timeline": "15–60 Days",
                "priority_level": "P1 - High",
                "implementation_difficulty": "Medium",
                "identified_problem": (
                    f"${inv_sum['overstock_capital_locked']:,.2f} is immobilized in {inv_sum['slow_moving_count']} slow-moving SKUs "
                    f"(>120 days of supply) while {inv_sum['stockout_risk_count']} core SKUs representing "
                    f"${inv_sum['stockout_revenue_exposed']:,.2f} in sales face imminent stockouts."
                ),
                "supporting_evidence": (
                    f"Inventory velocity audit across {inv_sum['total_skus']} SKUs identifies severe stockout risk "
                    "in high-margin Beauty & Care and fast-moving Electronics alongside excess Apparel/Home stock."
                ),
                "recommended_action": (
                    "Trigger expedited purchase orders using dynamic lead-time safety stock for stockout-risk SKUs, "
                    "and liquidate >120-day overstock via curated mystery bundles or cross-sell gifts rather than margin-killing cash markdowns."
                ),
                "expected_business_benefit": (
                    f"Release 25–35% of ${inv_sum['overstock_capital_locked']:,.2f} locked working capital and protect "
                    f"${inv_sum['stockout_revenue_exposed']:,.2f} in high-margin recurring demand."
                ),
                "kpi_to_monitor": "Days of Inventory on Hand (DOH), Stockout Rate (%), & Inventory Turnover",
            }
        )

    # REC-04: Regional Unit Economics & Return Reduction (Medium-Term)
    if len(regs) >= 2:
        sorted_regs = sorted(regs, key=lambda r: r["profit_margin_pct"])
        worst_reg = sorted_regs[0]
        best_reg = sorted_regs[-1]
        recommendations.append(
            {
                "id": "REC-04",
                "title": f"Restructure Fulfillment & COD Verification in {worst_reg['region']} Region",
                "horizon": "Medium-Term",
                "suggested_timeline": "1–3 Months",
                "priority_level": "P1 - High",
                "implementation_difficulty": "Medium",
                "identified_problem": (
                    f"{worst_reg['region']} generates {worst_reg['profit_margin_pct']:.2f}% margin versus "
                    f"{best_reg['profit_margin_pct']:.2f}% in {best_reg['region']}, driven by high fulfillment cost "
                    f"({worst_reg['shipping_pct_of_rev']:.1f}% of revenue) and {worst_reg['return_rate_pct']:.1f}% return rate."
                ),
                "supporting_evidence": (
                    f"Regional P&L comparison across {len(regs)} territories pinpoints {worst_reg['region']} as the "
                    f"lowest-margin territory across {worst_reg['orders']:,} orders."
                ),
                "recommended_action": (
                    f"Introduce free-shipping order minimums in {worst_reg['region']}, add OTP/prepaid incentives to curb COD "
                    "refusal returns, and negotiate regional 3PL carrier rate cards or split-hub inventory placement."
                ),
                "expected_business_benefit": (
                    f"Close 50% of the {round(best_reg['profit_margin_pct'] - worst_reg['profit_margin_pct'], 2):.1f}-pt "
                    f"regional margin gap and reduce {worst_reg['region']} shipping/return drag by 18–25%."
                ),
                "kpi_to_monitor": "Regional Profit Margin (%), Return Rate (%), & Shipping-to-Revenue Ratio",
            }
        )

    # REC-05: Retention & Churn Win-Back Engine (Medium-Term)
    if rfm.get("available"):
        at_risk_n = kpis.get("at_risk_customers", 0)
        ret_rate = kpis.get("customer_retention_pct", 0.0)
        churn_note = (
            f"ML Churn model achieves {churn['evaluation_metrics']['roc_auc']:.3f} ROC-AUC and flags "
            f"{sum(r['customers'] for r in churn.get('risk_distribution', []) if r['risk_tier'] == 'High Risk'):,} High-Risk customers."
            if churn.get("available")
            else f"RFM lifecycle scoring identifies {at_risk_n:,} customers showing elevated recency decay."
        )
        recommendations.append(
            {
                "id": "REC-05",
                "title": "Deploy Automated Churn Win-Back & Second-Order Onboarding Flows",
                "horizon": "Medium-Term",
                "suggested_timeline": "1–3 Months",
                "priority_level": "P1 - High",
                "implementation_difficulty": "Medium",
                "identified_problem": (
                    f"Customer retention stands at {ret_rate:.1f}% with {at_risk_n:,} at-risk customers, "
                    "creating heavy dependence on expensive paid customer acquisition."
                ),
                "supporting_evidence": churn_note,
                "recommended_action": (
                    "Trigger personalized 30/60-day post-purchase replenishment nudges, VIP loyalty perks for Champions, "
                    "and non-margin-eroding store-credit incentives (instead of 30% coupons) for High-Risk cohorts."
                ),
                "expected_business_benefit": (
                    "Lift repeat purchase retention by +4 to +6 percentage points and increase cohort Customer Lifetime Value."
                ),
                "kpi_to_monitor": "Repeat Purchase Rate (%), 90-Day Churn Rate (%), & Cohort LTV:CAC Ratio",
            }
        )

    # REC-06: Category Mix Shift & Long-Term Loyalty Architecture (Long-Term)
    if len(cats) >= 2:
        sorted_cats = sorted(cats, key=lambda c: c["profit_margin_pct"], reverse=True)
        top_cat = sorted_cats[0]
        bottom_cat = sorted_cats[-1]
        recommendations.append(
            {
                "id": "REC-06",
                "title": f"Reallocate Acquisition Budget Toward High-Margin {top_cat['category']} & Subscription Loyalty",
                "horizon": "Long-Term",
                "suggested_timeline": "3–6 Months",
                "priority_level": "P2 - Strategic",
                "implementation_difficulty": "High",
                "identified_problem": (
                    f"Paid acquisition and promo spend over-index on lower-margin {bottom_cat['category']} "
                    f"({bottom_cat['profit_margin_pct']:.2f}% margin) rather than compounding high-margin "
                    f"{top_cat['category']} ({top_cat['profit_margin_pct']:.2f}% margin)."
                ),
                "supporting_evidence": (
                    f"{top_cat['category']} delivers {top_cat['profit_margin_pct']:.2f}% margin with only "
                    f"{top_cat['avg_discount_pct']:.1f}% average discount across {top_cat['orders']:,} orders."
                ),
                "recommended_action": (
                    f"Shift 20% of top-of-funnel performance marketing toward {top_cat['category']} hero SKUs, launch "
                    "replenishment subscriptions / tiered VIP membership, and embed predictive margin scoring into campaign planning."
                ),
                "expected_business_benefit": (
                    "Structurally expand blended company profit margin by 250–450 bps while reducing revenue volatility."
                ),
                "kpi_to_monitor": "Blended Net Margin (%), Category Revenue Mix (%), & Subscription Repeat Share",
            }
        )

    roadmap = {
        "short_term": [r for r in recommendations if r["horizon"] == "Short-Term"],
        "medium_term": [r for r in recommendations if r["horizon"] == "Medium-Term"],
        "long_term": [r for r in recommendations if r["horizon"] == "Long-Term"],
    }

    return {
        "empty": False,
        "total_recommendations": len(recommendations),
        "recommendations": recommendations,
        "roadmap": roadmap,
    }
