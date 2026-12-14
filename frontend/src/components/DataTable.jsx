import React from "react";

export default function DataTable({ columns, rows, maxHeight = "360px", emptyMessage = "No records found." }) {
  if (!rows || rows.length === 0) {
    return <p className="text-xs text-slate-400 py-6 text-center">{emptyMessage}</p>;
  }

  return (
    <div className="overflow-auto rounded-lg border border-slate-800/80" style={{ maxHeight }}>
      <table className="min-w-full text-left text-xs">
        <thead className="sticky top-0 bg-[#0B1224] border-b border-slate-800 text-slate-400 uppercase tracking-wider">
          <tr>
            {columns.map((col) => (
              <th key={col.key} className={`px-3.5 py-2.5 font-semibold whitespace-nowrap ${col.align === "right" ? "text-right" : ""}`}>
                {col.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-800/60">
          {rows.map((row, idx) => (
            <tr key={idx} className="hover:bg-slate-800/35 transition-colors">
              {columns.map((col) => (
                <td
                  key={col.key}
                  className={`px-3.5 py-2.5 text-slate-200 whitespace-nowrap ${col.align === "right" ? "text-right font-mono" : ""}`}
                >
                  {col.render ? col.render(row[col.key], row) : row[col.key] ?? "—"}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
