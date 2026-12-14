import React from "react";
import {
  AlertTriangle,
  ArrowUpRight,
  DollarSign,
  Percent,
  ShoppingBag,
  TrendingUp,
  UserCheck,
  Users,
} from "lucide-react";
import GlassCard from "../components/GlassCard";
import KpiCard from "../components/KpiCard";
import PlotlyChart from "../components/PlotlyChart";
import { CHART_COLORS, formatCurrency } from "../charts/chartTheme";

export default function ExecutiveOverview({ bundle, onNavigate, onFilterDrill }) {
  const eda = bundle?.eda || {};
  const kpis = eda.kpis || {};
  const monthly = eda.monthly_trends || [];
  const categories = eda.category_performance || [];
  const regions = eda.regional_performance || [];
  const rca = bundle?.root_cause?.findings || [];
  const recs = bundle?.recommendations?.recommendations || [];
  const cleaning = bundle?.cleaning_summary || {};
  const hasNet = bundle?.dataset?.capabilities?.has_full_operating_costs;

  return (
    <div className="space-y-6">
      {/* 8 Required KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <KpiCard
          title="Total Revenue"
          value={formatCurrency(kpis.total_revenue)}
          subtitle={`Gross: ${formatCurrency(kpis.gross_revenue)}`}
          icon={DollarSign}
          accent="blue"
        />
        <KpiCard
          title={kpis.profit_basis || "Total Profit"}
          value={formatCurrency(kpis.total_profit)}
          subtitle={`Gross Profit: ${formatCurrency(kpis.total_gross_profit)}`}
          icon={TrendingUp}
          accent={Number(kpis.total_profit) >= 0 ? "emerald" : "rose"}
        />
        <KpiCard
          title="Profit Margin"
          value={`${Number(kpis.profit_margin_pct || 0).toFixed(2)}%`}
          subtitle={`Gross Margin: ${Number(kpis.gross_margin_pct || 0).toFixed(2)}%`}
          icon={Percent}
          accent="violet"
        />
        <KpiCard
          title="Total Orders"
          value={(kpis.total_orders || 0).toLocaleString()}
          subtitle={`Return Rate: ${Number(kpis.return_rate_pct || 0).toFixed(2)}%`}
          icon={ShoppingBag}
          accent="blue"
        />
        <KpiCard
          title="Average Order Value"
          value={formatCurrency(kpis.average_order_value)}
          subtitle={`Avg Discount: ${Number(kpis.avg_discount_pct || 0).toFixed(2)}%`}
          icon={DollarSign}
          accent="violet"
        />
        <KpiCard
          title="Customer Retention"
          value={`${Number(kpis.customer_retention_pct || 0).toFixed(2)}%`}
          subtitle={`${(kpis.total_customers || 0).toLocaleString()} Active Customers`}
          icon={UserCheck}
          accent="emerald"
        />
        <KpiCard
          title="Revenue Growth (H2 vs H1)"
          value={`${Number(kpis.revenue_growth_pct || 0) >= 0 ? "+" : ""}${Number(kpis.revenue_growth_pct || 0).toFixed(2)}%`}
          subtitle="H2 vs H1 momentum"
          delta={kpis.revenue_growth_pct}
          icon={TrendingUp}
          accent="blue"
        />
        <KpiCard
          title="At-Risk Customers"
          value={(kpis.at_risk_customers || 0).toLocaleString()}
          subtitle="Inactive >90d or deep-discount 1x buyers"
          icon={Users}
          accent="amber"
        />
      </div>

      {/* Primary Charts */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-5">
        <GlassCard
          title="Revenue & Profit Margin Trajectory"
          subtitle="Monthly net revenue vs. profit margin (%) — reveals margin erosion despite volume growth"
          className="xl:col-span-2"
        >
          <PlotlyChart
            height={330}
            data={[
              {
                x: monthly.map((m) => m.year_month),
                y: monthly.map((m) => m.net_revenue),
                type: "bar",
                name: "Net Revenue ($)",
                marker: { color: "rgba(59, 130, 246, 0.72)", line: { color: CHART_COLORS.blue, width: 1 } },
              },
              {
                x: monthly.map((m) => m.year_month),
                y: monthly.map((m) => m.profit_margin_pct),
                type: "scatter",
                mode: "lines+markers",
                name: "Profit Margin (%)",
                yaxis: "y2",
                line: { color: CHART_COLORS.violet, width: 3 },
                marker: { size: 6, color: "#A78BFA" },
              },
            ]}
            layout={{
              yaxis: { title: "Net Revenue ($)", tickprefix: "$" },
              yaxis2: {
                title: "Margin (%)",
                overlaying: "y",
                side: "right",
                ticksuffix: "%",
                gridcolor: "rgba(0,0,0,0)",
                tickfont: { color: "#A78BFA", size: 11 },
              },
            }}
          />
        </GlassCard>

        <GlassCard
          title="Category Revenue vs. Margin"
          subtitle="Click any category bar to drill-down filter the dashboard"
        >
          <PlotlyChart
            height={330}
            onPointClick={(pt) => {
              if (pt?.x) onFilterDrill({ category: pt.x });
            }}
            data={[
              {
                x: categories.map((c) => c.category),
                y: categories.map((c) => c.net_revenue),
                type: "bar",
                name: "Net Revenue",
                marker: { color: CHART_COLORS.indigo },
              },
              {
                x: categories.map((c) => c.category),
                y: categories.map((c) => c.profit_margin_pct),
                type: "scatter",
                mode: "lines+markers",
                name: "Margin %",
                yaxis: "y2",
                line: { color: CHART_COLORS.emerald, width: 2.5 },
              },
            ]}
            layout={{
              yaxis: { title: "Revenue ($)", tickprefix: "$" },
              yaxis2: {
                title: "Margin %",
                overlaying: "y",
                side: "right",
                ticksuffix: "%",
                gridcolor: "rgba(0,0,0,0)",
              },
            }}
          />
        </GlassCard>
      </div>

      {/* Consulting Highlights: RCA + Top Recommendations + Data Quality Snapshot */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <GlassCard
          title="Top Root Causes Identified"
          subtitle="Calculated strictly from active dataset metrics"
          glass
          action={
            <button
              onClick={() => onNavigate("root-cause")}
              className="text-xs text-blue-400 hover:text-blue-300 inline-flex items-center gap-1"
            >
              Full RCA <ArrowUpRight className="w-3.5 h-3.5" />
            </button>
          }
        >
          <div className="space-y-3">
            {rca.slice(0, 3).map((item) => (
              <div key={item.id} className="p-3 rounded-lg bg-slate-900/70 border border-slate-800/90 space-y-1">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-[11px] font-semibold uppercase tracking-wider text-violet-300">
                    {item.dimension}
                  </span>
                  <span
                    className={`px-2 py-0.5 rounded-full text-[10px] font-semibold ${
                      item.severity === "Critical"
                        ? "bg-rose-500/20 text-rose-300"
                        : "bg-amber-500/20 text-amber-300"
                    }`}
                  >
                    {item.severity}
                  </span>
                </div>
                <p className="text-xs font-medium text-slate-100">{item.title}</p>
              </div>
            ))}
          </div>
        </GlassCard>

        <GlassCard
          title="Priority Strategic Actions"
          subtitle="Evidence-based consulting recommendations"
          action={
            <button
              onClick={() => onNavigate("recommendations")}
              className="text-xs text-blue-400 hover:text-blue-300 inline-flex items-center gap-1"
            >
              Action Plan <ArrowUpRight className="w-3.5 h-3.5" />
            </button>
          }
        >
          <div className="space-y-3">
            {recs.slice(0, 3).map((rec) => (
              <div key={rec.id} className="p-3 rounded-lg bg-slate-900/60 border border-slate-800 space-y-1">
                <div className="flex items-center justify-between text-[11px]">
                  <span className="font-semibold text-blue-400">{rec.priority_level}</span>
                  <span className="text-slate-400">{rec.suggested_timeline}</span>
                </div>
                <p className="text-xs font-semibold text-slate-100">{rec.title}</p>
                <p className="text-[11px] text-emerald-300/90 line-clamp-2">{rec.expected_business_benefit}</p>
              </div>
            ))}
          </div>
        </GlassCard>

        <GlassCard
          title="Regional Health & Data Quality"
          subtitle={`Data Quality Score: ${cleaning?.before?.quality_score_pct ?? "—"}% → ${cleaning?.after?.quality_score_pct ?? "—"}%`}
          action={
            <button
              onClick={() => onNavigate("performance")}
              className="text-xs text-blue-400 hover:text-blue-300 inline-flex items-center gap-1"
            >
              Audit <ArrowUpRight className="w-3.5 h-3.5" />
            </button>
          }
        >
          <div className="space-y-2.5">
            {regions.map((r) => (
              <div
                key={r.region}
                onClick={() => onFilterDrill({ region: r.region })}
                className="cursor-pointer flex items-center justify-between p-2.5 rounded-lg bg-slate-900/50 hover:bg-slate-800/70 border border-slate-800/70 transition text-xs"
              >
                <div>
                  <span className="font-semibold text-slate-100">{r.region}</span>
                  <span className="text-slate-400 ml-2">{r.orders.toLocaleString()} orders</span>
                </div>
                <div className="text-right font-mono">
                  <span className="text-slate-200 mr-3">{formatCurrency(r.net_revenue)}</span>
                  <span className={r.profit_margin_pct < 5 ? "text-rose-400" : "text-emerald-400"}>
                    {r.profit_margin_pct.toFixed(1)}%
                  </span>
                </div>
              </div>
            ))}
            {!hasNet && (
              <div className="flex items-center gap-2 text-[11px] text-amber-300 bg-amber-500/10 border border-amber-500/20 rounded-lg p-2">
                <AlertTriangle className="w-3.5 h-3.5 shrink-0" />
                <span>Operating overhead absent; displaying Gross Profit basis.</span>
              </div>
            )}
          </div>
        </GlassCard>
      </div>
    </div>
  );
}
