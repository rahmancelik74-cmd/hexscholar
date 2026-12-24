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
      <div className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-8 text-center text-sm text-zinc-400">
        Benchmark results not loaded yet. Run <code>python evaluation/run_benchmark.py --mode offline</code>.
      </div>
    );
  }

  const hm = benchmark.headline_metrics;
  const st = benchmark.adversarial_stress_test;

  return (
    <div className="space-y-6">
      {/* Headline KPI Cards (shadcn style) */}
      <div className="grid gap-3.5 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl border border-zinc-800/90 bg-zinc-900/50 p-4">
          <div className="flex items-center justify-between text-xs font-medium text-zinc-400">
            <span>Field Extraction Accuracy</span>
            <Award className="h-4 w-4 text-sky-400" />
          </div>
          <p className="mt-2.5 text-3xl font-bold tracking-tight text-zinc-50 tabular-nums">
            {hm.hexscholar_extraction_accuracy_pct}%
          </p>
          <p className="mt-1 text-[11px] text-zinc-500">Across {benchmark.total_papers} CS Benchmark Abstracts</p>
        </div>

        <div className="rounded-xl border border-zinc-800/90 bg-zinc-900/50 p-4">
          <div className="flex items-center justify-between text-xs font-medium text-zinc-400">
            <span>Strict JSON Compliance</span>
            <CheckCircle2 className="h-4 w-4 text-emerald-400" />
          </div>
          <p className="mt-2.5 text-3xl font-bold tracking-tight text-zinc-50 tabular-nums">
            {hm.schema_compliance_pct}%
          </p>
          <p className="mt-1 text-[11px] text-zinc-500">Zero schema drift across all 12 papers</p>
        </div>

        <div className="rounded-xl border border-zinc-800/90 bg-zinc-900/50 p-4">
          <div className="flex items-center justify-between text-xs font-medium text-zinc-400">
            <span>&apos;Not Stated&apos; Fallback</span>
            <ShieldCheck className="h-4 w-4 text-teal-400" />
          </div>
          <p className="mt-2.5 text-3xl font-bold tracking-tight text-zinc-50 tabular-nums">
            {hm.missing_field_fallback_accuracy_pct}%
          </p>
          <p className="mt-1 text-[11px] text-zinc-500">
            On {benchmark.total_absent_parameters_in_ground_truth} deliberately omitted fields
          </p>
        </div>

        <div className="rounded-xl border border-zinc-800/90 bg-zinc-900/50 p-4">
          <div className="flex items-center justify-between text-xs font-medium text-zinc-400">
            <span>Hallucination Guardrail Recall</span>
            <ShieldAlert className="h-4 w-4 text-violet-400" />
          </div>
          <p className="mt-2.5 text-3xl font-bold tracking-tight text-zinc-50 tabular-nums">
            {st.detection_recall_pct}%
          </p>
          <p className="mt-1 text-[11px] text-zinc-500">
            {st.hallucinations_caught}/{st.total_injected_hallucinations} injected fabrications caught ({st.false_positives_on_clean} FP)
          </p>
        </div>
      </div>

      {/* Stage Progression Visual Comparison */}
      <div className="rounded-xl border border-zinc-800/90 bg-zinc-900/45 p-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 className="text-sm font-semibold text-zinc-50">Prompt Engineering Iteration Progression</h3>
            <p className="text-xs text-zinc-400">
              Measuring Schema Compliance, Missing-Field Fallback Discipline, and Hallucination Guardrail Recall
            </p>
          </div>
          <span className="rounded-md border border-zinc-800 bg-zinc-950 px-2.5 py-1 font-mono text-[11px] text-zinc-400">
            Mode: {benchmark.evaluation_mode}
          </span>
        </div>

        <div className="mt-4 space-y-3">
          {benchmark.stage_comparison.map((s) => (
            <div key={s.prompt_id} className="rounded-lg border border-zinc-800/80 bg-zinc-950/75 p-3.5">
              <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                <span className="font-semibold text-zinc-100">{s.stage}</span>
                <span className="text-[11px] text-zinc-500">{s.evaluation_basis}</span>
              </div>
              <div className="mt-3 grid gap-3 md:grid-cols-3">
                {[
                  { label: "JSON Schema", val: s.schema_compliance_pct, color: "bg-sky-400" },
                  { label: "Missing-Field Fallback", val: s.missing_field_fallback_pct, color: "bg-emerald-400" },
                  { label: "Guardrail Recall", val: s.guardrail_hallucination_catch_pct, color: "bg-violet-400" },
                ].map((bar) => (
                  <div key={bar.label}>
                    <div className="mb-1.5 flex justify-between text-[11px] text-zinc-300">
                      <span>{bar.label}</span>
                      <span className="font-mono font-semibold tabular-nums">{bar.val.toFixed(1)}%</span>
                    </div>
                    <div className="h-1.5 overflow-hidden rounded-full bg-zinc-800">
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
      <div className="overflow-x-auto rounded-xl border border-zinc-800/90 bg-zinc-900/45 p-5">
        <h3 className="mb-3 text-sm font-semibold text-zinc-50">CS-12 Per-Paper Extraction Scorecard</h3>
        <table className="w-full text-left text-xs">
          <thead>
            <tr className="border-b border-zinc-800 text-[11px] uppercase tracking-wider text-zinc-500">
              <th className="py-2.5 pr-3">ID</th>
              <th className="py-2.5 pr-3">Subfield</th>
              <th className="py-2.5 pr-3">Paper Title</th>
              <th className="py-2.5 px-2 text-center">Dataset</th>
              <th className="py-2.5 px-2 text-center">Scale</th>
              <th className="py-2.5 px-2 text-center">Metrics</th>
              <th className="py-2.5 px-2 text-center">Latency</th>
              <th className="py-2.5 px-2 text-center">Limits</th>
              <th className="py-2.5 pl-2 text-right">Score</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-zinc-800/70">
            {benchmark.per_paper_results.map((row) => (
              <tr key={row.paper_id} className="transition hover:bg-zinc-900/70">
                <td className="py-2.5 pr-3 font-mono font-semibold text-sky-400">{row.paper_id}</td>
                <td className="py-2.5 pr-3 text-zinc-400">{row.domain}</td>
                <td className="max-w-xs truncate py-2.5 pr-3 text-zinc-200" title={row.title}>
                  {row.title}
                </td>
                {[row.dataset_ok, row.sample_ok, row.metrics_ok, row.latency_ok, row.limitations_ok].map((ok, idx) => (
                  <td key={idx} className="py-2.5 px-2 text-center">
                    {ok ? (
                      <CheckCircle2 className="mx-auto h-4 w-4 text-emerald-400" />
                    ) : (
                      <XCircle className="mx-auto h-4 w-4 text-amber-400" />
                    )}
                  </td>
                ))}
                <td className="py-2.5 pl-2 text-right font-mono font-semibold text-zinc-100 tabular-nums">
                  {row.field_accuracy_pct}%
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
