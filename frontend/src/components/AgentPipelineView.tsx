"use client";

import React, { useState } from "react";
import {
  AlertTriangle,
  Check,
  CheckCircle2,
  Code2,
  Copy,
  Download,
  FileSpreadsheet,
  GitCompare,
  Layers,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import type { SynthesisResponse } from "@/lib/types";

interface Props {
  result: SynthesisResponse;
}

type StageTab = "agent1" | "agent2" | "agent3" | "compare";

export default function AgentPipelineView({ result }: Props) {
  const [activeStage, setActiveStage] = useState<StageTab>("agent1");
  const [showRawJson, setShowRawJson] = useState(false);
  const [copied, setCopied] = useState(false);

  const handleCopyMarkdown = async () => {
    await navigator.clipboard.writeText(result.export_markdown);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  const handleDownloadMarkdown = () => {
    const blob = new Blob([result.export_markdown], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "HexScholar_Synthesis_Report.md";
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleDownloadJson = () => {
    const blob = new Blob([JSON.stringify(result, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "HexScholar_Pipeline_Trace.json";
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      {/* KPI Telemetry Strip (shadcn card grid) */}
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-5">
        <div className="rounded-xl border border-zinc-800/90 bg-zinc-950/90 p-4">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-medium uppercase tracking-wider text-zinc-400">Papers Synthesized</span>
            <span className="h-2 w-2 rounded-full bg-zinc-400" />
          </div>
          <p className="mt-2 text-2xl font-bold tracking-tight text-zinc-50 tabular-nums">{result.paper_count}</p>
          <p className="mt-1 text-[11px] text-zinc-500">
            {result.provider_used.toUpperCase()} · {result.total_latency_ms} ms
          </p>
        </div>

        <div className="rounded-xl border border-zinc-800/90 bg-zinc-950/90 p-4">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-medium uppercase tracking-wider text-zinc-400">Agent 1 Schema</span>
            <span className="h-2 w-2 rounded-full bg-sky-400" />
          </div>
          <p className="mt-2 text-2xl font-bold tracking-tight text-zinc-50">
            {result.agent1.schema_valid ? "100% Valid" : "Warning"}
          </p>
          <p className="mt-1 font-mono text-[11px] text-sky-400/90">[M -&gt; D -&gt; R] + JSON</p>
        </div>

        <div className="rounded-xl border border-zinc-800/90 bg-zinc-950/90 p-4">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-medium uppercase tracking-wider text-zinc-400">Grounding Score</span>
            <span className="h-2 w-2 rounded-full bg-emerald-400" />
          </div>
          <p className="mt-2 text-2xl font-bold tracking-tight text-emerald-400 tabular-nums">
            {result.agent3.grounding_score.toFixed(1)}%
          </p>
          <p className="mt-1 text-[11px] text-zinc-500">
            {result.agent3.hallucinations_detected} hallucinations caught
          </p>
        </div>

        <div className="rounded-xl border border-zinc-800/90 bg-zinc-950/90 p-4">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-medium uppercase tracking-wider text-zinc-400">Verified Gaps</span>
            <span className="h-2 w-2 rounded-full bg-violet-400" />
          </div>
          <p className="mt-2 text-2xl font-bold tracking-tight text-zinc-50 tabular-nums">
            {result.agent3.research_gaps.length}
          </p>
          <p className="mt-1 text-[11px] text-zinc-500">1-Semester Capstone Scoped</p>
        </div>

        <div className="col-span-2 flex flex-col justify-between rounded-xl border border-zinc-800/90 bg-zinc-950/90 p-4 lg:col-span-1">
          <span className="text-[11px] font-medium uppercase tracking-wider text-zinc-400">Export Artifact</span>
          <div className="mt-3 flex flex-wrap gap-1.5">
            <button
              onClick={handleCopyMarkdown}
              className="inline-flex items-center gap-1.5 rounded-md border border-zinc-800 bg-zinc-900 px-2.5 py-1.5 text-xs font-medium text-zinc-200 transition hover:bg-zinc-800 hover:text-white"
            >
              {copied ? <Check className="h-3.5 w-3.5 text-emerald-400" /> : <Copy className="h-3.5 w-3.5" />}
              {copied ? "Copied" : "Copy"}
            </button>
            <button
              onClick={handleDownloadMarkdown}
              className="inline-flex items-center gap-1 rounded-md bg-zinc-50 px-2.5 py-1.5 text-xs font-semibold text-zinc-950 transition hover:bg-zinc-200"
            >
              <Download className="h-3.5 w-3.5" />
              .MD
            </button>
            <button
              onClick={handleDownloadJson}
              className="inline-flex items-center gap-1 rounded-md border border-zinc-800 bg-zinc-900 px-2.5 py-1.5 text-xs font-medium text-zinc-200 transition hover:bg-zinc-800"
            >
              .JSON
            </button>
          </div>
        </div>
      </div>

      {/* Segmented Agent Stage Tabs */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-zinc-800/90 pb-3.5">
        <div className="inline-flex flex-wrap items-center gap-1 rounded-lg border border-zinc-800/90 bg-zinc-950 p-1">
          <button
            onClick={() => setActiveStage("agent1")}
            className={`inline-flex items-center gap-2 rounded-md px-3 py-1.5 text-xs font-medium transition ${
              activeStage === "agent1"
                ? "bg-zinc-800 text-zinc-50 shadow-sm"
                : "text-zinc-400 hover:text-zinc-200"
            }`}
          >
            <Layers className="h-3.5 w-3.5 text-sky-400" />
            Agent 1: Extractor ([M -&gt; D -&gt; R])
          </button>
          <button
            onClick={() => setActiveStage("agent2")}
            className={`inline-flex items-center gap-2 rounded-md px-3 py-1.5 text-xs font-medium transition ${
              activeStage === "agent2"
                ? "bg-zinc-800 text-zinc-50 shadow-sm"
                : "text-zinc-400 hover:text-zinc-200"
            }`}
          >
            <FileSpreadsheet className="h-3.5 w-3.5 text-emerald-400" />
            Agent 2: 4-Col Matrix
          </button>
          <button
            onClick={() => setActiveStage("agent3")}
            className={`inline-flex items-center gap-2 rounded-md px-3 py-1.5 text-xs font-medium transition ${
              activeStage === "agent3"
                ? "bg-zinc-800 text-zinc-50 shadow-sm"
                : "text-zinc-400 hover:text-zinc-200"
            }`}
          >
            <ShieldCheck className="h-3.5 w-3.5 text-violet-400" />
            Agent 3: IEEE CoT &amp; Audit
          </button>
          {result.zero_shot_baseline && (
            <button
              onClick={() => setActiveStage("compare")}
              className={`inline-flex items-center gap-2 rounded-md px-3 py-1.5 text-xs font-medium transition ${
                activeStage === "compare"
                  ? "bg-zinc-800 text-zinc-50 shadow-sm"
                  : "text-zinc-400 hover:text-zinc-200"
              }`}
            >
              <GitCompare className="h-3.5 w-3.5 text-amber-400" />
              Zero-Shot vs. HexScholar
            </button>
          )}
        </div>

        {activeStage === "agent1" && (
          <button
            onClick={() => setShowRawJson((v) => !v)}
            className="inline-flex items-center gap-1.5 rounded-md border border-zinc-800 bg-zinc-900 px-3 py-1.5 text-xs font-medium text-zinc-200 transition hover:border-zinc-700 hover:bg-zinc-800"
          >
            <Code2 className="h-3.5 w-3.5 text-sky-400" />
            {showRawJson ? "Structured Cards" : "Inspect Raw JSON"}
          </button>
        )}
      </div>

      {/* AGENT 1 PANEL */}
      {activeStage === "agent1" && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-zinc-800/80 bg-zinc-950/70 px-4 py-3">
            <div>
              <h3 className="text-xs font-semibold text-zinc-100">
                Agent 1 — Methodology &amp; Metric Extractor{" "}
                <span className="font-mono font-normal text-zinc-500">({result.agent1.latency_ms} ms)</span>
              </h3>
              <div className="mt-1.5 flex flex-wrap gap-1.5">
                {result.agent1.prompt_techniques.map((t) => (
                  <span
                    key={t}
                    className="rounded-md border border-zinc-800 bg-zinc-900 px-2 py-0.5 text-[11px] text-zinc-300"
                  >
                    {t}
                  </span>
                ))}
              </div>
            </div>
          </div>

          {showRawJson ? (
            <pre className="max-h-[520px] overflow-auto rounded-xl border border-zinc-800 bg-zinc-950 p-4 font-mono text-xs leading-relaxed text-sky-300">
              {JSON.stringify(result.agent1.extractions, null, 2)}
            </pre>
          ) : (
            <div className="grid gap-3.5">
              {result.agent1.extractions.map((ext) => (
                <div
                  key={ext.paper_id}
                  className="rounded-xl border border-zinc-800/90 bg-zinc-950/80 p-4 transition hover:border-zinc-700/90"
                >
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <span className="rounded-md border border-sky-500/30 bg-sky-500/10 px-2 py-0.5 font-mono text-xs font-semibold text-sky-300">
                        {ext.paper_id}
                      </span>
                      <span className="text-sm font-semibold text-zinc-50">{ext.title}</span>
                    </div>
                    {ext.missing_fields_flagged.length > 0 ? (
                      <span className="rounded-full border border-amber-500/30 bg-amber-500/10 px-2.5 py-0.5 text-[11px] font-medium text-amber-300">
                        Fallback Flagged: {ext.missing_fields_flagged.join(", ")}
                      </span>
                    ) : (
                      <span className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-0.5 text-[11px] font-medium text-emerald-300">
                        All Parameters Explicitly Present
                      </span>
                    )}
                  </div>

                  {/* Intermediary Shorthand [M -> D -> R] */}
                  <div className="mt-3 rounded-lg border border-zinc-800 bg-zinc-900/90 px-3 py-2 font-mono text-xs text-zinc-200">
                    <span className="mr-2 font-semibold text-sky-400">Shorthand [M -&gt; D -&gt; R]:</span>
                    {ext.shorthand_mdr}
                  </div>

                  <div className="mt-3 grid gap-2.5 text-xs md:grid-cols-2 lg:grid-cols-3">
                    <div className="rounded-lg border border-zinc-800/70 bg-zinc-900/40 p-3">
                      <p className="text-[11px] font-medium uppercase tracking-wider text-zinc-500">Core Methodology</p>
                      <p className="mt-1.5 leading-relaxed text-zinc-200">{ext.methodology}</p>
                    </div>
                    <div className="rounded-lg border border-zinc-800/70 bg-zinc-900/40 p-3">
                      <p className="text-[11px] font-medium uppercase tracking-wider text-zinc-500">Dataset &amp; Sample Size</p>
                      <p className="mt-1.5 font-medium text-zinc-100">{ext.dataset}</p>
                      <p
                        className={`mt-1.5 font-mono text-[11px] ${
                          ext.sample_size === "Not Explicitly Stated" ? "text-amber-400" : "text-emerald-400"
                        }`}
                      >
                        Scale: {ext.sample_size}
                      </p>
                    </div>
                    <div className="rounded-lg border border-zinc-800/70 bg-zinc-900/40 p-3">
                      <p className="text-[11px] font-medium uppercase tracking-wider text-zinc-500">Metrics &amp; Latency</p>
                      <div className="mt-1.5 flex flex-wrap gap-1">
                        {ext.evaluation_metrics.map((m, i) => (
                          <span
                            key={i}
                            className="rounded border border-emerald-500/25 bg-emerald-500/10 px-1.5 py-0.5 font-mono text-[11px] text-emerald-300"
                          >
                            {m}
                          </span>
                        ))}
                      </div>
                      <p
                        className={`mt-2 font-mono text-[11px] ${
                          ext.hardware_latency === "Not Explicitly Stated" ? "text-amber-400" : "text-sky-300"
                        }`}
                      >
                        Latency: {ext.hardware_latency}
                      </p>
                    </div>
                  </div>
                  <div className="mt-2.5 rounded-lg border border-zinc-800/60 bg-zinc-900/30 px-3 py-2 text-xs">
                    <span className="font-medium text-zinc-400">Limitations: </span>
                    <span
                      className={
                        ext.limitations === "Not Explicitly Stated" ? "font-mono text-amber-400" : "text-zinc-300"
                      }
                    >
                      {ext.limitations}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* AGENT 2 PANEL */}
      {activeStage === "agent2" && (
        <div className="space-y-4">
          <div className="rounded-xl border border-zinc-800/80 bg-zinc-950/70 px-4 py-3">
            <h3 className="text-xs font-semibold text-zinc-100">
              Agent 2 — Comparative Matrix Synthesizer{" "}
              <span className="font-mono font-normal text-zinc-500">({result.agent2.latency_ms} ms)</span>
            </h3>
            <p className="mt-1 text-xs text-zinc-400">
              Standardized 4-column comparison matrix synthesized strictly from verified Agent 1 JSON records, tailored
              to senior engineering students.
            </p>
          </div>

          <div className="overflow-x-auto rounded-xl border border-zinc-800 bg-zinc-950">
            <table className="w-full border-collapse text-left text-xs">
              <thead>
                <tr className="border-b border-zinc-800 bg-zinc-900/70 text-[11px] uppercase tracking-wider text-zinc-400">
                  {result.agent2.columns.map((col) => (
                    <th key={col} className="px-4 py-3 font-semibold">
                      {col}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-zinc-800/80">
                {result.agent2.rows.map((row) => (
                  <tr key={row.paper_id} className="transition hover:bg-zinc-900/50">
                    <td className="max-w-xs px-4 py-3.5 text-zinc-200">
                      <span className="font-medium text-zinc-50">{row.paper_and_method.replace(/\*\*/g, "")}</span>
                    </td>
                    <td className="px-4 py-3.5 text-zinc-300">{row.dataset_and_scale}</td>
                    <td className="px-4 py-3.5 font-mono text-[11px] text-emerald-400">{row.metrics_and_results}</td>
                    <td className="max-w-xs px-4 py-3.5 text-zinc-300">{row.limitations_and_tradeoffs}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="rounded-xl border border-zinc-800/90 bg-zinc-950/70 p-4">
            <h4 className="text-[11px] font-semibold uppercase tracking-wider text-emerald-400">
              Cross-Paper Engineering Trade-off Insights
            </h4>
            <ul className="mt-3 space-y-2 text-xs leading-relaxed text-zinc-200">
              {result.agent2.comparative_insights.map((ins, i) => (
                <li key={i} className="flex items-start gap-2.5">
                  <Sparkles className="mt-0.5 h-3.5 w-3.5 shrink-0 text-emerald-400" />
                  <span>{ins}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {/* AGENT 3 PANEL */}
      {activeStage === "agent3" && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-zinc-800 bg-zinc-950/80 px-4 py-3.5">
            <div className="max-w-4xl">
              <h3 className="text-xs font-semibold text-zinc-100">
                Agent 3 — IEEE Peer Reviewer &amp; Thesis Advisor{" "}
                <span className="font-mono font-normal text-zinc-500">({result.agent3.latency_ms} ms)</span>
              </h3>
              <p className="mt-1 text-xs leading-relaxed text-zinc-300">{result.agent3.advisor_summary}</p>
            </div>
            <span
              className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 font-mono text-xs font-semibold ${
                result.agent3.safety_audit_status === "PASS"
                  ? "border border-emerald-500/40 bg-emerald-500/10 text-emerald-300"
                  : "border border-amber-500/40 bg-amber-500/10 text-amber-300"
              }`}
            >
              <CheckCircle2 className="h-3.5 w-3.5" />
              AUDIT {result.agent3.safety_audit_status} ({result.agent3.grounding_score.toFixed(1)}%)
            </span>
          </div>

          {/* 4-Step Chain of Thought */}
          <div className="rounded-xl border border-zinc-800/90 bg-zinc-950/80 p-4">
            <h4 className="text-[11px] font-semibold uppercase tracking-wider text-violet-400">
              4-Step Chain-of-Thought (CoT) Verification Trace
            </h4>
            <ol className="mt-3 space-y-2 text-xs text-zinc-200">
              {result.agent3.chain_of_thought.map((step, idx) => (
                <li
                  key={idx}
                  className="flex items-start gap-3 rounded-lg border border-zinc-800/70 bg-zinc-900/50 p-2.5 leading-relaxed"
                >
                  <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-md border border-violet-500/30 bg-violet-500/10 font-mono text-[11px] font-bold text-violet-300">
                    {idx + 1}
                  </span>
                  <span>{step}</span>
                </li>
              ))}
            </ol>
          </div>

          {/* Verifiable One-Semester Research Gaps */}
          <div className="grid gap-3.5 md:grid-cols-2 lg:grid-cols-3">
            {result.agent3.research_gaps.map((gap) => (
              <div
                key={gap.gap_id}
                className="flex flex-col justify-between rounded-xl border border-zinc-800/90 bg-zinc-950/90 p-4 transition hover:border-zinc-700"
              >
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <span className="rounded border border-violet-500/30 bg-violet-500/10 px-2 py-0.5 font-mono text-[11px] font-semibold text-violet-300">
                      {gap.gap_id}
                    </span>
                    <span
                      className={`rounded-full px-2 py-0.5 text-[11px] font-medium ${
                        gap.feasibility_one_semester === "High"
                          ? "border border-emerald-500/30 bg-emerald-500/10 text-emerald-300"
                          : "border border-sky-500/30 bg-sky-500/10 text-sky-300"
                      }`}
                    >
                      1-Sem Feasibility: {gap.feasibility_one_semester}
                    </span>
                  </div>
                  <h5 className="mt-3 text-sm font-semibold leading-snug text-zinc-50">{gap.title}</h5>
                  <p className="mt-1.5 text-xs leading-relaxed text-zinc-400">{gap.rationale}</p>
                  <div className="mt-3 space-y-1.5 border-t border-zinc-800/80 pt-3 text-[11px]">
                    <p>
                      <span className="font-medium text-zinc-500">Method: </span>
                      <span className="text-zinc-200">{gap.suggested_methodology}</span>
                    </p>
                    <p>
                      <span className="font-medium text-zinc-500">Dataset: </span>
                      <span className="text-sky-300">{gap.target_dataset}</span>
                    </p>
                    <p>
                      <span className="font-medium text-zinc-500">Target Metric: </span>
                      <span className="text-emerald-300">{gap.expected_metric}</span>
                    </p>
                  </div>
                </div>
                <div className="mt-3 flex flex-wrap gap-1 pt-2">
                  {gap.grounded_in_papers.map((pid) => (
                    <span
                      key={pid}
                      className="rounded border border-zinc-800 bg-zinc-900 px-1.5 py-0.5 font-mono text-[10px] text-zinc-300"
                    >
                      Grounded: {pid}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>

          {/* Field-by-Field Programmatic Safety Audit Table */}
          <div className="rounded-xl border border-zinc-800/90 bg-zinc-950/80 p-4">
            <h4 className="mb-3 text-[11px] font-semibold uppercase tracking-wider text-zinc-400">
              Programmatic Grounding Guardrail Log ({result.agent3.audit_findings.length} Field Checks)
            </h4>
            <div className="max-h-60 overflow-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-zinc-800 text-[11px] uppercase tracking-wider text-zinc-500">
                    <th className="py-2 pr-3">Paper</th>
                    <th className="py-2 pr-3">Field</th>
                    <th className="py-2 pr-3">Status</th>
                    <th className="py-2">Evidence</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-zinc-800/60">
                  {result.agent3.audit_findings.map((f, idx) => (
                    <tr key={idx}>
                      <td className="py-2 pr-3 font-mono font-semibold text-zinc-200">{f.paper_id}</td>
                      <td className="py-2 pr-3 font-mono text-zinc-300">{f.field}</td>
                      <td className="py-2 pr-3">
                        <span
                          className={`rounded px-1.5 py-0.5 font-mono text-[10px] font-semibold ${
                            f.status === "VERIFIED"
                              ? "border border-emerald-500/30 bg-emerald-500/10 text-emerald-300"
                              : f.status === "FALLBACK_CORRECT"
                              ? "border border-sky-500/30 bg-sky-500/10 text-sky-300"
                              : "border border-rose-500/30 bg-rose-500/10 text-rose-300"
                          }`}
                        >
                          {f.status}
                        </span>
                      </td>
                      <td className="py-2 text-zinc-400">{f.evidence}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* ZERO-SHOT VS HEXSCHOLAR SIDE-BY-SIDE */}
      {activeStage === "compare" && result.zero_shot_baseline && (
        <div className="grid gap-4 lg:grid-cols-2">
          <div className="rounded-xl border border-amber-500/25 bg-zinc-950/90 p-4">
            <div className="flex items-center justify-between">
              <h3 className="flex items-center gap-2 text-xs font-semibold text-amber-300">
                <AlertTriangle className="h-4 w-4" />
                Naive Zero-Shot Single Prompt (Control Baseline)
              </h3>
              <span className="rounded-full border border-rose-500/30 bg-rose-500/10 px-2 py-0.5 text-[11px] font-medium text-rose-300">
                Unstructured
              </span>
            </div>
            <div className="mt-3 whitespace-pre-wrap rounded-lg border border-zinc-800 bg-zinc-900/70 p-3.5 text-xs leading-relaxed text-zinc-300">
              {result.zero_shot_baseline.raw_summary}
            </div>
            <h4 className="mt-3.5 text-[11px] font-semibold uppercase tracking-wider text-amber-400">
              Diagnosed Prompt Engineering Flaws
            </h4>
            <ul className="mt-2 space-y-1.5 text-xs text-zinc-300">
              {result.zero_shot_baseline.diagnosed_flaws.map((f, i) => (
                <li key={i} className="flex items-start gap-2">
                  <span className="text-amber-400">•</span>
                  <span>{f}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="rounded-xl border border-emerald-500/25 bg-zinc-950/90 p-4">
            <div className="flex items-center justify-between">
              <h3 className="flex items-center gap-2 text-xs font-semibold text-emerald-300">
                <CheckCircle2 className="h-4 w-4" />
                HexScholar 3-Agent Structured Pipeline
              </h3>
              <span className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2 py-0.5 font-mono text-[11px] font-medium text-emerald-300">
                Grounding {result.agent3.grounding_score.toFixed(1)}%
              </span>
            </div>
            <div className="mt-3 space-y-2.5 text-xs text-zinc-200">
              <div className="rounded-lg border border-zinc-800 bg-zinc-900/70 p-3">
                <p className="font-semibold text-sky-400">1. Agent 1 Shorthand &amp; Strict JSON</p>
                <p className="mt-1 font-mono text-[11px] text-zinc-200">
                  {result.agent1.extractions[0]?.shorthand_mdr}
                </p>
              </div>
              <div className="rounded-lg border border-zinc-800 bg-zinc-900/70 p-3">
                <p className="font-semibold text-emerald-400">2. Agent 2 Standardized 4-Column Matrix</p>
                <p className="mt-1 text-zinc-300">
                  {result.agent2.rows.length} aligned rows with verbatim metrics and explicit &apos;Not Explicitly
                  Stated&apos; fallbacks for omitted parameters.
                </p>
              </div>
              <div className="rounded-lg border border-zinc-800 bg-zinc-900/70 p-3">
                <p className="font-semibold text-violet-400">3. Agent 3 IEEE Audit &amp; Grounded Capstone Gap</p>
                <p className="mt-1 font-medium text-zinc-100">{result.agent3.research_gaps[0]?.title}</p>
                <p className="mt-1 text-zinc-400">{result.agent3.research_gaps[0]?.rationale}</p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
