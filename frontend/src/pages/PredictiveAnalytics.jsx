import React from "react";
import { AlertTriangle, BrainCircuit, Info } from "lucide-react";
import DataTable from "../components/DataTable";
import GlassCard from "../components/GlassCard";
import KpiCard from "../components/KpiCard";
import PlotlyChart from "../components/PlotlyChart";
import { CHART_COLORS, formatCurrency, formatCurrencyFull } from "../charts/chartTheme";

export default function PredictiveAnalytics({ bundle }) {
  const forecast = bundle?.forecast || {};
  const churn = bundle?.churn || {};

  const fcSeries = forecast.series || [];
  const hist = fcSeries.filter((s) => !s.is_forecast);
  const fut = fcSeries.filter((s) => s.is_forecast);

  return (
    <div className="space-y-6">
      {/* SECTION A: SALES FORECASTING */}
      <GlassCard
        title="Stage 5C: Sales Revenue Forecast with 95% Confidence Intervals"
        subtitle={forecast.available ? forecast.model_type : forecast.reason}
        glass
      >
        {forecast.available ? (
          <div className="space-y-5">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              <KpiCard
                title={`Projected ${forecast.horizon_months}M Total`}
                value={formatCurrency(forecast.projected_total_revenue)}
                subtitle={`Avg ${formatCurrency(forecast.projected_monthly_avg_revenue)} / mo`}
                accent="blue"
              />
              <KpiCard
                title="Forecast vs Recent Avg"
                value={`${forecast.projected_change_vs_recent_pct >= 0 ? "+" : ""}${forecast.projected_change_vs_recent_pct}%`}
                subtitle={`Recent Avg: ${formatCurrency(forecast.recent_monthly_avg_revenue)}`}
                delta={forecast.projected_change_vs_recent_pct}
                accent="violet"
              />
              <KpiCard
                title="Backtest MAPE"
                value={forecast.backtest_metrics?.available ? `${forecast.backtest_metrics.mape_pct}%` : "N/A"}
                subtitle={
                  forecast.backtest_metrics?.available
                    ? `${forecast.backtest_metrics.holdout_months}-mo holdout RMSE: ${formatCurrency(forecast.backtest_metrics.rmse)}`
                    : "Requires >=8 periods for holdout"
                }
                accent="emerald"
              />
              <KpiCard
                title="Residual Std Error"
                value={formatCurrency(forecast.residual_std_error)}
                subtitle="Used for 95% prediction bands"
                accent="amber"
              />
            </div>

            <PlotlyChart
              height={350}
              data={[
                {
                  x: hist.map((p) => p.period),
                  y: hist.map((p) => p.actual_revenue),
                  type: "scatter",
                  mode: "lines+markers",
                  name: "Actual Net Revenue",
                  line: { color: CHART_COLORS.blue, width: 3 },
                },
                {
                  x: fcSeries.map((p) => p.period),
                  y: fcSeries.map((p) => p.predicted_revenue),
                  type: "scatter",
                  mode: "lines+markers",
                  name: "Model Fit / Forecast",
                  line: { color: CHART_COLORS.violet, width: 2.5, dash: "dot" },
                },
                {
                  x: [...fut.map((p) => p.period), ...[...fut].reverse().map((p) => p.period)],
                  y: [...fut.map((p) => p.ci_upper_95), ...[...fut].reverse().map((p) => p.ci_lower_95)],
                  fill: "toself",
                  fillcolor: "rgba(139, 92, 246, 0.18)",
                  line: { color: "transparent" },
                  name: "95% Confidence Interval",
                  type: "scatter",
                },
              ]}
              layout={{ yaxis: { title: "Net Revenue ($)", tickprefix: "$" } }}
            />
          </div>
        ) : (
          <div className="flex items-center gap-2 text-xs text-amber-300 py-3">
            <AlertTriangle className="w-4 h-4 shrink-0" />
            <span>{forecast.reason}</span>
          </div>
        )}
      </GlassCard>

      {/* SECTION B: CUSTOMER CHURN ML MODEL */}
      <GlassCard
        title="Stage 5B: Customer Churn Risk Machine-Learning Engine"
        subtitle={churn.available ? `Selected Classifier: ${churn.selected_model} | Cohort: ${churn.cohort_size?.toLocaleString()} customers` : churn.reason}
      >
        {churn.available ? (
          <div className="space-y-6">
            <div className="p-3 rounded-xl bg-blue-500/10 border border-blue-500/25 text-xs text-blue-200 flex items-start gap-2">
              <BrainCircuit className="w-4 h-4 text-blue-400 shrink-0 mt-0.5" />
              <div>
                <span className="font-semibold">Leakage-Free Churn Definition: </span>
                <span>{churn.churn_definition}</span>
              </div>
            </div>

            <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
              <KpiCard title="ROC-AUC" value={churn.evaluation_metrics?.roc_auc?.toFixed(3)} subtitle="Test set discrimination" accent="violet" />
              <KpiCard title="Accuracy" value={`${(churn.evaluation_metrics?.accuracy * 100).toFixed(1)}%`} subtitle="Holdout accuracy" accent="blue" />
              <KpiCard title="Precision" value={`${(churn.evaluation_metrics?.precision * 100).toFixed(1)}%`} subtitle="Positive predictive value" accent="emerald" />
              <KpiCard title="Recall" value={`${(churn.evaluation_metrics?.recall * 100).toFixed(1)}%`} subtitle="Churn capture rate" accent="amber" />
              <KpiCard title="F1 Score" value={churn.evaluation_metrics?.f1_score?.toFixed(3)} subtitle={`Observed churn: ${churn.observed_churn_rate_pct}%`} accent="violet" />
            </div>

            <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
              <GlassCard title="Predicted Customer Churn Risk Distribution">
                <PlotlyChart
                  height={280}
                  data={[
                    {
                      x: (churn.risk_distribution || []).map((r) => r.risk_tier),
                      y: (churn.risk_distribution || []).map((r) => r.customers),
                      type: "bar",
                      name: "Customers",
                      marker: {
                        color: [CHART_COLORS.emerald, CHART_COLORS.amber, CHART_COLORS.rose],
                      },
                    },
                    {
                      x: (churn.risk_distribution || []).map((r) => r.risk_tier),
                      y: (churn.risk_distribution || []).map((r) => r.revenue_exposed),
                      type: "scatter",
                      mode: "lines+markers",
                      name: "Revenue Exposed ($)",
                      yaxis: "y2",
                      line: { color: CHART_COLORS.blue, width: 2.5 },
                    },
                  ]}
                  layout={{
                    yaxis: { title: "Customers" },
                    yaxis2: { title: "Revenue ($)", overlaying: "y", side: "right", tickprefix: "$", gridcolor: "rgba(0,0,0,0)" },
                  }}
                />
              </GlassCard>

              <GlassCard title="Top Predictive Churn Drivers (Feature Importance)">
                <PlotlyChart
                  height={280}
                  data={[
                    {
                      y: [...(churn.feature_importance || [])].reverse().map((f) => f.feature),
                      x: [...(churn.feature_importance || [])].reverse().map((f) => f.importance_pct),
                      type: "bar",
                      orientation: "h",
                      marker: { color: CHART_COLORS.violet },
                    },
                  ]}
                  layout={{
                    margin: { l: 170, r: 20, t: 20, b: 40 },
                    xaxis: { title: "Relative Importance (%)", ticksuffix: "%" },
                  }}
                />
              </GlassCard>
            </div>

            {/* Model comparison & Confusion matrix */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
              <div className="lg:col-span-2">
                <GlassCard title="Model Benchmark Comparison">
                  <DataTable
                    rows={churn.model_comparison || []}
                    columns={[
                      { key: "model", label: "Classifier" },
                      { key: "roc_auc", label: "ROC-AUC", align: "right" },
                      { key: "accuracy", label: "Accuracy", align: "right" },
                      { key: "precision", label: "Precision", align: "right" },
                      { key: "recall", label: "Recall", align: "right" },
                      { key: "f1_score", label: "F1", align: "right" },
                    ]}
                  />
                </GlassCard>
              </div>
              <GlassCard title="Holdout Confusion Matrix">
                <div className="grid grid-cols-2 gap-2.5 text-center text-xs font-mono">
                  <div className="p-3 rounded-lg bg-emerald-500/10 border border-emerald-500/25">
                    <p className="text-[10px] text-slate-400">True Retained (TN)</p>
                    <p className="text-lg font-bold text-emerald-300 mt-1">{churn.confusion_matrix?.tn}</p>
                  </div>
                  <div className="p-3 rounded-lg bg-amber-500/10 border border-amber-500/25">
                    <p className="text-[10px] text-slate-400">False Alarm (FP)</p>
                    <p className="text-lg font-bold text-amber-300 mt-1">{churn.confusion_matrix?.fp}</p>
                  </div>
                  <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/25">
                    <p className="text-[10px] text-slate-400">Missed Churn (FN)</p>
                    <p className="text-lg font-bold text-rose-300 mt-1">{churn.confusion_matrix?.fn}</p>
                  </div>
                  <div className="p-3 rounded-lg bg-blue-500/10 border border-blue-500/25">
                    <p className="text-[10px] text-slate-400">True Churned (TP)</p>
                    <p className="text-lg font-bold text-blue-300 mt-1">{churn.confusion_matrix?.tp}</p>
                  </div>
                </div>
              </GlassCard>
            </div>

            <GlassCard title="High-Risk Customers Flagged for Immediate Retention Outreach">
              <DataTable
                maxHeight="300px"
                rows={churn.high_risk_customers || []}
                columns={[
                  { key: "customer_id", label: "Customer ID" },
                  { key: "region", label: "Region" },
                  { key: "customer_segment", label: "Tier" },
                  { key: "orders", label: "Orders", align: "right" },
                  { key: "lifetime_spend", label: "Spend", align: "right", render: (v) => formatCurrencyFull(v) },
                  { key: "avg_discount_pct", label: "Avg Disc %", align: "right", render: (v) => `${v}%` },
                  { key: "days_inactive", label: "Inactive (d)", align: "right" },
                  {
                    key: "churn_probability_pct",
                    label: "Churn Prob",
                    align: "right",
                    render: (v) => <span className="text-rose-400 font-semibold">{v}%</span>,
                  },
                ]}
              />
            </GlassCard>

            {/* Explicit Model Limitations */}
            <div className="p-4 rounded-xl bg-slate-900/75 border border-slate-800 space-y-2">
              <p className="text-xs font-semibold uppercase tracking-wider text-amber-400 flex items-center gap-1.5">
                <Info className="w-4 h-4" />
                Model Scope & Limitations
              </p>
              <ul className="space-y-1 text-xs text-slate-300 list-disc pl-5">
                {[...(churn.limitations || []), ...(forecast.limitations || [])].map((lim, i) => (
                  <li key={i}>{lim}</li>
                ))}
              </ul>
            </div>
          </div>
        ) : (
          <div className="flex items-center gap-2 text-xs text-amber-300 py-3">
            <AlertTriangle className="w-4 h-4 shrink-0" />
            <span>{churn.reason}</span>
          </div>
        )}
      </GlassCard>
    </div>
  );
}
