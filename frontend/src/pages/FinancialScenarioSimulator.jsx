import React, { useEffect, useState } from "react";
import { AlertCircle, RotateCcw, SlidersHorizontal } from "lucide-react";
import GlassCard from "../components/GlassCard";
import PlotlyChart from "../components/PlotlyChart";
import { api } from "../services/api";
import { CHART_COLORS, formatCurrencyFull } from "../charts/chartTheme";

export default function FinancialScenarioSimulator({ filters, bundle }) {
  const baselineAvgDisc = Number(bundle?.eda?.kpis?.avg_discount_pct || 18);

  const [params, setParams] = useState({
    price_change_pct: 2.0,
    discount_rate_pct: Math.max(0, Math.round((baselineAvgDisc - 6) * 10) / 10),
    marketing_spend_change_pct: -5.0,
    retention_rate_delta_pts: 4.0,
    operating_cost_change_pct: -3.0,
  });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const executeSimulation = async (nextParams) => {
    setLoading(true);
    setError("");
    try {
      const res = await api.runSimulation({ ...nextParams, ...filters });
      setResult(res);
    } catch (err) {
      setError(err.message || "Simulation failed.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    executeSimulation(params);
  }, [filters.start_date, filters.end_date, filters.region, filters.category, bundle?.dataset?.dataset_id]);

  const handleSlider = (key, value) => {
    const updated = { ...params, [key]: Number(value) };
    setParams(updated);
  };

  const resetTurnaround = () => {
    const defaults = {
      price_change_pct: 2.0,
      discount_rate_pct: 12.0,
      marketing_spend_change_pct: -5.0,
      retention_rate_delta_pts: 4.0,
      operating_cost_change_pct: -3.0,
    };
    setParams(defaults);
    executeSimulation(defaults);
  };

  const ab = result?.actual_baseline || {};
  const se = result?.scenario_estimate || {};
  const deltas = result?.deltas || {};
  const caps = result?.capabilities || {};

  return (
    <div className="space-y-6">
      <GlassCard
        title="Stage 8: Financial Impact What-If Simulator"
        subtitle="Model strategic price, discount, marketing, retention, and opex adjustments against historical actuals."
        glass
        action={
          <div className="flex items-center gap-2">
            <button
              onClick={resetTurnaround}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              Turnaround Preset
            </button>
            <button
              onClick={() => executeSimulation(params)}
              disabled={loading}
              className="px-4 py-1.5 rounded-lg text-xs font-semibold bg-gradient-to-r from-blue-600 to-violet-600 hover:from-blue-500 hover:to-violet-500 text-white"
            >
              {loading ? "Simulating..." : "Run Simulation"}
            </button>
          </div>
        }
      >
        <div className="p-3 rounded-xl bg-amber-500/10 border border-amber-500/25 text-xs text-amber-200 flex items-center gap-2">
          <AlertCircle className="w-4 h-4 text-amber-400 shrink-0" />
          <span>{result?.notice || "ACTUAL BASELINE figures reflect historical transactions; SCENARIO ESTIMATE figures are modeled projections."}</span>
        </div>
      </GlassCard>

      {error && <p className="text-xs text-rose-400">{error}</p>}

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-5">
        {/* Controls */}
        <GlassCard title="Management Decision Levers" subtitle="Adjust sliders and click Run Simulation">
          <div className="space-y-4 text-xs">
            {[
              { key: "price_change_pct", label: "Product List Price Change (%)", min: -20, max: 25, step: 0.5, unit: "%" },
              { key: "discount_rate_pct", label: "Target Average Discount Rate (%)", min: 0, max: 40, step: 0.5, unit: "%" },
              { key: "marketing_spend_change_pct", label: "Marketing Spend Change (%)", min: -50, max: 60, step: 1, unit: "%" },
              { key: "retention_rate_delta_pts", label: "Customer Retention Lift (pts)", min: -10, max: 20, step: 0.5, unit: " pts" },
              { key: "operating_cost_change_pct", label: "Operating Overhead Change (%)", min: -30, max: 30, step: 0.5, unit: "%" },
            ].map((ctrl) => (
              <div key={ctrl.key} className="space-y-1.5">
                <div className="flex justify-between">
                  <span className="text-slate-300 font-medium">{ctrl.label}</span>
                  <span className="font-mono font-semibold text-blue-400">
                    {params[ctrl.key] > 0 && ctrl.key !== "discount_rate_pct" ? "+" : ""}
                    {params[ctrl.key]}
                    {ctrl.unit}
                  </span>
                </div>
                <input
                  type="range"
                  min={ctrl.min}
                  max={ctrl.max}
                  step={ctrl.step}
                  value={params[ctrl.key]}
                  onChange={(e) => handleSlider(ctrl.key, e.target.value)}
                  className="w-full accent-violet-500 cursor-pointer"
                />
              </div>
            ))}

            <button
              onClick={() => executeSimulation(params)}
              disabled={loading}
              className="w-full mt-2 py-2.5 rounded-xl text-xs font-semibold bg-gradient-to-r from-blue-600 to-violet-600 text-white inline-flex items-center justify-center gap-2"
            >
              <SlidersHorizontal className="w-4 h-4" />
              Recalculate Scenario Impact
            </button>
          </div>
        </GlassCard>

        {/* Results Comparison */}
        <div className="xl:col-span-2 space-y-5">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            <div className="card-surface rounded-xl p-4 space-y-2">
              <p className="text-xs text-slate-400 uppercase tracking-wider">Net Revenue</p>
              <p className="text-xs text-slate-400">Actual: <span className="font-mono text-slate-200">{formatCurrencyFull(ab.net_revenue)}</span></p>
              <p className="text-lg font-bold font-mono text-blue-400">Est: {formatCurrencyFull(se.net_revenue)}</p>
              {deltas.net_revenue && (
                <p className={`text-xs font-mono ${deltas.net_revenue.absolute >= 0 ? "text-emerald-400" : "text-rose-400"}`}>
                  {deltas.net_revenue.absolute >= 0 ? "+" : ""}{formatCurrencyFull(deltas.net_revenue.absolute)} ({deltas.net_revenue.pct}%)
                </p>
              )}
            </div>

            <div className="card-surface rounded-xl p-4 space-y-2">
              <p className="text-xs text-slate-400 uppercase tracking-wider">Gross Profit & Margin</p>
              <p className="text-xs text-slate-400">
                Actual: <span className="font-mono text-slate-200">{formatCurrencyFull(ab.gross_profit)} ({ab.gross_margin_pct}%)</span>
              </p>
              <p className="text-lg font-bold font-mono text-violet-400">
                Est: {formatCurrencyFull(se.gross_profit)} ({se.gross_margin_pct}%)
              </p>
              {deltas.gross_profit && (
                <p className={`text-xs font-mono ${deltas.gross_profit.absolute >= 0 ? "text-emerald-400" : "text-rose-400"}`}>
                  {deltas.gross_profit.absolute >= 0 ? "+" : ""}{formatCurrencyFull(deltas.gross_profit.absolute)} ({deltas.gross_margin_pts >= 0 ? "+" : ""}{deltas.gross_margin_pts} pts)
                </p>
              )}
            </div>

            <div className="card-surface rounded-xl p-4 space-y-2">
              <p className="text-xs text-slate-400 uppercase tracking-wider">Net Profit (Full Cost Basis)</p>
              {caps.net_profit_available ? (
                <>
                  <p className="text-xs text-slate-400">
                    Actual: <span className="font-mono text-slate-200">{formatCurrencyFull(ab.net_profit)} ({ab.net_margin_pct}%)</span>
                  </p>
                  <p className="text-lg font-bold font-mono text-emerald-400">
                    Est: {formatCurrencyFull(se.net_profit)} ({se.net_margin_pct}%)
                  </p>
                  {deltas.net_profit && (
                    <p className={`text-xs font-mono ${deltas.net_profit.absolute >= 0 ? "text-emerald-400" : "text-rose-400"}`}>
                      {deltas.net_profit.absolute >= 0 ? "+" : ""}{formatCurrencyFull(deltas.net_profit.absolute)} ({deltas.net_margin_pts >= 0 ? "+" : ""}{deltas.net_margin_pts} pts)
                    </p>
                  )}
                </>
              ) : (
                <p className="text-xs text-amber-300">{caps.net_profit_note}</p>
              )}
            </div>
          </div>

          <GlassCard title="Actual Baseline vs. Modeled Scenario Comparison">
            <PlotlyChart
              height={290}
              data={[
                {
                  x: ["Net Revenue", "Gross Profit", ...(caps.net_profit_available ? ["Net Profit"] : [])],
                  y: [ab.net_revenue, ab.gross_profit, ...(caps.net_profit_available ? [ab.net_profit] : [])],
                  type: "bar",
                  name: "Actual Baseline ($)",
                  marker: { color: CHART_COLORS.slate },
                },
                {
                  x: ["Net Revenue", "Gross Profit", ...(caps.net_profit_available ? ["Net Profit"] : [])],
                  y: [se.net_revenue, se.gross_profit, ...(caps.net_profit_available ? [se.net_profit] : [])],
                  type: "bar",
                  name: "Scenario Estimate ($)",
                  marker: { color: CHART_COLORS.violet },
                },
              ]}
              layout={{ barmode: "group", yaxis: { title: "Amount ($)", tickprefix: "$" } }}
            />
          </GlassCard>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <GlassCard title="Customer Lifetime Value (CLV) Impact">
              {caps.clv_available ? (
                <div className="space-y-1 text-xs">
                  <p className="text-slate-400">Actual Historical CLV: <span className="font-mono text-white">{formatCurrencyFull(ab.customer_lifetime_value)}</span></p>
                  <p className="text-base font-bold font-mono text-emerald-400">Scenario Est. CLV: {formatCurrencyFull(se.customer_lifetime_value)}</p>
                  <p className="text-slate-400">{caps.clv_note}</p>
                </div>
              ) : (
                <p className="text-xs text-amber-300">{caps.clv_note}</p>
              )}
            </GlassCard>

            <GlassCard title="Transparent Elasticity Assumptions">
              <ul className="space-y-1 text-[11px] text-slate-300 list-disc pl-4">
                {(result?.model_assumptions || []).map((a, i) => (
                  <li key={i}>{a}</li>
                ))}
              </ul>
            </GlassCard>
          </div>
        </div>
      </div>
    </div>
  );
}
