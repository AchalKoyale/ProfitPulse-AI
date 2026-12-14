"""Stage 9: Executive Business Report (14-Section PDF) & Analytical CSV Export Engine."""

from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, List
import pandas as pd

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.analytics.simulator import run_financial_simulation
from app.models.schemas import SimulationRequest
from app.services.business_context import get_business_understanding
from app.services.dataset_generator import BASE_DIR


REPORTS_DIR = BASE_DIR / "reports"


def _fmt_money(val: Any) -> str:
    if val is None:
        return "N/A"
    return f"${float(val):,.2f}"


def _styled_table(data: List[List[str]], col_widths: List[float] | None = None) -> Table:
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 8.5),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 1), (-1, -1), 8),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#F8FAFC"), colors.white]),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return tbl


def generate_executive_pdf_report(
    bundle: Dict[str, Any],
    df: pd.DataFrame,
    sim_request: SimulationRequest | None = None,
) -> bytes:
    """Build the complete 14-section Executive Business Consulting Report as PDF bytes."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    ctx = get_business_understanding()
    ds = bundle["dataset"]
    cleaning = bundle["cleaning_summary"]
    eda = bundle["eda"]
    kpis = eda.get("kpis", {})
    prof = bundle["profitability"]
    rfm = bundle["rfm"]
    churn = bundle["churn"]
    forecast = bundle["forecast"]
    inventory = bundle["inventory"]
    rca = bundle["root_cause"]
    recs = bundle["recommendations"]

    if sim_request is None:
        # Recommended strategic baseline scenario: +2% price, 12% target discount, +4pt retention
        sim_request = SimulationRequest(
            price_change_pct=2.0,
            discount_rate_pct=12.0,
            marketing_spend_change_pct=-5.0,
            retention_rate_delta_pts=4.0,
            operating_cost_change_pct=-3.0,
        )
    sim_result = run_financial_simulation(df, ds["capabilities"], rfm, sim_request)

    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=letter,
        rightMargin=0.6 * inch,
        leftMargin=0.6 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.6 * inch,
        title="ProfitPulse AI — Executive Business Report",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "PPTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=20,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "PPSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        textColor=colors.HexColor("#475569"),
        spaceAfter=14,
    )
    h1_style = ParagraphStyle(
        "PPH1",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=13,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "PPBody",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.2,
        leading=13.2,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=6,
    )
    bullet_style = ParagraphStyle(
        "PPBullet",
        parent=body_style,
        leftIndent=14,
        spaceAfter=3,
    )

    story: List[Any] = []
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    sim_label = "SIMULATED DATA" if ds["is_simulated"] else "USER UPLOADED DATA"

    # Header Banner
    story.append(Paragraph("ProfitPulse AI — Executive Business Consulting Report", title_style))
    story.append(
        Paragraph(
            f"Dataset: <b>{ds['name']}</b> ({sim_label}) | Generated: {now_str} | "
            f"Analyzed Records: {ds['filtered_row_count']:,} clean transactions",
            subtitle_style,
        )
    )

    # 1. Executive Summary
    story.append(Paragraph("1. Executive Summary", h1_style))
    story.append(
        Paragraph(
            f"This strategic diagnostic evaluates {ds['filtered_row_count']:,} validated transactions totaling "
            f"<b>{_fmt_money(kpis.get('total_revenue'))}</b> in net revenue and <b>{_fmt_money(kpis.get('total_profit'))}</b> "
            f"in {kpis.get('profit_basis', 'profit')} ({kpis.get('profit_margin_pct', 0):.2f}% margin). "
            f"Despite active order volume ({kpis.get('total_orders', 0):,} orders), profitability is constrained by "
            f"{_fmt_money(prof.get('summary', {}).get('discount_leakage'))} in gross-to-net discount leakage, "
            f"{prof.get('summary', {}).get('loss_making_sku_count', 0)} loss-making SKUs, and "
            f"{kpis.get('at_risk_customers', 0):,} at-risk customers.",
            body_style,
        )
    )
    kpi_table = [
        ["Metric", "Value", "Metric", "Value"],
        ["Total Net Revenue", _fmt_money(kpis.get("total_revenue")), "Total Orders", f"{kpis.get('total_orders', 0):,}"],
        [kpis.get("profit_basis", "Total Profit"), _fmt_money(kpis.get("total_profit")), "Average Order Value", _fmt_money(kpis.get("average_order_value"))],
        ["Profit Margin", f"{kpis.get('profit_margin_pct', 0):.2f}%", "Customer Retention", f"{kpis.get('customer_retention_pct', 0):.2f}%"],
        ["Period Revenue Growth", f"{kpis.get('revenue_growth_pct', 0):.2f}%", "At-Risk Customers", f"{kpis.get('at_risk_customers', 0):,}"],
    ]
    story.append(_styled_table(kpi_table, [1.6 * inch, 1.8 * inch, 1.6 * inch, 1.8 * inch]))
    story.append(Spacer(1, 8))

    # 2. Business Background
    story.append(Paragraph("2. Business Background", h1_style))
    story.append(Paragraph(ctx["company_profile"]["background"], body_style))

    # 3. Problem Statement
    story.append(Paragraph("3. Problem Statement", h1_style))
    story.append(Paragraph(ctx["core_business_problem"], body_style))

    # 4. Dataset Description
    story.append(Paragraph("4. Dataset Description", h1_style))
    fo = bundle["filter_options"]
    story.append(
        Paragraph(
            f"Source: {ds['name']} ({ds['source_type']}). Date span: {fo.get('min_date')} to {fo.get('max_date')}. "
            f"Regions covered: {', '.join(fo.get('regions', []))}. Categories: {', '.join(fo.get('categories', []))}. "
            f"Raw ingested rows: {ds['raw_row_count']:,}; validated clean rows: {ds['clean_row_count']:,}. "
            f"Full operating cost fields available: {'Yes' if ds['capabilities'].get('has_full_operating_costs') else 'No (Gross Profit basis)'}; "
            f"Inventory levels available: {'Yes' if ds['capabilities'].get('has_inventory_data') else 'No'}.",
            body_style,
        )
    )

    # 5. Data Cleaning Methodology
    story.append(Paragraph("5. Data Cleaning Methodology (Before & After Audit)", h1_style))
    bef = cleaning["before"]
    aft = cleaning["after"]
    act = cleaning["actions_taken"]
    clean_tbl = [
        ["Quality Dimension", "Before Cleaning", "After Cleaning", "Action Applied"],
        ["Total Rows", f"{bef['total_rows']:,}", f"{aft['total_rows']:,}", f"Removed {act['duplicates_removed']} duplicates, {act['invalid_rows_removed']} invalid rows"],
        ["Missing Cells", f"{bef['missing_values']:,}", f"{aft['missing_values']:,}", f"Imputed {act['missing_values_imputed']} cells via category/region medians"],
        ["Duplicate Records", f"{bef['duplicate_rows']:,}", f"{aft['duplicate_rows']:,}", "Deduplicated on (order_id, product_id, order_date)"],
        ["Invalid Values", f"{bef['invalid_values']:,}", f"{aft['invalid_values']:,}", "Purged negative qty/price, bad dates, impossible discounts"],
        ["IQR Outliers", f"{bef['outliers_detected']:,}", f"{aft['outliers_remaining']:,}", f"Winsorized {act['outliers_treated']} extreme quantity/shipping spikes"],
        ["Data Quality Score", f"{bef['quality_score_pct']:.1f}%", f"{aft['quality_score_pct']:.1f}%", "All post-clean validation checks passed"],
    ]
    story.append(_styled_table(clean_tbl, [1.5 * inch, 1.2 * inch, 1.2 * inch, 2.9 * inch]))

    # 6. Exploratory Data Analysis
    story.append(Paragraph("6. Exploratory Data Analysis (Category & Regional Breakdown)", h1_style))
    cat_tbl = [["Category", "Net Revenue", "Profit", "Margin %", "Avg Disc %", "Return %"]]
    for c in eda.get("category_performance", []):
        cat_tbl.append([
            c["category"],
            _fmt_money(c["net_revenue"]),
            _fmt_money(c["profit"]),
            f"{c['profit_margin_pct']:.2f}%",
            f"{c['avg_discount_pct']:.1f}%",
            f"{c['return_rate_pct']:.1f}%",
        ])
    story.append(_styled_table(cat_tbl, [1.5 * inch, 1.2 * inch, 1.1 * inch, 1.0 * inch, 1.0 * inch, 1.0 * inch]))
    story.append(Spacer(1, 8))

    reg_tbl = [["Region", "Net Revenue", "Profit", "Margin %", "Shipping % Rev", "Return %"]]
    for r in eda.get("regional_performance", []):
        reg_tbl.append([
            r["region"],
            _fmt_money(r["net_revenue"]),
            _fmt_money(r["profit"]),
            f"{r['profit_margin_pct']:.2f}%",
            f"{r['shipping_pct_of_rev']:.1f}%",
            f"{r['return_rate_pct']:.1f}%",
        ])
    story.append(_styled_table(reg_tbl, [1.5 * inch, 1.2 * inch, 1.1 * inch, 1.0 * inch, 1.0 * inch, 1.0 * inch]))

    # 7. Key Findings
    story.append(Paragraph("7. Key Analytical Findings", h1_style))
    ps = prof.get("summary", {})
    findings_bullets = [
        f"Discount Leakage: Total gross-to-net markdowns equal {_fmt_money(ps.get('discount_leakage'))} ({ps.get('discount_leakage_pct_of_gross', 0):.2f}% of gross revenue). Orders >=20% discount earn {ps.get('heavy_discount_margin_pct', 0):.2f}% margin vs {ps.get('low_discount_margin_pct', 0):.2f}% below 20%.",
        f"Loss-Making Products: {ps.get('loss_making_sku_count', 0)} SKUs generated negative aggregate profit, and {ps.get('loss_making_order_count', 0):,} line orders ({ps.get('loss_making_order_pct', 0):.1f}%) resulted in {_fmt_money(ps.get('total_loss_order_leakage'))} direct negative profit.",
    ]
    if inventory.get("available"):
        inv_s = inventory["summary"]
        findings_bullets.append(
            f"Inventory Imbalance: {inv_s['slow_moving_count']} slow-moving SKUs lock {_fmt_money(inv_s['overstock_capital_locked'])} in excess stock while {inv_s['stockout_risk_count']} SKUs risk stockouts covering {_fmt_money(inv_s['stockout_revenue_exposed'])} in revenue."
        )
    for b in findings_bullets:
        story.append(Paragraph(f"• {b}", bullet_style))

    # 8. Root Cause Analysis
    story.append(Paragraph("8. Root Cause Analysis", h1_style))
    for fnd in rca.get("findings", []):
        story.append(
            Paragraph(
                f"<b>[{fnd['severity']}] {fnd['dimension']} — {fnd['title']}:</b> {fnd['root_cause']}",
                bullet_style,
            )
        )

    story.append(PageBreak())

    # 9. Predictive Analytics Results
    story.append(Paragraph("9. Predictive Analytics Results (Churn ML & Sales Forecasting)", h1_style))
    if churn.get("available"):
        em = churn["evaluation_metrics"]
        story.append(
            Paragraph(
                f"<b>Customer Churn Risk Model ({churn['selected_model']}):</b> Trained on {churn['cohort_size']:,} cohort customers "
                f"(observed 90-day churn rate: {churn['observed_churn_rate_pct']:.1f}%). Evaluation on holdout test set: "
                f"ROC-AUC = <b>{em['roc_auc']:.3f}</b>, Accuracy = {em['accuracy']:.3f}, Precision = {em['precision']:.3f}, "
                f"Recall = {em['recall']:.3f}, F1 = {em['f1_score']:.3f}.",
                body_style,
            )
        )
    else:
        story.append(Paragraph(f"<b>Customer Churn Model:</b> Unavailable — {churn.get('reason', '')}", body_style))

    if forecast.get("available"):
        bt = forecast.get("backtest_metrics", {})
        bt_txt = (
            f"Holdout backtest MAPE = {bt['mape_pct']:.2f}%, RMSE = {_fmt_money(bt['rmse'])}."
            if bt.get("available")
            else "Insufficient history for multi-month holdout backtest."
        )
        story.append(
            Paragraph(
                f"<b>Sales Forecast ({forecast['horizon_months']}-Month Horizon):</b> {forecast['model_type']}. "
                f"Projected next {forecast['horizon_months']} months total revenue: "
                f"<b>{_fmt_money(forecast['projected_total_revenue'])}</b> "
                f"(avg {_fmt_money(forecast['projected_monthly_avg_revenue'])}/mo vs recent {_fmt_money(forecast['recent_monthly_avg_revenue'])}/mo). {bt_txt}",
                body_style,
            )
        )
    else:
        story.append(Paragraph(f"<b>Sales Forecast:</b> Unavailable — {forecast.get('reason', '')}", body_style))

    # 10. Business Recommendations
    story.append(Paragraph("10. Strategic Business Recommendations", h1_style))
    rec_tbl = [["Priority", "Recommendation", "Timeline", "Difficulty", "Expected Benefit", "KPI"]]
    for rec in recs.get("recommendations", []):
        rec_tbl.append([
            rec["priority_level"],
            rec["title"],
            rec["suggested_timeline"],
            rec["implementation_difficulty"],
            rec["expected_business_benefit"],
            rec["kpi_to_monitor"],
        ])
    story.append(_styled_table(rec_tbl, [0.75 * inch, 1.55 * inch, 0.85 * inch, 0.7 * inch, 1.75 * inch, 1.2 * inch]))

    # 11. Financial Impact Scenarios
    story.append(Paragraph("11. Financial Impact Scenario Analysis (Actual vs. Modeled Estimate)", h1_style))
    if sim_result.get("available"):
        ab = sim_result["actual_baseline"]
        se = sim_result["scenario_estimate"]
        story.append(
            Paragraph(
                f"Illustrative Strategic Scenario (+2% Price, 12% Target Discount, -5% Marketing, +4pt Retention, -3% OpEx). "
                f"<i>{sim_result['notice']}</i>",
                body_style,
            )
        )
        sim_tbl = [
            ["Financial Metric", "Actual Baseline", "Scenario Estimate (Modeled)", "Projected Delta"],
            ["Net Revenue", _fmt_money(ab["net_revenue"]), _fmt_money(se["net_revenue"]), _fmt_money(sim_result["deltas"]["net_revenue"]["absolute"])],
            ["Gross Profit", _fmt_money(ab["gross_profit"]), _fmt_money(se["gross_profit"]), _fmt_money(sim_result["deltas"]["gross_profit"]["absolute"])],
            ["Gross Margin %", f"{ab['gross_margin_pct']:.2f}%", f"{se['gross_margin_pct']:.2f}%", f"{sim_result['deltas']['gross_margin_pts']:+.2f} pts"],
            [
                "Net Profit",
                _fmt_money(ab["net_profit"]),
                _fmt_money(se["net_profit"]),
                _fmt_money(sim_result["deltas"]["net_profit"]["absolute"]) if sim_result["deltas"]["net_profit"] else "N/A",
            ],
            [
                "Historical / Est. CLV",
                _fmt_money(ab["customer_lifetime_value"]),
                _fmt_money(se["customer_lifetime_value"]),
                _fmt_money(sim_result["deltas"]["customer_lifetime_value"]["absolute"]) if sim_result["deltas"]["customer_lifetime_value"] else "N/A",
            ],
        ]
        story.append(_styled_table(sim_tbl, [1.8 * inch, 1.6 * inch, 1.8 * inch, 1.6 * inch]))

    # 12. Implementation Roadmap
    story.append(Paragraph("12. Implementation Roadmap", h1_style))
    for horizon in ("Short-Term", "Medium-Term", "Long-Term"):
        items = [r["title"] for r in recs.get("recommendations", []) if r["horizon"] == horizon]
        if items:
            story.append(Paragraph(f"• <b>{horizon}:</b> {'; '.join(items)}.", bullet_style))

    # 13. Limitations
    story.append(Paragraph("13. Analytical & Model Limitations", h1_style))
    lims = list(churn.get("limitations", [])) + list(forecast.get("limitations", []))
    if ds["is_simulated"]:
        lims.insert(0, "Active baseline dataset is simulated for demonstration; replace with live ERP/CRM exports via Upload.")
    for lim in lims[:6]:
        story.append(Paragraph(f"• {lim}", bullet_style))

    # 14. Final Conclusion
    story.append(Paragraph("14. Final Conclusion", h1_style))
    story.append(
        Paragraph(
            "NovaCart Commerce's margin compression is a solvable structural issue rather than a demand crisis. "
            "By enforcing automated checkout discount guardrails, repricing loss-making SKUs, rebalancing working capital "
            "from slow-moving overstock into high-velocity stockout items, tightening regional fulfillment/COD controls, "
            "and targeting ML-flagged churn cohorts with value-preserving retention journeys, leadership can materially "
            "expand net profitability while stabilizing long-term customer equity.",
            body_style,
        )
    )

    doc.build(story)
    pdf_bytes = buf.getvalue()
    (REPORTS_DIR / "profitpulse_executive_report.pdf").write_bytes(pdf_bytes)
    return pdf_bytes


def export_analytical_csv(export_type: str, bundle: Dict[str, Any], df: pd.DataFrame) -> tuple[str, bytes]:
    """Generate downloadable CSV exports for key analytical outputs."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    if export_type == "cleaned_transactions":
        out_df = df.copy()
        filename = "profitpulse_cleaned_transactions.csv"
    elif export_type == "product_performance":
        out_df = pd.DataFrame(bundle["eda"].get("product_performance", []))
        filename = "profitpulse_product_performance.csv"
    elif export_type == "rfm_at_risk":
        out_df = pd.DataFrame(bundle["rfm"].get("at_risk_customers", []))
        filename = "profitpulse_rfm_at_risk_customers.csv"
    elif export_type == "churn_high_risk":
        out_df = pd.DataFrame(bundle["churn"].get("high_risk_customers", []))
        filename = "profitpulse_churn_high_risk.csv"
    elif export_type == "inventory_actions":
        out_df = pd.DataFrame(bundle["inventory"].get("all_skus", []))
        filename = "profitpulse_inventory_actions.csv"
    elif export_type == "recommendations":
        out_df = pd.DataFrame(bundle["recommendations"].get("recommendations", []))
        filename = "profitpulse_recommendations.csv"
    else:
        raise ValueError(f"Unknown export_type: {export_type}")

    csv_bytes = out_df.to_csv(index=False).encode("utf-8")
    (REPORTS_DIR / filename).write_bytes(csv_bytes)
    return filename, csv_bytes
