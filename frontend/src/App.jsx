import React, { useCallback, useEffect, useState } from "react";
import { AlertCircle, Loader2 } from "lucide-react";
import DataUploadModal from "./components/DataUploadModal";
import DashboardLayout from "./layouts/DashboardLayout";
import BusinessPerformance from "./pages/BusinessPerformance";
import CustomerIntelligence from "./pages/CustomerIntelligence";
import ExecutiveOverview from "./pages/ExecutiveOverview";
import ExecutiveReports from "./pages/ExecutiveReports";
import FinancialScenarioSimulator from "./pages/FinancialScenarioSimulator";
import PredictiveAnalytics from "./pages/PredictiveAnalytics";
import ProductInventoryAnalytics from "./pages/ProductInventoryAnalytics";
import RecommendationCenter from "./pages/RecommendationCenter";
import RootCauseAnalysis from "./pages/RootCauseAnalysis";
import SalesIntelligence from "./pages/SalesIntelligence";
import { api } from "./services/api";

export default function App() {
  const [activePage, setActivePage] = useState("overview");
  const [bundle, setBundle] = useState(null);
  const [businessContext, setBusinessContext] = useState(null);
  const [filters, setFilters] = useState({
    start_date: "",
    end_date: "",
    region: "All",
    category: "All",
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [uploadOpen, setUploadOpen] = useState(false);

  const loadAnalytics = useCallback(async (activeFilters) => {
    setLoading(true);
    setError("");
    try {
      const data = await api.getAnalyticsOverview(activeFilters);
      setBundle(data);
    } catch (err) {
      setError(err.message || "Unable to connect to ProfitPulse AI backend API.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    api.getBusinessUnderstanding().then(setBusinessContext).catch(() => {});
  }, []);

  useEffect(() => {
    loadAnalytics(filters);
  }, [filters, loadAnalytics]);

  const handleResetFilters = () => {
    setFilters({
      start_date: "",
      end_date: "",
      region: "All",
      category: "All",
    });
  };

  const handleFilterDrill = (partial) => {
    setFilters((prev) => ({
      ...prev,
      ...partial,
    }));
  };

  const handleDatasetUpdated = () => {
    const cleanFilters = { start_date: "", end_date: "", region: "All", category: "All" };
    setFilters(cleanFilters);
    loadAnalytics(cleanFilters);
  };

  const renderPage = () => {
    if (!bundle && loading) {
      return (
        <div className="flex flex-col items-center justify-center py-28 gap-3 text-slate-300">
          <Loader2 className="w-8 h-8 animate-spin text-blue-500" />
          <p className="text-sm font-medium">Running ProfitPulse AI Analytics & ML Pipeline...</p>
        </div>
      );
    }

    if (error && !bundle) {
      return (
        <div className="glass-panel rounded-2xl p-8 max-w-lg mx-auto my-12 text-center space-y-3">
          <AlertCircle className="w-8 h-8 text-rose-400 mx-auto" />
          <h3 className="text-base font-bold text-white">Backend Connection Error</h3>
          <p className="text-xs text-slate-300">{error}</p>
          <button
            onClick={() => loadAnalytics(filters)}
            className="px-4 py-2 rounded-lg text-xs font-semibold bg-blue-600 text-white"
          >
            Retry Connection
          </button>
        </div>
      );
    }

    if (bundle?.eda?.empty) {
      return (
        <div className="glass-panel rounded-2xl p-8 text-center space-y-3">
          <AlertCircle className="w-7 h-7 text-amber-400 mx-auto" />
          <h3 className="text-sm font-bold text-white">No Transactions Match Active Filters</h3>
          <p className="text-xs text-slate-400">Adjust the date range, region, or category filter to view results.</p>
          <button onClick={handleResetFilters} className="px-4 py-2 rounded-lg text-xs font-semibold bg-blue-600 text-white">
            Reset All Filters
          </button>
        </div>
      );
    }

    switch (activePage) {
      case "overview":
        return <ExecutiveOverview bundle={bundle} onNavigate={setActivePage} onFilterDrill={handleFilterDrill} />;
      case "performance":
        return <BusinessPerformance bundle={bundle} businessContext={businessContext} onFilterDrill={handleFilterDrill} />;
      case "sales":
        return <SalesIntelligence bundle={bundle} />;
      case "customers":
        return <CustomerIntelligence bundle={bundle} />;
      case "inventory":
        return <ProductInventoryAnalytics bundle={bundle} />;
      case "root-cause":
        return <RootCauseAnalysis bundle={bundle} />;
      case "predictive":
        return <PredictiveAnalytics bundle={bundle} />;
      case "recommendations":
        return <RecommendationCenter bundle={bundle} />;
      case "simulator":
        return <FinancialScenarioSimulator filters={filters} bundle={bundle} />;
      case "reports":
        return <ExecutiveReports filters={filters} bundle={bundle} />;
      default:
        return <ExecutiveOverview bundle={bundle} onNavigate={setActivePage} onFilterDrill={handleFilterDrill} />;
    }
  };

  return (
    <DashboardLayout
      activePage={activePage}
      onSelectPage={setActivePage}
      datasetInfo={bundle?.dataset}
      filters={filters}
      filterOptions={bundle?.filter_options}
      onFilterChange={setFilters}
      onResetFilters={handleResetFilters}
      onOpenUpload={() => setUploadOpen(true)}
      loading={loading}
    >
      {renderPage()}

      <DataUploadModal
        isOpen={uploadOpen}
        onClose={() => setUploadOpen(false)}
        onSuccess={handleDatasetUpdated}
        datasetInfo={bundle?.dataset}
      />
    </DashboardLayout>
  );
}
