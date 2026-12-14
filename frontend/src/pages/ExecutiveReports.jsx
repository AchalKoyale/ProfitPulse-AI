import React, { useState } from "react";
import { Download, FileSpreadsheet, FileText, Loader2 } from "lucide-react";
import GlassCard from "../components/GlassCard";
import { api } from "../services/api";
import { formatCurrencyFull } from "../charts/chartTheme";

const REPORT_SECTIONS = [
  "1. Executive Summary",
  "2. Business Background",
  "3. Problem Statement",
  "4. Dataset Description",
  "5. Data Cleaning Methodology",
  "6. Exploratory Data Analysis",
  "7. Key Findings",
  "8. Root Cause Analysis",
  "9. Predictive Analytics Results",
  "10. Strategic Business Recommendations",
  "11. Financial Impact Scenarios",
  "12. Implementation Roadmap",
  "13. Analytical & Model Limitations",
  "14. Final Conclusion",
];

const CSV_EXPORTS = [
  { id: "cleaned_transactions", title: "Cleaned & Validated Transactions", desc: "Full deduplicated, imputed, and reconciled order dataset" },
  { id: "product_performance", title: "Product & SKU Profitability", desc: "SKU-level net revenue, profit, margin %, discount & return rate" },
  { id: "rfm_at_risk", title: "At-Risk RFM Customers", desc: "High-value slipping and hibernating customers for CRM win-back" },
  { id: "churn_high_risk", title: "ML Churn High-Risk Cohort", desc: "Customers with highest predicted 90-day churn probabilities" },
  { id: "inventory_actions", title: "Inventory Optimization Plan", desc: "Days of supply, stockout risk, overstock value & reorder actions" },
  { id: "recommendations", title: "Strategic Recommendations Matrix", desc: "Prioritized consulting actions, timelines, benefits & KPIs" },
];

export default function ExecutiveReports({ filters, bundle }) {
  const [downloadingPdf, setDownloadingPdf] = useState(false);
  const [error, setError] = useState("");

  const kpis = bundle?.eda?.kpis || {};
  const ds = bundle?.dataset || {};

  const handleDownloadPdf = async () => {
    setDownloadingPdf(true);
    setError("");
    try {
      await api.downloadPdfReport(filters);
    } catch (err) {
      setError(err.message || "PDF download failed.");
    } finally {
      setDownloadingPdf(false);
    }
  };

  return (
    <div className="space-y-6">
      <GlassCard
        title="Stage 9: Executive Business Consulting Report (PDF)"
        subtitle="Generates a board-ready 14-section consulting report reflecting your active dataset and applied filters."
        glass
        action={
          <button
            onClick={handleDownloadPdf}
            disabled={downloadingPdf}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl text-xs font-semibold bg-gradient-to-r from-blue-600 to-violet-600 hover:from-blue-500 hover:to-violet-500 text-white shadow-lg"
          >
            {downloadingPdf ? <Loader2 className="w-4 h-4 animate-spin" /> : <FileText className="w-4 h-4" />}
            {downloadingPdf ? "Generating PDF..." : "Download Executive PDF Report"}
          </button>
        }
      >
        {error && <p className="text-xs text-rose-400 mb-3">{error}</p>}

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs mb-5">
          <div className="p-3.5 rounded-xl bg-slate-900/70 border border-slate-800">
            <p className="text-slate-400">Report Scope</p>
            <p className="font-semibold text-white mt-1">{ds.name}</p>
            <p className="text-slate-400 mt-0.5">{ds.filtered_row_count?.toLocaleString()} analyzed rows</p>
          </div>
          <div className="p-3.5 rounded-xl bg-slate-900/70 border border-slate-800">
            <p className="text-slate-400">Net Revenue & Profit</p>
            <p className="font-semibold font-mono text-blue-400 mt-1">{formatCurrencyFull(kpis.total_revenue)}</p>
            <p className="text-slate-300 font-mono mt-0.5">
              {kpis.profit_basis}: {formatCurrencyFull(kpis.total_profit)} ({kpis.profit_margin_pct}%)
            </p>
          </div>
          <div className="p-3.5 rounded-xl bg-slate-900/70 border border-slate-800">
            <p className="text-slate-400">Included Consulting Findings</p>
            <p className="font-semibold text-white mt-1">
              {bundle?.root_cause?.total_findings || 0} Root Causes • {bundle?.recommendations?.total_recommendations || 0} Recommendations
            </p>
            <p className="text-slate-400 mt-0.5">Includes ML metrics & Financial Scenario table</p>
          </div>
        </div>

        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2.5">
            Included 14-Section Report Blueprint
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2">
            {REPORT_SECTIONS.map((sec) => (
              <div key={sec} className="px-3 py-2 rounded-lg bg-slate-900/60 border border-slate-800/80 text-xs text-slate-200">
                {sec}
              </div>
            ))}
          </div>
        </div>
      </GlassCard>

      <GlassCard title="Analytical CSV Data Exports" subtitle="Download granular calculation tables for downstream BI, ERP, or CRM workflows">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {CSV_EXPORTS.map((exp) => (
            <div key={exp.id} className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 flex flex-col justify-between gap-3">
              <div>
                <div className="flex items-center gap-2 text-slate-100 font-semibold text-xs">
                  <FileSpreadsheet className="w-4 h-4 text-emerald-400 shrink-0" />
                  <span>{exp.title}</span>
                </div>
                <p className="text-[11px] text-slate-400 mt-1.5">{exp.desc}</p>
              </div>
              <a
                href={api.getCsvExportUrl(exp.id, filters)}
                className="inline-flex items-center justify-center gap-1.5 px-3 py-2 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-100 border border-slate-700 transition"
              >
                <Download className="w-3.5 h-3.5" />
                Export CSV
              </a>
            </div>
          ))}
        </div>
      </GlassCard>
    </div>
  );
}
