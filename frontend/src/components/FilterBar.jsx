import React from "react";
import { Filter, RotateCcw } from "lucide-react";

export default function FilterBar({ filters, filterOptions, onChange, onReset }) {
  const regions = filterOptions?.regions || [];
  const categories = filterOptions?.categories || [];

  const hasActiveFilter =
    (filters.start_date && filters.start_date !== filterOptions?.min_date) ||
    (filters.end_date && filters.end_date !== filterOptions?.max_date) ||
    (filters.region && filters.region !== "All") ||
    (filters.category && filters.category !== "All");

  return (
    <div className="bg-[#0B1224]/90 border border-slate-800/80 rounded-xl px-4 py-3 flex flex-wrap items-center gap-3">
      <div className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-blue-400 mr-1">
        <Filter className="w-3.5 h-3.5" />
        <span>Global Filters</span>
      </div>

      <div className="flex items-center gap-2">
        <label className="text-xs text-slate-400">From</label>
        <input
          type="date"
          value={filters.start_date || filterOptions?.min_date || ""}
          min={filterOptions?.min_date || ""}
          max={filters.end_date || filterOptions?.max_date || ""}
          onChange={(e) => onChange({ ...filters, start_date: e.target.value })}
          className="bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-blue-500"
        />
      </div>

      <div className="flex items-center gap-2">
        <label className="text-xs text-slate-400">To</label>
        <input
          type="date"
          value={filters.end_date || filterOptions?.max_date || ""}
          min={filters.start_date || filterOptions?.min_date || ""}
          max={filterOptions?.max_date || ""}
          onChange={(e) => onChange({ ...filters, end_date: e.target.value })}
          className="bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-blue-500"
        />
      </div>

      <div className="flex items-center gap-2">
        <label className="text-xs text-slate-400">Region</label>
        <select
          value={filters.region || "All"}
          onChange={(e) => onChange({ ...filters, region: e.target.value })}
          className="bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-blue-500"
        >
          <option value="All">All Regions</option>
          {regions.map((r) => (
            <option key={r} value={r}>
              {r}
            </option>
          ))}
        </select>
      </div>

      <div className="flex items-center gap-2">
        <label className="text-xs text-slate-400">Category</label>
        <select
          value={filters.category || "All"}
          onChange={(e) => onChange({ ...filters, category: e.target.value })}
          className="bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-blue-500"
        >
          <option value="All">All Categories</option>
          {categories.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>
      </div>

      {hasActiveFilter && (
        <button
          onClick={onReset}
          className="ml-auto inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition"
        >
          <RotateCcw className="w-3.5 h-3.5" />
          Reset Filters
        </button>
      )}
    </div>
  );
}
