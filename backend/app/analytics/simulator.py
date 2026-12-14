"""Stage 8: Financial Impact What-If Simulator.

Clearly separates ACTUAL historical baseline financial figures from
SCENARIO ESTIMATES derived via transparent economic elasticity assumptions.
Strictly enforces data-availability rules:
- Net Profit is computed ONLY when full operating cost data exists.
- CLV is computed ONLY when multi-period repeat customer history exists.
"""

from typing import Any, Dict
import pandas as pd

from app.models.schemas import SimulationRequest
from app.utils.calculations import compute_margin_pct, safe_div


def run_financial_simulation(
    df: pd.DataFrame,
    capabilities: Dict[str, Any],
    rfm: Dict[str, Any],
    req: SimulationRequest,
) -> Dict[str, Any]:
    """Simulate financial impact of pricing, discounting, marketing, retention, and opex levers."""
    if df.empty:
        return {"available": False, "reason": "No transactions in selected filter window."}

    has_net = bool(capabilities.get("has_full_operating_costs") and df["net_profit"].notna().any())
    has_clv = bool(rfm.get("clv_available") and rfm.get("avg_historical_clv") is not None)

    # ------------------------------------------------------------------
    # ACTUAL BASELINE (Observed Historical Performance)
    # ------------------------------------------------------------------
    base_gross_rev = float(df["gross_revenue"].sum())
    base_net_rev = float(df["net_revenue"].sum())
    base_cogs = float(df["total_cogs"].sum())
    base_shipping = float(df["shipping_cost"].sum())
    base_gross_profit = float(df["gross_profit"].sum())
    base_disc_rate_pct = safe_div(base_gross_rev - base_net_rev, base_gross_rev, 0.0) * 100.0
    base_gross_margin_pct = compute_margin_pct(base_gross_profit, base_net_rev)

    base_marketing = float(df["marketing_cost"].sum()) if has_net else None
    base_opex = float(df["operating_overhead"].sum()) if has_net else None
    base_net_profit = float(df["net_profit"].sum()) if has_net else None
    base_net_margin_pct = compute_margin_pct(base_net_profit, base_net_rev) if has_net else None
    base_clv = float(rfm["avg_historical_clv"]) if has_clv else None

    # ------------------------------------------------------------------
    # SCENARIO PARAMETERIZATION & TRANSPARENT ELASTICITIES
    # ------------------------------------------------------------------
    price_mult = 1.0 + (req.price_change_pct / 100.0)
    if req.discount_rate_pct is not None:
        target_disc_pct = req.discount_rate_pct
        disc_delta_pts = target_disc_pct - base_disc_rate_pct
    else:
        disc_delta_pts = req.discount_change_pts
        target_disc_pct = max(0.0, min(60.0, base_disc_rate_pct + disc_delta_pts))

    # Effective net price factor relative to baseline realized price
    base_keep_ratio = max(0.25, 1.0 - (base_disc_rate_pct / 100.0))
    scen_keep_ratio = max(0.25, 1.0 - (target_disc_pct / 100.0))
    effective_price_factor = price_mult * (scen_keep_ratio / base_keep_ratio)

    # Demand volume response:
    # - Price elasticity = -0.65 (raising price by +10% trims volume ~6.5%)
    # - Discount cut sensitivity = +0.35 (cutting discount by 5 pts trims promo-only volume ~1.75%)
    # - Retention lift: +1 pt retention adds ~1.1% repeat volume
    # - Marketing spend elasticity: +0.22 diminishing returns on spend change
    price_vol_effect = -0.65 * (req.price_change_pct / 100.0)
    disc_vol_effect = 0.35 * (disc_delta_pts / 100.0)
    retention_vol_effect = 1.10 * (req.retention_rate_delta_pts / 100.0)
    mkt_vol_effect = 0.22 * (req.marketing_spend_change_pct / 100.0)

    volume_multiplier = max(0.35, 1.0 + price_vol_effect + disc_vol_effect + retention_vol_effect + mkt_vol_effect)

    scen_net_rev = round(base_net_rev * effective_price_factor * volume_multiplier, 2)
    scen_gross_rev = round(base_gross_rev * price_mult * volume_multiplier, 2)
    # COGS & shipping scale proportionally with unit volume
    scen_cogs = round(base_cogs * volume_multiplier, 2)
    scen_shipping = round(base_shipping * volume_multiplier, 2)
    scen_gross_profit = round(scen_net_rev - scen_cogs - scen_shipping, 2)
    scen_gross_margin_pct = compute_margin_pct(scen_gross_profit, scen_net_rev)

    if has_net:
        scen_marketing = round(float(base_marketing) * (1.0 + req.marketing_spend_change_pct / 100.0), 2)
        # Operating overhead scales 50% fixed + 50% variable with volume, adjusted by operating cost lever
        opex_vol_scale = 0.50 + 0.50 * volume_multiplier
        scen_opex = round(float(base_opex) * opex_vol_scale * (1.0 + req.operating_cost_change_pct / 100.0), 2)
        scen_net_profit = round(scen_gross_profit - scen_marketing - scen_opex, 2)
        scen_net_margin_pct = compute_margin_pct(scen_net_profit, scen_net_rev)
    else:
        scen_marketing = None
        scen_opex = None
        scen_net_profit = None
        scen_net_margin_pct = None

    scen_clv = None
    if has_clv:
        # CLV adjusts with margin change, effective price/volume per customer, and retention retention-multiplier
        base_margin_for_clv = base_net_margin_pct if has_net else base_gross_margin_pct
        scen_margin_for_clv = scen_net_margin_pct if has_net else scen_gross_margin_pct
        margin_ratio_shift = safe_div(max(scen_margin_for_clv, 1.0), max(base_margin_for_clv, 1.0), 1.0)
        retention_lift_mult = max(0.5, 1.0 + (req.retention_rate_delta_pts / 100.0) * 1.45)
        scen_clv = round(float(base_clv) * effective_price_factor * margin_ratio_shift * retention_lift_mult, 2)

    def _delta(scen_val: float | None, base_val: float | None) -> Dict[str, Any] | None:
        if scen_val is None or base_val is None:
            return None
        diff = round(scen_val - base_val, 2)
        pct = round(safe_div(diff, abs(base_val), 0.0) * 100.0, 2) if base_val != 0 else 0.0
        return {"absolute": diff, "pct": pct}

    return {
        "available": True,
        "is_scenario_estimate": True,
        "notice": (
            "ACTUAL BASELINE figures reflect observed historical transactions. "
            "SCENARIO ESTIMATE figures are modeled projections based on demand elasticity and cost-scaling assumptions."
        ),
        "capabilities": {
            "net_profit_available": has_net,
            "net_profit_note": (
                "Full cost structure present (COGS + Shipping + Marketing + Operating Overhead)."
                if has_net
                else "Net profit is omitted because marketing and/or operating overhead columns are unavailable in this dataset."
            ),
            "clv_available": has_clv,
            "clv_note": (
                "Historical repeat-customer depth supports CLV sensitivity modeling."
                if has_clv
                else "CLV estimation disabled due to insufficient repeat customer history (<3 months or <10 repeat buyers)."
            ),
        },
        "applied_levers": {
            "price_change_pct": req.price_change_pct,
            "baseline_discount_rate_pct": round(base_disc_rate_pct, 2),
            "target_discount_rate_pct": round(target_disc_pct, 2),
            "marketing_spend_change_pct": req.marketing_spend_change_pct,
            "retention_rate_delta_pts": req.retention_rate_delta_pts,
            "operating_cost_change_pct": req.operating_cost_change_pct,
            "implied_volume_multiplier": round(volume_multiplier, 4),
        },
        "actual_baseline": {
            "net_revenue": round(base_net_rev, 2),
            "gross_revenue": round(base_gross_rev, 2),
            "gross_profit": round(base_gross_profit, 2),
            "gross_margin_pct": base_gross_margin_pct,
            "net_profit": round(base_net_profit, 2) if base_net_profit is not None else None,
            "net_margin_pct": base_net_margin_pct,
            "marketing_cost": round(base_marketing, 2) if base_marketing is not None else None,
            "operating_overhead": round(base_opex, 2) if base_opex is not None else None,
            "customer_lifetime_value": base_clv,
        },
        "scenario_estimate": {
            "net_revenue": scen_net_rev,
            "gross_revenue": scen_gross_rev,
            "gross_profit": scen_gross_profit,
            "gross_margin_pct": scen_gross_margin_pct,
            "net_profit": scen_net_profit,
            "net_margin_pct": scen_net_margin_pct,
            "marketing_cost": scen_marketing,
            "operating_overhead": scen_opex,
            "customer_lifetime_value": scen_clv,
        },
        "deltas": {
            "net_revenue": _delta(scen_net_rev, base_net_rev),
            "gross_profit": _delta(scen_gross_profit, base_gross_profit),
            "gross_margin_pts": round(scen_gross_margin_pct - base_gross_margin_pct, 2),
            "net_profit": _delta(scen_net_profit, base_net_profit),
            "net_margin_pts": (
                round(scen_net_margin_pct - base_net_margin_pct, 2)
                if scen_net_margin_pct is not None and base_net_margin_pct is not None
                else None
            ),
            "customer_lifetime_value": _delta(scen_clv, base_clv),
        },
        "model_assumptions": [
            "Price elasticity of demand modeled at -0.65 (every +1% price increase reduces unit volume by 0.65%).",
            "Promotional discount demand elasticity modeled at +0.35 (cutting excessive discounts sheds low-affinity bargain volume).",
            "Retention rate lift scales repeat purchase volume at 1.10x delta and compounds CLV via retained cohort lifetime.",
            "Marketing spend follows diminishing marginal return elasticity (+0.22); operating overhead is modeled as 50% fixed / 50% volume-variable.",
        ],
    }
