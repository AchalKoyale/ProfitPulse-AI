import React, { useState } from "react";
import { Calendar, CheckSquare, Gauge, Lightbulb, Target } from "lucide-react";
import GlassCard from "../components/GlassCard";

export default function RecommendationCenter({ bundle }) {
  const [horizonFilter, setHorizonFilter] = useState("All");
  const recs = bundle?.recommendations?.recommendations || [];

  const filtered = horizonFilter === "All" ? recs : recs.filter((r) => r.horizon === horizonFilter);

  return (
    <div className="space-y-6">
      <GlassCard
        title="Stage 7: Strategic Consulting Recommendation Center"
        subtitle="Actionable, evidence-backed initiatives prioritized by business impact, feasibility, and execution horizon."
        glass
        action={
          <div className="flex flex-wrap gap-1.5">
            {["All", "Short-Term", "Medium-Term", "Long-Term"].map((h) => (
              <button
                key={h}
                onClick={() => setHorizonFilter(h)}
                className={`px-3 py-1.5 rounded-lg text-xs font-medium transition ${
                  horizonFilter === h
                    ? "bg-blue-600 text-white"
                    : "bg-slate-900 text-slate-300 border border-slate-700 hover:bg-slate-800"
                }`}
              >
                {h}
              </button>
            ))}
          </div>
        }
      >
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
          {["Short-Term", "Medium-Term", "Long-Term"].map((hz) => {
            const count = recs.filter((r) => r.horizon === hz).length;
            return (
              <div key={hz} className="p-3.5 rounded-xl bg-slate-900/70 border border-slate-800 flex items-center justify-between">
                <div>
                  <p className="text-slate-400">{hz} Strategy</p>
                  <p className="text-lg font-bold text-white mt-0.5">{count} Initiatives</p>
                </div>
                <Calendar className="w-5 h-5 text-violet-400" />
              </div>
            );
          })}
        </div>
      </GlassCard>

      {/* Detailed Recommendation Cards */}
      <div className="space-y-4">
        {filtered.map((rec) => (
          <div key={rec.id} className="card-surface rounded-xl p-5 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-2.5">
                <div className="p-2 rounded-lg bg-blue-500/15 border border-blue-500/30 text-blue-400">
                  <Lightbulb className="w-4 h-4" />
                </div>
                <div>
                  <span className="text-[11px] font-mono text-slate-400">{rec.id} • {rec.horizon}</span>
                  <h3 className="text-sm sm:text-base font-bold text-white">{rec.title}</h3>
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-2 text-xs">
                <span
                  className={`px-2.5 py-1 rounded-full font-semibold ${
                    rec.priority_level.startsWith("P0")
                      ? "bg-rose-500/20 text-rose-300 border border-rose-500/30"
                      : rec.priority_level.startsWith("P1")
                      ? "bg-amber-500/20 text-amber-300 border border-amber-500/30"
                      : "bg-blue-500/20 text-blue-300 border border-blue-500/30"
                  }`}
                >
                  {rec.priority_level}
                </span>
                <span className="px-2.5 py-1 rounded-full bg-slate-800 text-slate-200 border border-slate-700">
                  Difficulty: {rec.implementation_difficulty}
                </span>
                <span className="px-2.5 py-1 rounded-full bg-violet-500/15 text-violet-300 border border-violet-500/30">
                  {rec.suggested_timeline}
                </span>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
              <div className="p-3.5 rounded-xl bg-slate-900/60 border border-slate-800/80 space-y-1.5">
                <p className="font-semibold uppercase tracking-wider text-rose-300">Identified Problem</p>
                <p className="text-slate-200 leading-relaxed">{rec.identified_problem}</p>
              </div>
              <div className="p-3.5 rounded-xl bg-slate-900/60 border border-slate-800/80 space-y-1.5">
                <p className="font-semibold uppercase tracking-wider text-blue-300">Supporting Evidence</p>
                <p className="text-slate-200 leading-relaxed">{rec.supporting_evidence}</p>
              </div>
              <div className="p-3.5 rounded-xl bg-slate-900/60 border border-slate-800/80 space-y-1.5">
                <p className="font-semibold uppercase tracking-wider text-violet-300 flex items-center gap-1.5">
                  <CheckSquare className="w-3.5 h-3.5" /> Recommended Action
                </p>
                <p className="text-slate-200 leading-relaxed">{rec.recommended_action}</p>
              </div>
              <div className="p-3.5 rounded-xl bg-emerald-950/25 border border-emerald-500/25 space-y-1.5">
                <p className="font-semibold uppercase tracking-wider text-emerald-300 flex items-center gap-1.5">
                  <Target className="w-3.5 h-3.5" /> Expected Business Benefit
                </p>
                <p className="text-emerald-100 leading-relaxed">{rec.expected_business_benefit}</p>
              </div>
            </div>

            <div className="flex items-center gap-2 text-xs text-slate-300 pt-1">
              <Gauge className="w-4 h-4 text-blue-400 shrink-0" />
              <span className="font-semibold text-slate-400">KPI to Monitor:</span>
              <span className="text-white font-medium">{rec.kpi_to_monitor}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
