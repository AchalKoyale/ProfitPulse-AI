import React from "react";
import { AlertCircle, SearchCheck, ShieldAlert } from "lucide-react";
import GlassCard from "../components/GlassCard";
import PlotlyChart from "../components/PlotlyChart";
import { CHART_COLORS } from "../charts/chartTheme";

export default function RootCauseAnalysis({ bundle }) {
  const rca = bundle?.root_cause || {};
  const findings = rca.findings || [];
  const profSummary = bundle?.profitability?.summary || {};

  return (
    <div className="space-y-6">
      <GlassCard
        title="Stage 6: Evidence-Based Root Cause Diagnostic"
        subtitle={`Every finding below is calculated directly from the active dataset (${rca.profit_basis || "Profit"} basis). Zero invented insights.`}
        glass
      >
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
          <div className="p-3.5 rounded-xl bg-slate-900/70 border border-slate-800">
            <p className="text-slate-400">Low-Discount (&lt;20%) Margin</p>
            <p className="text-xl font-bold font-mono text-emerald-400 mt-1">
              {Number(profSummary.low_discount_margin_pct || 0).toFixed(2)}%
            </p>
          </div>
          <div className="p-3.5 rounded-xl bg-slate-900/70 border border-slate-800">
            <p className="text-slate-400">Heavy-Discount (&gt;=20%) Margin</p>
            <p className="text-xl font-bold font-mono text-rose-400 mt-1">
              {Number(profSummary.heavy_discount_margin_pct || 0).toFixed(2)}%
            </p>
          </div>
          <div className="p-3.5 rounded-xl bg-slate-900/70 border border-slate-800">
            <p className="text-slate-400">Root Causes Verified</p>
            <p className="text-xl font-bold font-mono text-blue-400 mt-1">{findings.length} Diagnostic Drivers</p>
          </div>
        </div>
      </GlassCard>

      {/* Margin Comparison Chart */}
      <GlassCard
        title="Category Margin Spread & Discount Intensity"
        subtitle="Visualizing where discounting and returns drive structural underperformance"
      >
        <PlotlyChart
          height={290}
          data={[
            {
              x: (bundle?.eda?.category_performance || []).map((c) => c.category),
              y: (bundle?.eda?.category_performance || []).map((c) => c.profit_margin_pct),
              type: "bar",
              name: "Profit Margin (%)",
              marker: { color: CHART_COLORS.blue },
            },
            {
              x: (bundle?.eda?.category_performance || []).map((c) => c.category),
              y: (bundle?.eda?.category_performance || []).map((c) => c.avg_discount_pct),
              type: "bar",
              name: "Avg Discount (%)",
              marker: { color: CHART_COLORS.amber },
            },
            {
              x: (bundle?.eda?.category_performance || []).map((c) => c.category),
              y: (bundle?.eda?.category_performance || []).map((c) => c.return_rate_pct),
              type: "bar",
              name: "Return Rate (%)",
              marker: { color: CHART_COLORS.rose },
            },
          ]}
          layout={{ barmode: "group", yaxis: { title: "Rate (%)", ticksuffix: "%" } }}
        />
      </GlassCard>

      {/* Structured Findings Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {findings.map((f) => (
          <div key={f.id} className="card-surface rounded-xl p-5 space-y-3">
            <div className="flex items-start justify-between gap-3">
              <div className="flex items-center gap-2">
                {f.severity === "Critical" ? (
                  <ShieldAlert className="w-4 h-4 text-rose-400 shrink-0" />
                ) : (
                  <AlertCircle className="w-4 h-4 text-amber-400 shrink-0" />
                )}
                <span className="text-xs font-semibold uppercase tracking-wider text-violet-300">{f.dimension}</span>
              </div>
              <span
                className={`px-2.5 py-0.5 rounded-full text-[11px] font-semibold ${
                  f.severity === "Critical"
                    ? "bg-rose-500/20 text-rose-300 border border-rose-500/30"
                    : f.severity === "High"
                    ? "bg-amber-500/20 text-amber-300 border border-amber-500/30"
                    : "bg-blue-500/20 text-blue-300 border border-blue-500/30"
                }`}
              >
                {f.severity}
              </span>
            </div>

            <h3 className="text-sm font-bold text-white leading-snug">{f.title}</h3>
            <p className="text-xs text-slate-300 leading-relaxed">{f.root_cause}</p>

            <div className="pt-2 border-t border-slate-800/80">
              <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-400 mb-2 flex items-center gap-1.5">
                <SearchCheck className="w-3.5 h-3.5 text-blue-400" />
                Supporting Computed Evidence
              </p>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
                {Object.entries(f.evidence_metrics || {}).slice(0, 6).map(([k, v]) => (
                  <div key={k} className="bg-slate-900/80 rounded-lg px-2.5 py-1.5 border border-slate-800/70">
                    <p className="text-[10px] text-slate-400 truncate">{k.replace(/_/g, " ")}</p>
                    <p className="text-xs font-semibold font-mono text-slate-100 mt-0.5 truncate">
                      {typeof v === "number" ? v.toLocaleString(undefined, { maximumFractionDigits: 2 }) : String(v)}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
