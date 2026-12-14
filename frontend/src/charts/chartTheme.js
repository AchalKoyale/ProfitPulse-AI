export const CHART_COLORS = {
  blue: "#3B82F6",
  indigo: "#6366F1",
  violet: "#8B5CF6",
  cyan: "#06B6D4",
  emerald: "#10B981",
  amber: "#F59E0B",
  rose: "#F43F5E",
  slate: "#94A3B8",
};

export function baseChartLayout(overrides = {}) {
  return {
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)",
    font: {
      family: "Inter, system-ui, sans-serif",
      color: "#CBD5E1",
      size: 11.5,
    },
    margin: { l: 54, r: 62, t: 34, b: 54 },
    xaxis: {
      gridcolor: "rgba(51, 65, 85, 0.35)",
      zerolinecolor: "rgba(71, 85, 105, 0.45)",
      tickfont: { size: 11, color: "#94A3B8" },
      ...(overrides.xaxis || {}),
    },
    yaxis: {
      gridcolor: "rgba(51, 65, 85, 0.35)",
      zerolinecolor: "rgba(71, 85, 105, 0.45)",
      tickfont: { size: 11, color: "#94A3B8" },
      ...(overrides.yaxis || {}),
    },
    legend: {
      orientation: "h",
      y: -0.22,
      x: 0,
      font: { size: 11, color: "#CBD5E1" },
      ...(overrides.legend || {}),
    },
    hoverlabel: {
      bgcolor: "#0F172A",
      bordercolor: "#6366F1",
      font: { color: "#F8FAFC", size: 12 },
    },
    ...overrides,
  };
}

export const formatCurrency = (val) => {
  if (val === null || val === undefined || Number.isNaN(Number(val))) return "N/A";
  const num = Number(val);
  const abs = Math.abs(num);
  const sign = num < 0 ? "-" : "";
  if (abs >= 1_000_000) return `${sign}$${(abs / 1_000_000).toFixed(2)}M`;
  return `${sign}$${abs.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
};

export const formatCurrencyFull = (val) => {
  if (val === null || val === undefined || Number.isNaN(Number(val))) return "N/A";
  const num = Number(val);
  const sign = num < 0 ? "-" : "";
  return `${sign}$${Math.abs(num).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
};
