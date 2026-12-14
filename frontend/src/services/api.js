const API_BASE = import.meta.env.VITE_API_URL || "/api";

function buildQuery(filters = {}) {
  const params = new URLSearchParams();
  if (filters.start_date) params.set("start_date", filters.start_date);
  if (filters.end_date) params.set("end_date", filters.end_date);
  if (filters.region && filters.region !== "All") params.set("region", filters.region);
  if (filters.category && filters.category !== "All") params.set("category", filters.category);
  const qs = params.toString();
  return qs ? `?${qs}` : "";
}

async function handleResponse(res) {
  if (!res.ok) {
    let msg = `API error (${res.status})`;
    try {
      const payload = await res.json();
      msg = payload.detail || payload.message || msg;
    } catch {
      // ignore json parse failure
    }
    throw new Error(msg);
  }
  return res.json();
}

export const api = {
  async getHealth() {
    const res = await fetch(`${API_BASE}/health`);
    return handleResponse(res);
  },

  async getBusinessUnderstanding() {
    const res = await fetch(`${API_BASE}/business-understanding`);
    return handleResponse(res);
  },

  async getAnalyticsOverview(filters = {}) {
    const res = await fetch(`${API_BASE}/analytics/overview${buildQuery(filters)}`);
    return handleResponse(res);
  },

  async uploadDataset(file) {
    const formData = new FormData();
    formData.append("file", file);
    const res = await fetch(`${API_BASE}/data/upload`, {
      method: "POST",
      body: formData,
    });
    return handleResponse(res);
  },

  async resetSimulated() {
    const res = await fetch(`${API_BASE}/data/reset-simulated`, { method: "POST" });
    return handleResponse(res);
  },

  async runSimulation(payload) {
    const res = await fetch(`${API_BASE}/simulator/run`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    return handleResponse(res);
  },

  async downloadPdfReport(filters = {}, simRequest = null) {
    const res = await fetch(`${API_BASE}/reports/pdf${buildQuery(filters)}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: simRequest ? JSON.stringify(simRequest) : null,
    });
    if (!res.ok) {
      throw new Error("Failed to generate PDF report");
    }
    const blob = await res.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "profitpulse_executive_report.pdf";
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
  },

  getCsvExportUrl(exportType, filters = {}) {
    return `${API_BASE}/reports/csv/${exportType}${buildQuery(filters)}`;
  },

  getSampleTemplateUrl(fmt) {
    return `${API_BASE}/data/sample-template/${fmt}`;
  },
};
