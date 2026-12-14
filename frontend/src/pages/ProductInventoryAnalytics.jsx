import React from "react";
import { AlertOctagon, Archive, CheckCircle, Package } from "lucide-react";
import DataTable from "../components/DataTable";
import GlassCard from "../components/GlassCard";
import KpiCard from "../components/KpiCard";
import PlotlyChart from "../components/PlotlyChart";
import { CHART_COLORS, formatCurrency, formatCurrencyFull } from "../charts/chartTheme";

export default function ProductInventoryAnalytics({ bundle }) {
  const prof = bundle?.profitability || {};
  const inv = bundle?.inventory || {};
  const lossSkus = prof.loss_making_skus || [];
  const topSkus = prof.top_profit_skus || [];
  const allSkus = inv.all_skus || [];
  const invSum = inv.summary || {};

  return (
    <div className="space-y-6">
      {/* Profitability & Inventory KPIs */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <KpiCard
          title="Loss-Making SKUs"
          value={(prof.summary?.loss_making_sku_count || 0).toLocaleString()}
          subtitle={`Loss-making lines: ${(prof.summary?.loss_making_order_count || 0).toLocaleString()}`}
          icon={AlertOctagon}
          accent="rose"
        />
        <KpiCard
          title="Discount Leakage"
          value={formatCurrency(prof.summary?.discount_leakage)}
          subtitle={`${prof.summary?.discount_leakage_pct_of_gross ?? 0}% of gross revenue`}
          icon={Package}
          accent="amber"
        />
        <KpiCard
          title="Stockout Risk SKUs"
          value={inv.available ? invSum.stockout_risk_count : "N/A"}
          subtitle={inv.available ? `Exposed Rev: ${formatCurrency(invSum.stockout_revenue_exposed)}` : "Inventory data absent"}
          icon={AlertOctagon}
          accent="rose"
        />
        <KpiCard
          title="Overstock Capital Locked"
          value={inv.available ? formatCurrency(invSum.overstock_capital_locked) : "N/A"}
          subtitle={inv.available ? `${invSum.slow_moving_count} slow-moving SKUs (>120d)` : "Inventory data absent"}
          icon={Archive}
          accent="violet"
        />
      </div>

      {/* Top Profitable vs Loss-Making SKUs */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <GlassCard title="Top Profit-Contributing SKUs" subtitle="Core margin engines to protect and scale">
          <PlotlyChart
            height={320}
            data={[
              {
                y: [...topSkus].reverse().map((s) => s.product_name),
                x: [...topSkus].reverse().map((s) => s.profit),
                type: "bar",
                orientation: "h",
                marker: { color: CHART_COLORS.emerald },
              },
            ]}
            layout={{
              margin: { l: 175, r: 20, t: 20, b: 40 },
              xaxis: { title: "Total Profit ($)", tickprefix: "$" },
            }}
          />
        </GlassCard>

        <GlassCard
          title={lossSkus.length > 0 ? "Loss-Making SKUs (Negative Total Profit)" : "Lowest-Margin SKUs"}
          subtitle="Products bleeding margin due to discount stacking and thin COGS spread"
        >
          {(() => {
            const chartRows = lossSkus.length > 0 ? lossSkus.slice(0, 10) : (prof.thin_margin_skus || []).slice(0, 10);
            return (
              <PlotlyChart
                height={320}
                data={[
                  {
                    y: [...chartRows].reverse().map((s) => s.product_name),
                    x: [...chartRows].reverse().map((s) => s.profit),
                    type: "bar",
                    orientation: "h",
                    marker: { color: CHART_COLORS.rose },
                  },
                ]}
                layout={{
                  margin: { l: 175, r: 20, t: 20, b: 40 },
                  xaxis: { title: "Total Profit ($)", tickprefix: "$" },
                }}
              />
            );
          })()}
        </GlassCard>
      </div>

      {/* Loss-making SKU table */}
      <GlassCard title="SKU Profitability & Discount Leakage Audit">
        <DataTable
          maxHeight="320px"
          rows={[...lossSkus, ...(prof.thin_margin_skus || [])]}
          emptyMessage="No loss-making or thin-margin SKUs (<8%) detected under current filters."
          columns={[
            { key: "product_id", label: "SKU" },
            { key: "product_name", label: "Product" },
            { key: "category", label: "Category" },
            { key: "units_sold", label: "Units", align: "right" },
            { key: "net_revenue", label: "Net Rev", align: "right", render: (v) => formatCurrencyFull(v) },
            {
              key: "profit",
              label: "Profit",
              align: "right",
              render: (v) => (
                <span className={v < 0 ? "text-rose-400 font-semibold" : "text-amber-300"}>{formatCurrencyFull(v)}</span>
              ),
            },
            { key: "profit_margin_pct", label: "Margin %", align: "right", render: (v) => `${v.toFixed(2)}%` },
            { key: "avg_discount_pct", label: "Avg Disc %", align: "right", render: (v) => `${v.toFixed(1)}%` },
            { key: "return_rate_pct", label: "Return %", align: "right", render: (v) => `${v.toFixed(1)}%` },
          ]}
        />
      </GlassCard>

      {/* Inventory Section */}
      {inv.available ? (
        <>
          <GlassCard
            title="Inventory Optimization Matrix — Daily Velocity vs. Days of Supply"
            subtitle="Red = Imminent Stockout Risk | Amber = Slow-Moving / Overstock (>120d) | Emerald = Healthy"
          >
            <PlotlyChart
              height={320}
              data={[
                {
                  x: allSkus.map((s) => s.daily_velocity),
                  y: allSkus.map((s) => Math.min(s.days_of_supply, 400)),
                  text: allSkus.map(
                    (s) => `${s.product_name} (${s.inventory_status})<br>Stock: ${s.inventory_on_hand} units | Value: ${formatCurrencyFull(s.stock_value)}`
                  ),
                  mode: "markers",
                  type: "scatter",
                  marker: {
                    size: allSkus.map((s) => Math.min(24, Math.max(8, Math.sqrt(s.stock_value) / 3))),
                    color: allSkus.map((s) =>
                      s.inventory_status === "Stockout Risk"
                        ? CHART_COLORS.rose
                        : s.inventory_status === "Slow-Moving / Overstock"
                        ? CHART_COLORS.amber
                        : CHART_COLORS.emerald
                    ),
                    opacity: 0.85,
                  },
                },
              ]}
              layout={{
                xaxis: { title: "Daily Sales Velocity (Units / Day)" },
                yaxis: { title: "Days of Inventory on Hand (Capped at 400d)" },
              }}
            />
          </GlassCard>

          <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
            <GlassCard title="Imminent Stockout Risk SKUs" subtitle="Reorder immediately to avoid lost high-margin sales">
              <DataTable
                maxHeight="300px"
                rows={inv.stockout_risk_skus || []}
                emptyMessage="No SKUs currently at stockout risk."
                columns={[
                  { key: "product_name", label: "Product" },
                  { key: "inventory_on_hand", label: "On Hand", align: "right" },
                  { key: "reorder_point", label: "ROP", align: "right" },
                  {
                    key: "days_of_supply",
                    label: "Days Left",
                    align: "right",
                    render: (v) => <span className="text-rose-400 font-semibold">{v}d</span>,
                  },
                  { key: "recommended_action", label: "Recommended Action" },
                ]}
              />
            </GlassCard>

            <GlassCard title="Slow-Moving / Overstock SKUs (>120 Days Supply)" subtitle="Release tied-up working capital via bundles & liquidation">
              <DataTable
                maxHeight="300px"
                rows={inv.slow_moving_skus || []}
                emptyMessage="No slow-moving SKUs detected."
                columns={[
                  { key: "product_name", label: "Product" },
                  { key: "inventory_on_hand", label: "On Hand", align: "right" },
                  { key: "days_of_supply", label: "Supply (d)", align: "right" },
                  { key: "stock_value", label: "Stock Value", align: "right", render: (v) => formatCurrencyFull(v) },
                  { key: "recommended_action", label: "Recommended Action" },
                ]}
              />
            </GlassCard>
          </div>
        </>
      ) : (
        <GlassCard title="Inventory Optimization & Stockout Risk">
          <div className="flex items-center gap-2 text-xs text-slate-300">
            <CheckCircle className="w-4 h-4 text-amber-400" />
            <span>{inv.reason}</span>
          </div>
        </GlassCard>
      )}
    </div>
  );
}
