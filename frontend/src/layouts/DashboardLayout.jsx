import React, { useState } from "react";
import {
  Activity,
  BarChart3,
  BrainCircuit,
  Boxes,
  FileText,
  Layers,
  Lightbulb,
  Menu,
  SearchCheck,
  SlidersHorizontal,
  TrendingUp,
  UploadCloud,
  Users,
  X,
} from "lucide-react";
import FilterBar from "../components/FilterBar";

export const NAV_ITEMS = [
  { id: "overview", label: "Executive Overview", icon: Activity },
  { id: "performance", label: "Business Performance", icon: BarChart3 },
  { id: "sales", label: "Sales Intelligence", icon: TrendingUp },
  { id: "customers", label: "Customer Intelligence", icon: Users },
  { id: "inventory", label: "Product & Inventory", icon: Boxes },
  { id: "root-cause", label: "Root Cause Analysis", icon: SearchCheck },
  { id: "predictive", label: "Predictive Analytics", icon: BrainCircuit },
  { id: "recommendations", label: "Recommendation Center", icon: Lightbulb },
  { id: "simulator", label: "Financial Simulator", icon: SlidersHorizontal },
  { id: "reports", label: "Executive Reports", icon: FileText },
];

export default function DashboardLayout({
  activePage,
  onSelectPage,
  datasetInfo,
  filters,
  filterOptions,
  onFilterChange,
  onResetFilters,
  onOpenUpload,
  loading,
  children,
}) {
  const [mobileOpen, setMobileOpen] = useState(false);

  const navContent = (
    <div className="flex flex-col h-full">
      <div className="px-5 py-5 border-b border-slate-800/80 flex items-center gap-3">
        <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-blue-500 to-violet-600 flex items-center justify-center shadow-lg shadow-blue-500/20">
          <Layers className="w-5 h-5 text-white" />
        </div>
        <div>
          <h1 className="text-sm font-bold tracking-tight text-white">ProfitPulse AI</h1>
          <p className="text-[11px] text-slate-400">Decision Intelligence</p>
        </div>
      </div>

      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const active = activePage === item.id;
          return (
            <button
              key={item.id}
              onClick={() => {
                onSelectPage(item.id);
                setMobileOpen(false);
              }}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-medium transition ${
                active
                  ? "bg-gradient-to-r from-blue-600/25 to-violet-600/20 text-white border border-blue-500/35 shadow-sm"
                  : "text-slate-400 hover:text-slate-100 hover:bg-slate-800/50 border border-transparent"
              }`}
            >
              <Icon className={`w-4 h-4 shrink-0 ${active ? "text-blue-400" : "text-slate-500"}`} />
              <span className="truncate">{item.label}</span>
            </button>
          );
        })}
      </nav>

      <div className="p-4 border-t border-slate-800/80 space-y-3">
        <div className="rounded-xl bg-slate-900/80 border border-slate-800 p-3 text-xs space-y-1.5">
          <div className="flex items-center justify-between">
            <span className="text-slate-400">Data Mode</span>
            <span
              className={`px-2 py-0.5 rounded-full text-[10px] font-semibold ${
                datasetInfo?.is_simulated
                  ? "bg-amber-500/15 text-amber-300 border border-amber-500/30"
                  : "bg-emerald-500/15 text-emerald-300 border border-emerald-500/30"
              }`}
            >
              {datasetInfo?.is_simulated ? "SIMULATED" : "UPLOADED"}
            </span>
          </div>
          <p className="text-slate-200 font-medium truncate" title={datasetInfo?.name}>
            {datasetInfo?.name || "Loading..."}
          </p>
          <p className="text-slate-400 font-mono text-[11px]">
            {datasetInfo ? `${datasetInfo.filtered_row_count?.toLocaleString()} / ${datasetInfo.clean_row_count?.toLocaleString()} rows` : "—"}
          </p>
        </div>

        <button
          onClick={onOpenUpload}
          className="w-full inline-flex items-center justify-center gap-2 px-3 py-2.5 rounded-xl text-xs font-semibold bg-gradient-to-r from-blue-600 to-violet-600 hover:from-blue-500 hover:to-violet-500 text-white shadow-lg shadow-blue-950/50 transition"
        >
          <UploadCloud className="w-4 h-4" />
          Upload CSV / Excel
        </button>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex bg-[#060B18] text-slate-100">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex lg:w-64 lg:flex-col lg:fixed lg:inset-y-0 bg-[#080F20] border-r border-slate-800/80 z-30">
        {navContent}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="fixed inset-0 bg-black/70" onClick={() => setMobileOpen(false)} />
          <div className="relative w-72 max-w-[85vw] bg-[#080F20] border-r border-slate-800 z-10">
            <button
              onClick={() => setMobileOpen(false)}
              className="absolute top-4 right-4 text-slate-400 hover:text-white"
              aria-label="Close navigation"
            >
              <X className="w-5 h-5" />
            </button>
            {navContent}
          </div>
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 lg:pl-64 flex flex-col min-w-0">
        <header className="sticky top-0 z-20 bg-[#060B18]/85 backdrop-blur-md border-b border-slate-800/80 px-4 sm:px-6 py-3">
          <div className="flex items-center justify-between gap-3">
            <div className="flex items-center gap-3 min-w-0">
              <button
                onClick={() => setMobileOpen(true)}
                className="lg:hidden p-2 rounded-lg bg-slate-900 border border-slate-800 text-slate-300"
                aria-label="Open navigation"
              >
                <Menu className="w-4 h-4" />
              </button>
              <div className="min-w-0">
                <h2 className="text-base sm:text-lg font-bold text-white truncate">
                  {NAV_ITEMS.find((n) => n.id === activePage)?.label || "Executive Overview"}
                </h2>
                <p className="text-xs text-slate-400 hidden sm:block">
                  End-to-End Business Consulting, Predictive Risk & Strategic Decision Intelligence
                </p>
              </div>
            </div>

            <div className="flex items-center gap-2">
              {datasetInfo?.is_simulated && (
                <span className="hidden md:inline-flex items-center px-2.5 py-1 rounded-full text-[11px] font-medium bg-amber-500/10 text-amber-300 border border-amber-500/25">
                  Simulated Dataset Active
                </span>
              )}
              {loading && (
                <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-medium bg-blue-500/15 text-blue-300 border border-blue-500/30">
                  <span className="w-2 h-2 rounded-full bg-blue-400 animate-pulse" />
                  Syncing
                </span>
              )}
              <button
                onClick={onOpenUpload}
                className="lg:hidden inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-blue-600 text-white"
              >
                <UploadCloud className="w-3.5 h-3.5" />
                Upload
              </button>
            </div>
          </div>

          <div className="mt-3">
            <FilterBar
              filters={filters}
              filterOptions={filterOptions}
              onChange={onFilterChange}
              onReset={onResetFilters}
            />
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 space-y-6 max-w-[1600px] w-full mx-auto">{children}</main>
      </div>
    </div>
  );
}
