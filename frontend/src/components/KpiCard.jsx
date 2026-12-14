import React from "react";

export default function KpiCard({
  title,
  value,
  subtitle,
  delta,
  deltaPositiveGood = true,
  icon: Icon,
  accent = "blue",
}) {
  const accentMap = {
    blue: "from-blue-500/20 to-indigo-500/5 text-blue-400 border-blue-500/20",
    violet: "from-violet-500/20 to-purple-500/5 text-violet-400 border-violet-500/20",
    emerald: "from-emerald-500/20 to-teal-500/5 text-emerald-400 border-emerald-500/20",
    amber: "from-amber-500/20 to-orange-500/5 text-amber-400 border-amber-500/20",
    rose: "from-rose-500/20 to-pink-500/5 text-rose-400 border-rose-500/20",
  };

  const hasDelta = delta !== undefined && delta !== null && !Number.isNaN(Number(delta));
  const isPositive = Number(delta) >= 0;
  const isGood = deltaPositiveGood ? isPositive : !isPositive;

  return (
    <div className="card-surface rounded-xl p-4 flex flex-col justify-between gap-3">
      <div className="flex items-start justify-between gap-2">
        <div>
          <p className="text-xs font-medium uppercase tracking-wider text-slate-400">{title}</p>
          <p className="mt-1.5 text-2xl font-bold tracking-tight text-white font-mono">{value}</p>
        </div>
        {Icon && (
          <div className={`p-2.5 rounded-lg bg-gradient-to-br border ${accentMap[accent] || accentMap.blue}`}>
            <Icon className="w-4 h-4" />
          </div>
        )}
      </div>

      <div className="flex items-center justify-between text-xs">
        <span className="text-slate-400 truncate">{subtitle}</span>
        {hasDelta && (
          <span
            className={`px-2 py-0.5 rounded-full font-medium font-mono ${
              isGood ? "bg-emerald-500/15 text-emerald-300" : "bg-rose-500/15 text-rose-300"
            }`}
          >
            {isPositive ? "+" : ""}
            {Number(delta).toFixed(2)}%
          </span>
        )}
      </div>
    </div>
  );
}
