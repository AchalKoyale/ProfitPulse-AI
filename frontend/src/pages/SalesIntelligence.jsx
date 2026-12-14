import React from "react";
import DataTable from "../components/DataTable";
import GlassCard from "../components/GlassCard";
import PlotlyChart from "../components/PlotlyChart";
import { CHART_COLORS, formatCurrencyFull } from "../charts/chartTheme";

export default function SalesIntelligence({ bundle }) {
  const eda = bundle?.eda || {};
  const monthly = eda.monthly_trends || [];
  const seasonal = eda.seasonal_trends || [];
  const dow = eda.day_of_week_trends || [];
  const discounts = eda.discount_impact || [];
  const payments = eda.payment_methods || [];

  return (
    <div className="space-y-6">
      {/* Discount Impact & Monthly Growth */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <GlassCard
          title="Discount Band Impact on Revenue & Profit Margin"
          subtitle="Quantifies how margin collapses once discount depth crosses 20%"
        >
          <PlotlyChart
            height={330}
            data={[
              {
                x: discounts.map((d) => d.discount_band),
                y: discounts.map((d) => d.net_revenue),
                type: "bar",
                name: "Net Revenue ($)",
                marker: { color: CHART_COLORS.blue },
              },
              {
                x: discounts.map((d) => d.discount_band),
                y: discounts.map((d) => d.profit_margin_pct),
                type: "scatter",
                mode: "lines+markers",
                name: "Profit Margin (%)",
                yaxis: "y2",
                line: { color: CHART_COLORS.rose, width: 3 },
                marker: { size: 8 },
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
              },
            }}
          />
        </GlassCard>

        <GlassCard
          title="Month-over-Month Revenue Growth & Average Discount"
          subtitle="Tracks revenue volatility alongside promotional discount escalation"
        >
          <PlotlyChart
            height={330}
            data={[
              {
                x: monthly.map((m) => m.year_month),
                y: monthly.map((m) => m.mom_growth_pct),
                type: "bar",
                name: "MoM Growth (%)",
                marker: {
                  color: monthly.map((m) => (m.mom_growth_pct >= 0 ? CHART_COLORS.emerald : CHART_COLORS.rose)),
                },
              },
              {
                x: monthly.map((m) => m.year_month),
                y: monthly.map((m) => m.avg_discount_pct),
                type: "scatter",
                mode: "lines+markers",
                name: "Avg Discount (%)",
                yaxis: "y2",
                line: { color: CHART_COLORS.amber, width: 2.5 },
              },
            ]}
            layout={{
              yaxis: { title: "MoM Growth (%)", ticksuffix: "%" },
              yaxis2: {
                title: "Avg Discount (%)",
                overlaying: "y",
                side: "right",
                ticksuffix: "%",
                gridcolor: "rgba(0,0,0,0)",
              },
            }}
          />
        </GlassCard>
      </div>

      {/* Seasonality & Day of Week */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <GlassCard title="Calendar Seasonality (Monthly Aggregation)" subtitle="Identifies seasonal revenue peaks and margin troughs">
          <PlotlyChart
            height={300}
            data={[
              {
                x: seasonal.map((s) => s.month),
                y: seasonal.map((s) => s.net_revenue),
                type: "scatter",
                mode: "lines+markers",
                fill: "tozeroy",
                fillcolor: "rgba(99, 102, 241, 0.14)",
                line: { color: CHART_COLORS.indigo, width: 2.5 },
                name: "Net Revenue",
              },
              {
                x: seasonal.map((s) => s.month),
                y: seasonal.map((s) => s.profit),
                type: "scatter",
                mode: "lines+markers",
                line: { color: CHART_COLORS.emerald, width: 2.5 },
                name: "Profit",
              },
            ]}
            layout={{ yaxis: { title: "Amount ($)", tickprefix: "$" } }}
          />
        </GlassCard>

        <GlassCard title="Day-of-Week Order & Revenue Velocity" subtitle="Weekly purchasing cadence">
          <PlotlyChart
            height={300}
            data={[
              {
                x: dow.map((d) => d.day),
                y: dow.map((d) => d.net_revenue),
                type: "bar",
                name: "Net Revenue ($)",
                marker: { color: CHART_COLORS.violet },
              },
            ]}
            layout={{ yaxis: { title: "Net Revenue ($)", tickprefix: "$" } }}
          />
        </GlassCard>
      </div>

      {/* Tables */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <GlassCard title="Discount Tier Breakdown">
          <DataTable
            rows={discounts}
            columns={[
              { key: "discount_band", label: "Discount Band" },
              { key: "orders", label: "Orders", align: "right", render: (v) => v.toLocaleString() },
              { key: "net_revenue", label: "Net Revenue", align: "right", render: (v) => formatCurrencyFull(v) },
              { key: "discount_given", label: "Discount Given", align: "right", render: (v) => formatCurrencyFull(v) },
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
              { key: "return_rate_pct", label: "Return %", align: "right", render: (v) => `${v.toFixed(1)}%` },
            ]}
          />
        </GlassCard>

        <GlassCard title="Payment Method & Return Friction">
          <DataTable
            rows={payments}
            columns={[
              { key: "payment_method", label: "Payment Method" },
              { key: "orders", label: "Orders", align: "right", render: (v) => v.toLocaleString() },
              { key: "net_revenue", label: "Net Revenue", align: "right", render: (v) => formatCurrencyFull(v) },
              {
                key: "return_rate_pct",
                label: "Return Rate",
                align: "right",
                render: (v) => (
                  <span className={v > 10 ? "text-rose-400 font-semibold" : "text-slate-200"}>{v.toFixed(2)}%</span>
                ),
              },
            ]}
          />
        </GlassCard>
      </div>
    </div>
  );
}
