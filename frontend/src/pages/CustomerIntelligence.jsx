import React from "react";
import DataTable from "../components/DataTable";
import GlassCard from "../components/GlassCard";
import KpiCard from "../components/KpiCard";
import PlotlyChart from "../components/PlotlyChart";
import { CHART_COLORS, formatCurrency, formatCurrencyFull } from "../charts/chartTheme";
import { DollarSign, Repeat, UserCheck, Users } from "lucide-react";

export default function CustomerIntelligence({ bundle }) {
  const rfm = bundle?.rfm || {};
  const eda = bundle?.eda || {};
  const segs = rfm.segment_summary || [];
  const scatter = rfm.customer_scatter || [];
  const freqDist = eda.frequency_distribution || [];
  const custSegments = eda.customer_segments || [];

  if (!rfm.available) {
    return (
      <GlassCard title="Customer Intelligence & RFM Segmentation">
        <p className="text-sm text-amber-300">{rfm.reason || "Insufficient customer history for RFM analysis."}</p>
      </GlassCard>
    );
  }

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <KpiCard title="Total Active Customers" value={(rfm.total_customers || 0).toLocaleString()} subtitle="Unique non-cancelled buyers" icon={Users} accent="blue" />
        <KpiCard title="Avg Orders / Customer" value={Number(rfm.avg_orders_per_customer || 0).toFixed(2)} subtitle={`Retention: ${eda.kpis?.customer_retention_pct ?? 0}%`} icon={Repeat} accent="violet" />
        <KpiCard title="Avg Customer Spend" value={formatCurrency(rfm.avg_customer_spend)} subtitle={`AOV: ${formatCurrency(rfm.avg_order_value)}`} icon={DollarSign} accent="emerald" />
        <KpiCard
          title="Est. Historical CLV"
          value={rfm.clv_available ? formatCurrency(rfm.avg_historical_clv) : "Unavailable"}
          subtitle={rfm.clv_available ? "Annualized repeat profit potential" : "Requires >=3m repeat buyer depth"}
          icon={UserCheck}
          accent="amber"
        />
      </div>

      {/* RFM Charts */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <GlassCard title="RFM Customer Segments — Headcount vs. Revenue" subtitle="Highlights Champions versus At-Risk & Slipping cohorts">
          <PlotlyChart
            height={330}
            data={[
              {
                x: segs.map((s) => s.segment),
                y: segs.map((s) => s.customers),
                type: "bar",
                name: "Customers",
                marker: { color: CHART_COLORS.blue },
              },
              {
                x: segs.map((s) => s.segment),
                y: segs.map((s) => s.total_revenue),
                type: "bar",
                name: "Total Revenue ($)",
                yaxis: "y2",
                marker: { color: CHART_COLORS.violet },
              },
            ]}
            layout={{
              barmode: "group",
              yaxis: { title: "Customers" },
              yaxis2: { title: "Revenue ($)", overlaying: "y", side: "right", tickprefix: "$", gridcolor: "rgba(0,0,0,0)" },
            }}
          />
        </GlassCard>

        <GlassCard title="Recency vs. Monetary Value Map (RFM Scatter)" subtitle="Bottom-right = High-spend customers slipping into inactivity">
          <PlotlyChart
            height={330}
            data={[
              {
                x: scatter.map((p) => p.recency_days),
                y: scatter.map((p) => p.monetary),
                text: scatter.map((p) => `${p.customer_id} (${p.segment}) | Freq: ${p.frequency}`),
                mode: "markers",
                type: "scatter",
                marker: {
                  size: scatter.map((p) => Math.min(18, 5 + p.frequency * 2)),
                  color: scatter.map((p) =>
                    p.segment.includes("Champion") || p.segment.includes("Loyal")
                      ? CHART_COLORS.emerald
                      : p.segment.includes("Risk") || p.segment.includes("Hibernating")
                      ? CHART_COLORS.rose
                      : CHART_COLORS.blue
                  ),
                  opacity: 0.78,
                },
              },
            ]}
            layout={{
              xaxis: { title: "Recency (Days Since Last Purchase)" },
              yaxis: { title: "Monetary Spend ($)", tickprefix: "$" },
            }}
          />
        </GlassCard>
      </div>

      {/* Purchase Frequency & Account Segment */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <GlassCard title="Customer Purchase Frequency Distribution" subtitle="Identifies single-order acquisition dependency">
          <PlotlyChart
            height={280}
            data={[
              {
                x: freqDist.map((f) => f.bucket),
                y: freqDist.map((f) => f.customers),
                type: "bar",
                marker: { color: CHART_COLORS.indigo },
              },
            ]}
            layout={{ yaxis: { title: "Customer Count" } }}
          />
        </GlassCard>

        <GlassCard title="Account Tier Purchasing Patterns">
          <DataTable
            rows={custSegments}
            columns={[
              { key: "segment", label: "Account Tier" },
              { key: "customers", label: "Customers", align: "right", render: (v) => v.toLocaleString() },
              { key: "orders_per_customer", label: "Orders/Cust", align: "right" },
              { key: "net_revenue", label: "Net Revenue", align: "right", render: (v) => formatCurrencyFull(v) },
              { key: "avg_order_value", label: "AOV", align: "right", render: (v) => formatCurrencyFull(v) },
              { key: "profit_margin_pct", label: "Margin %", align: "right", render: (v) => `${v.toFixed(2)}%` },
            ]}
          />
        </GlassCard>
      </div>

      {/* Segment Summary Table */}
      <GlassCard title="RFM Lifecycle Segment Summary">
        <DataTable
          rows={segs}
          columns={[
            { key: "segment", label: "RFM Segment" },
            { key: "customers", label: "Customers", align: "right", render: (v) => v.toLocaleString() },
            { key: "customer_share_pct", label: "Cust %", align: "right", render: (v) => `${v}%` },
            { key: "total_revenue", label: "Total Spend", align: "right", render: (v) => formatCurrencyFull(v) },
            { key: "avg_recency_days", label: "Avg Recency (d)", align: "right" },
            { key: "avg_frequency", label: "Avg Freq", align: "right" },
            { key: "avg_monetary", label: "Avg Spend", align: "right", render: (v) => formatCurrencyFull(v) },
            { key: "avg_discount_pct", label: "Avg Disc %", align: "right", render: (v) => `${v.toFixed(1)}%` },
          ]}
        />
      </GlassCard>

      {/* High-Value & At-Risk Lists */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <GlassCard title="Top High-Value Champions & Loyal Customers">
          <DataTable
            maxHeight="300px"
            rows={rfm.high_value_customers || []}
            columns={[
              { key: "customer_id", label: "Customer ID" },
              { key: "segment", label: "Segment" },
              { key: "region", label: "Region" },
              { key: "frequency", label: "Orders", align: "right" },
              { key: "monetary", label: "Spend", align: "right", render: (v) => formatCurrencyFull(v) },
              { key: "rfm_code", label: "R-F-M", align: "right" },
            ]}
          />
        </GlassCard>

        <GlassCard title="Priority At-Risk High-Value Customers (Win-Back Targets)">
          <DataTable
            maxHeight="300px"
            rows={rfm.at_risk_customers || []}
            columns={[
              { key: "customer_id", label: "Customer ID" },
              { key: "segment", label: "Segment" },
              { key: "recency_days", label: "Inactive (d)", align: "right" },
              { key: "frequency", label: "Orders", align: "right" },
              { key: "monetary", label: "Spend", align: "right", render: (v) => formatCurrencyFull(v) },
              { key: "avg_discount_pct", label: "Avg Disc %", align: "right", render: (v) => `${v}%` },
            ]}
          />
        </GlassCard>
      </div>
    </div>
  );
}
