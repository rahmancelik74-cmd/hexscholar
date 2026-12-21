"use client";

import React from "react";
import { Award, CheckCircle2, ShieldAlert, ShieldCheck, XCircle } from "lucide-react";
import type { BenchmarkResults } from "@/lib/types";

interface Props {
  benchmark: BenchmarkResults | null;
}

export default function BenchmarkDashboardView({ benchmark }: Props) {
  if (!benchmark) {
    return (
      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-8 text-center text-sm text-slate-400">
        Benchmark results not loaded yet. Run <code>python evaluation/run_benchmark.py --mode offline</code>.
      </div>
    );
  }

  const hm = benchmark.headline_metrics;
  const st = benchmark.adversarial_stress_test;

  return (
    <div className="space-y-6">
      {/* Headline Metric Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl border border-blue-500/30 bg-blue-950/20 p-4">
          <div className="flex items-center justify-between text-xs text-blue-300">
            <span>Field Extraction Accuracy</span>
            <Award className="h-4 w-4" />
          </div>
          <p className="mt-2 text-3xl font-extrabold text-white">{hm.hexscholar_extraction_accuracy_pct}%</p>
          <p className="mt-1 text-[11px] text-blue-300/80">Across {benchmark.total_papers} CS Benchmark Abstracts</p>
        </div>

        <div className="rounded-xl border border-emerald-500/30 bg-emerald-950/20 p-4">
          <div className="flex items-center justify-between text-xs text-emerald-300">
            <span>Strict JSON Compliance</span>
            <CheckCircle2 className="h-4 w-4" />
          </div>
          <p className="mt-2 text-3xl font-extrabold text-white">{hm.schema_compliance_pct}%</p>
          <p className="mt-1 text-[11px] text-emerald-300/80">Zero schema drift across all 12 papers</p>
        </div>

        <div className="rounded-xl border border-teal-500/30 bg-teal-950/20 p-4">
          <div className="flex items-center justify-between text-xs text-teal-300">
            <span>&apos;Not Stated&apos; Fallback</span>
            <ShieldCheck className="h-4 w-4" />
          </div>
          <p className="mt-2 text-3xl font-extrabold text-white">{hm.missing_field_fallback_accuracy_pct}%</p>
          <p className="mt-1 text-[11px] text-teal-300/80">
            On {benchmark.total_absent_parameters_in_ground_truth} deliberately omitted fields
          </p>
        </div>

        <div className="rounded-xl border border-violet-500/30 bg-violet-950/20 p-4">
          <div className="flex items-center justify-between text-xs text-violet-300">
            <span>Hallucination Guardrail Recall</span>
            <ShieldAlert className="h-4 w-4" />
          </div>
          <p className="mt-2 text-3xl font-extrabold text-white">{st.detection_recall_pct}%</p>
          <p className="mt-1 text-[11px] text-violet-300/80">
            {st.hallucinations_caught}/{st.total_injected_hallucinations} injected fabrications caught ({st.false_positives_on_clean} FP)
          </p>
        </div>
      </div>

      {/* Stage Progression Visual Comparison */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/75 p-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 className="text-sm font-bold text-white">Prompt Engineering Iteration Progression</h3>
            <p className="text-xs text-slate-400">
              Measuring Schema Compliance, Missing-Field Fallback Discipline, and Hallucination Guardrail Recall
            </p>
          </div>
          <span className="rounded-md bg-slate-800 px-2.5 py-1 font-mono text-[11px] text-slate-300">
            Mode: {benchmark.evaluation_mode}
          </span>
        </div>

        <div className="mt-4 space-y-4">
          {benchmark.stage_comparison.map((s) => (
            <div key={s.prompt_id} className="rounded-lg border border-slate-800 bg-slate-950/60 p-3.5">
              <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                <span className="font-bold text-white">{s.stage}</span>
                <span className="text-[11px] text-slate-400">{s.evaluation_basis}</span>
              </div>
              <div className="mt-3 grid gap-2.5 md:grid-cols-3">
                {[
                  { label: "JSON Schema", val: s.schema_compliance_pct, color: "bg-blue-500" },
                  { label: "Missing-Field Fallback", val: s.missing_field_fallback_pct, color: "bg-teal-500" },
                  { label: "Guardrail Recall", val: s.guardrail_hallucination_catch_pct, color: "bg-violet-500" },
                ].map((bar) => (
                  <div key={bar.label}>
                    <div className="mb-1 flex justify-between text-[11px] text-slate-300">
                      <span>{bar.label}</span>
                      <span className="font-mono font-bold">{bar.val.toFixed(1)}%</span>
                    </div>
                    <div className="h-2 overflow-hidden rounded-full bg-slate-800">
                      <div className={`h-full rounded-full ${bar.color}`} style={{ width: `${bar.val}%` }} />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Per-Paper CS-12 Breakdown Table */}
      <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/75 p-5">
        <h3 className="mb-3 text-sm font-bold text-white">CS-12 Per-Paper Extraction Scorecard</h3>
        <table className="w-full text-left text-xs">
          <thead>
            <tr className="border-b border-slate-800 text-slate-400">
              <th className="py-2 pr-3">ID</th>
              <th className="py-2 pr-3">Subfield</th>
              <th className="py-2 pr-3">Paper Title</th>
              <th className="py-2 px-2 text-center">Dataset</th>
              <th className="py-2 px-2 text-center">Scale</th>
              <th className="py-2 px-2 text-center">Metrics</th>
              <th className="py-2 px-2 text-center">Latency</th>
              <th className="py-2 px-2 text-center">Limits</th>
              <th className="py-2 pl-2 text-right">Score</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {benchmark.per_paper_results.map((row) => (
              <tr key={row.paper_id} className="hover:bg-slate-800/30">
                <td className="py-2 pr-3 font-mono font-bold text-indigo-300">{row.paper_id}</td>
                <td className="py-2 pr-3 text-slate-400">{row.domain}</td>
                <td className="max-w-xs truncate py-2 pr-3 text-slate-200" title={row.title}>
                  {row.title}
                </td>
                {[row.dataset_ok, row.sample_ok, row.metrics_ok, row.latency_ok, row.limitations_ok].map((ok, idx) => (
                  <td key={idx} className="py-2 px-2 text-center">
                    {ok ? (
                      <CheckCircle2 className="mx-auto h-4 w-4 text-emerald-400" />
                    ) : (
                      <XCircle className="mx-auto h-4 w-4 text-amber-400" />
                    )}
                  </td>
                ))}
                <td className="py-2 pl-2 text-right font-mono font-bold text-white">{row.field_accuracy_pct}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
