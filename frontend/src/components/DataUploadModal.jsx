import React, { useState } from "react";
import { CheckCircle2, Download, RefreshCw, Upload, X, AlertCircle } from "lucide-react";
import { api } from "../services/api";

export default function DataUploadModal({ isOpen, onClose, onSuccess, datasetInfo }) {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [uploadReport, setUploadReport] = useState(null);

  if (!isOpen) return null;

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) {
      setError("Please select a .csv or .xlsx file first.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const res = await api.uploadDataset(file);
      setUploadReport(res);
      onSuccess();
    } catch (err) {
      setError(err.message || "Failed to process uploaded file.");
    } finally {
      setLoading(false);
    }
  };

  const handleReset = async () => {
    setLoading(true);
    setError("");
    setUploadReport(null);
    try {
      await api.resetSimulated();
      onSuccess();
      onClose();
    } catch (err) {
      setError(err.message || "Failed to restore simulated dataset.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm p-4">
      <div className="glass-panel rounded-2xl w-full max-w-xl p-6 relative">
        <button
          onClick={onClose}
          className="absolute top-4 right-4 text-slate-400 hover:text-white p-1 rounded-lg"
          aria-label="Close modal"
        >
          <X className="w-5 h-5" />
        </button>

        <h2 className="text-lg font-bold text-white">Dataset Ingestion & Data Quality Manager</h2>
        <p className="text-xs text-slate-400 mt-1">
          Replace the active dataset with your own CSV or Excel (.xlsx) export. ProfitPulse AI automatically maps columns,
          deduplicates rows, repairs data types, handles outliers, and audits before-and-after quality.
        </p>

        <div className="mt-4 p-3 rounded-xl bg-slate-900/70 border border-slate-800 flex flex-wrap items-center justify-between gap-2 text-xs">
          <div>
            <span className="text-slate-400">Active Source: </span>
            <span className="font-semibold text-white">{datasetInfo?.name}</span>
          </div>
          <span
            className={`px-2 py-0.5 rounded-full font-semibold ${
              datasetInfo?.is_simulated
                ? "bg-amber-500/15 text-amber-300 border border-amber-500/30"
                : "bg-emerald-500/15 text-emerald-300 border border-emerald-500/30"
            }`}
          >
            {datasetInfo?.is_simulated ? "SIMULATED DATA" : "CUSTOM UPLOAD"}
          </span>
        </div>

        <form onSubmit={handleUpload} className="mt-4 space-y-3">
          <label className="block border-2 border-dashed border-slate-700 hover:border-blue-500/70 rounded-xl p-5 text-center cursor-pointer transition bg-slate-900/40">
            <Upload className="w-6 h-6 text-blue-400 mx-auto mb-2" />
            <p className="text-sm font-medium text-slate-200">
              {file ? file.name : "Click to choose CSV or Excel (.xlsx) file"}
            </p>
            <p className="text-xs text-slate-400 mt-1">
              Supports order_date, product_name, category, region, quantity, unit_price, discount_pct, costs & inventory
            </p>
            <input
              type="file"
              accept=".csv,.xlsx,.xls"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="hidden"
            />
          </label>

          {error && (
            <div className="flex items-start gap-2 p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-xs text-rose-300">
              <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}

          {uploadReport && (
            <div className="p-3 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-xs text-emerald-200 space-y-1">
              <div className="flex items-center gap-1.5 font-semibold">
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                <span>Cleaned & Loaded {uploadReport.dataset.clean_row_count.toLocaleString()} valid rows</span>
              </div>
              <p className="text-emerald-300/80">
                Removed {uploadReport.cleaning_summary.actions_taken.duplicates_removed} duplicates and{" "}
                {uploadReport.cleaning_summary.actions_taken.invalid_rows_removed} invalid rows; imputed{" "}
                {uploadReport.cleaning_summary.actions_taken.missing_values_imputed} missing values.
              </p>
            </div>
          )}

          <div className="flex flex-wrap items-center justify-between gap-2 pt-2">
            <div className="flex items-center gap-2">
              <a
                href={api.getSampleTemplateUrl("csv")}
                className="inline-flex items-center gap-1 text-xs text-blue-400 hover:text-blue-300"
              >
                <Download className="w-3.5 h-3.5" />
                Sample CSV
              </a>
              <span className="text-slate-600">|</span>
              <a
                href={api.getSampleTemplateUrl("xlsx")}
                className="inline-flex items-center gap-1 text-xs text-violet-400 hover:text-violet-300"
              >
                <Download className="w-3.5 h-3.5" />
                Sample Excel
              </a>
            </div>

            <div className="flex items-center gap-2">
              {!datasetInfo?.is_simulated && (
                <button
                  type="button"
                  onClick={handleReset}
                  disabled={loading}
                  className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700"
                >
                  <RefreshCw className="w-3.5 h-3.5" />
                  Restore Simulated
                </button>
              )}
              <button
                type="submit"
                disabled={loading}
                className="px-4 py-2 rounded-lg text-xs font-semibold bg-gradient-to-r from-blue-600 to-violet-600 hover:from-blue-500 hover:to-violet-500 text-white disabled:opacity-50"
              >
                {loading ? "Processing..." : "Upload & Analyze"}
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
}
