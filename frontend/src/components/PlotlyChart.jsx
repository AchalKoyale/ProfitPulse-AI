import React, { useEffect, useRef } from "react";
import Plotly from "plotly.js-dist-min";
import { baseChartLayout } from "../charts/chartTheme";

export default function PlotlyChart({ data, layout = {}, height = 320, onPointClick }) {
  const containerRef = useRef(null);

  useEffect(() => {
    const el = containerRef.current;
    if (!el || !data) return;

    const mergedLayout = baseChartLayout({
      ...layout,
      autosize: true,
      height,
    });

    const config = {
      responsive: true,
      displayModeBar: "hover",
      displaylogo: false,
      modeBarButtonsToRemove: ["lasso2d", "select2d", "autoScale2d"],
    };

    Plotly.newPlot(el, data, mergedLayout, config);

    if (onPointClick) {
      el.on("plotly_click", (eventData) => {
        if (eventData?.points?.length) {
          onPointClick(eventData.points[0]);
        }
      });
    }

    const observer = new ResizeObserver(() => {
      if (el) Plotly.Plots.resize(el);
    });
    observer.observe(el);

    return () => {
      observer.disconnect();
      if (el) Plotly.purge(el);
    };
  }, [data, layout, height, onPointClick]);

  return <div ref={containerRef} className="w-full" style={{ minHeight: height }} />;
}
