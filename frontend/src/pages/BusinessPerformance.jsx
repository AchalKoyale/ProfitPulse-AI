import React from "react";
import { CheckCircle2, ShieldCheck } from "lucide-react";
import DataTable from "../components/DataTable";
import GlassCard from "../components/GlassCard";
import PlotlyChart from "../components/PlotlyChart";
import { CHART_COLORS, formatCurrency, formatCurrencyFull } from "../charts/chartTheme";

export default function BusinessPerformance({ bundle, businessContext, onFilterDrill }) {
  const cleaning = bundle?.cleaning_summary || {};
  const bef = cleaning.before || {};
  const aft = cleaning.after || {};
  const act = cleaning.actions_taken || {};
  const waterfall = bundle?.profitability?.waterfall || [];
  const regions = bundle?.eda?.regional_performance || [];
  const categories = bundle?.eda?.category_performance || [];

  const cleaningRows = [
    { metric: "Total Records", before: (bef.total_rows || 0).toLocaleString(), after: (aft.total_rows || 0).toLocaleString(), action: `Removed ${act.duplicates_removed || 0} duplicates, ${act.invalid_rows_removed || 0} invalid rows` },
    { metric: "Missing Cells", before: (bef.missing_values || 0).toLocaleString(), after: (aft.missing_values || 0).toLocaleString(), action: `Imputed ${act.missing_values_imputed || 0} missing values via group medians` },
    { metric: "Duplicate Records", before: (bef.duplicate_rows || 0).toLocaleString(), after: (aft.duplicate_rows || 0).toLocaleString(), action: "Deduplicated on (order_id, product_id, order_date)" },
    { metric: "Invalid Values", before: (bef.invalid_values || 0).toLocaleString(), after: (aft.invalid_values || 0).toLocaleString(), action: "Filtered negative quantities/prices, bad dates & >85% discounts" },
    { metric: "IQR Outliers", before: (bef.outliers_detected || 0).toLocaleString(), after: (aft.outliers_remaining || 0).toLocaleString(), action: `Winsorized ${act.outliers_treated || 0} extreme quantity/shipping spikes` },
    { metric: "Data Quality Score", before: `${bef.quality_score_pct ?? 0}%`, after: `${aft.quality_score_pct ?? 0}%`, action: "Validated schema & financial reconciliation" },
  ];

  return (
    <div className="space-y-6">
      {/* Stage 1: Business Understanding */}
      {businessContext && (
        <GlassCard
          title="Stage 1: Business Understanding & Analytical Charter"
          subtitle={businessContext.company_profile?.name}
          glass
        >
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-5 text-xs">
            <div className="space-y-2">
              <p className="font-semibold uppercase tracking-wider text-blue-400">Core Business Problem</p>
              <p className="text-slate-300 leading-relaxed">{businessContext.core_business_problem}</p>
            </div>
            <div className="space-y-2">
              <p className="font-semibold uppercase tracking-wider text-violet-400">Strategic Objectives</p>
              <ul className="space-y-1.5 text-slate-300">
                {(businessContext.business_objectives || []).map((obj) => (
                  <li key={obj.id}>
                    <span className="font-semibold text-white">{obj.title}:</span> {obj.target}
                  </li>
                ))}
              </ul>
            </div>
            <div className="space-y-2">
              <p className="font-semibold uppercase tracking-wider text-emerald-400">Key Stakeholders</p>
              <ul className="space-y-1.5 text-slate-300">
                {(businessContext.stakeholders || []).map((st) => (
                  <li key={st.role}>
                    <span className="font-semibold text-white">{st.role}:</span> {st.focus}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </GlassCard>
      )}

      {/* Profit Bridge & Regional Margin */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <GlassCard
          title="Gross-to-Net Profit Waterfall"
          subtitle={`Tracks revenue leakage from gross sales through discounts, COGS, shipping, and overhead (${bundle?.profitability?.profit_basis})`}
        >
          <PlotlyChart
            height={330}
            data={[
              {
                type: "waterfall",
                x: waterfall.map((w) => w.stage),
                y: waterfall.map((w) => w.amount),
                measure: waterfall.map((w) => (w.type === "total" ? "total" : w.type === "subtotal" ? "total" : "relative")),
                increasing: { marker: { color: CHART_COLORS.emerald } },
                decreasing: { marker: { color: CHART_COLORS.rose } },
                totals: { marker: { color: CHART_COLORS.blue } },
                connector: { line: { color: "rgba(148,163,184,0.35)" } },
              },
            ]}
            layout={{ yaxis: { title: "Amount ($)", tickprefix: "$" }, showlegend: false }}
          />
        </GlassCard>

        <GlassCard
          title="Regional Profitability & Logistics Cost Comparison"
          subtitle="Click a region bar to filter dashboard by territory"
        >
          <PlotlyChart
            height={330}
            onPointClick={(pt) => {
              if (pt?.x) onFilterDrill({ region: pt.x });
            }}
            data={[
              {
                x: regions.map((r) => r.region),
                y: regions.map((r) => r.profit_margin_pct),
                type: "bar",
                name: "Profit Margin %",
                marker: { color: CHART_COLORS.violet },
              },
              {
                x: regions.map((r) => r.region),
                y: regions.map((r) => r.shipping_pct_of_rev),
                type: "bar",
                name: "Shipping % of Rev",
                marker: { color: CHART_COLORS.amber },
              },
              {
                x: regions.map((r) => r.region),
                y: regions.map((r) => r.return_rate_pct),
                type: "scatter",
                mode: "lines+markers",
                name: "Return Rate %",
                line: { color: CHART_COLORS.rose, width: 2.5 },
              },
            ]}
            layout={{ yaxis: { title: "Percentage (%)", ticksuffix: "%" }, barmode: "group" }}
          />
        </GlassCard>
      </div>

      {/* Category Table */}
      <GlassCard title="Category P&L Performance" subtitle="Revenue contribution, discounting intensity, return rates, and margin">
        <DataTable
          rows={categories}
          columns={[
            { key: "category", label: "Category" },
            { key: "orders", label: "Orders", align: "right", render: (v) => v.toLocaleString() },
            { key: "net_revenue", label: "Net Revenue", align: "right", render: (v) => formatCurrencyFull(v) },
            { key: "revenue_share_pct", label: "Rev Share", align: "right", render: (v) => `${v}%` },
            { key: "profit", label: "Profit", align: "right", render: (v) => formatCurrencyFull(v) },
            {
              key: "profit_margin_pct",
              label: "Margin %",
              align: "right",
              render: (v) => (
                <span className={v < 5 ? "text-rose-400 font-semibold" : "text-emerald-400 font-semibold"}>
                  {v.toFixed(2)}%
                </span>
              ),
            },
            { key: "avg_discount_pct", label: "Avg Discount", align: "right", render: (v) => `${v.toFixed(1)}%` },
            { key: "return_rate_pct", label: "Return Rate", align: "right", render: (v) => `${v.toFixed(1)}%` },
          ]}
        />
      </GlassCard>

      {/* Stage 3: Data Cleaning Audit */}
      <GlassCard
        title="Stage 3: Automated Data Cleaning & Quality Audit (Pandas & NumPy)"
        subtitle="Before-and-after data quality verification summary"
        action={
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
            <ShieldCheck className="w-3.5 h-3.5" />
            {cleaning?.data_retention_pct ?? 100}% Valid Rows Retained
          </span>
        }
      >
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          <div className="lg:col-span-2">
            <DataTable
              rows={cleaningRows}
              columns={[
                { key: "metric", label: "Quality Metric" },
                { key: "before", label: "Before Cleaning", align: "right" },
                { key: "after", label: "After Cleaning", align: "right" },
                { key: "action", label: "Pipeline Action" },
              ]}
            />
          </div>
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 space-y-2.5">
            <p className="text-xs font-semibold uppercase tracking-wider text-blue-400">Post-Cleaning Validation Assertions</p>
            {(cleaning.validation_checks || []).map((chk) => (
              <div key={chk.check} className="flex items-start gap-2 text-xs">
                <CheckCircle2 className={`w-4 h-4 shrink-0 mt-0.5 ${chk.passed ? "text-emerald-400" : "text-rose-400"}`} />
                <span className="text-slate-200">{chk.check}</span>
              </div>
            ))}
          </div>
        </div>
      </GlassCard>
    </div>
  );
}
