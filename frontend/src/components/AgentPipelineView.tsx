"use client";

import React, { useState } from "react";
import {
  AlertTriangle,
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
    <div className="space-y-5">
      {/* Top Pipeline Execution Telemetry Strip */}
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-5">
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-3.5">
          <p className="text-xs font-medium text-slate-400">Papers Synthesized</p>
          <p className="mt-1 text-xl font-bold text-white">{result.paper_count}</p>
          <p className="text-[11px] text-slate-500">{result.provider_used.toUpperCase()} engine</p>
        </div>
        <div className="rounded-xl border border-blue-500/25 bg-blue-950/20 p-3.5">
          <p className="text-xs font-medium text-blue-300">Agent 1 Schema</p>
          <p className="mt-1 text-xl font-bold text-blue-200">
            {result.agent1.schema_valid ? "100% Valid" : "Warning"}
          </p>
          <p className="text-[11px] text-blue-400/80">[M -&gt; D -&gt; R] + Strict JSON</p>
        </div>
        <div className="rounded-xl border border-emerald-500/25 bg-emerald-950/20 p-3.5">
          <p className="text-xs font-medium text-emerald-300">Grounding Score</p>
          <p className="mt-1 text-xl font-bold text-emerald-200">{result.agent3.grounding_score.toFixed(1)}%</p>
          <p className="text-[11px] text-emerald-400/80">
            {result.agent3.hallucinations_detected} hallucinations caught
          </p>
        </div>
        <div className="rounded-xl border border-violet-500/25 bg-violet-950/20 p-3.5">
          <p className="text-xs font-medium text-violet-300">Verified Research Gaps</p>
          <p className="mt-1 text-xl font-bold text-violet-200">{result.agent3.research_gaps.length}</p>
          <p className="text-[11px] text-violet-400/80">1-Semester Capstone Scoped</p>
        </div>
        <div className="col-span-2 flex flex-col justify-between rounded-xl border border-slate-800 bg-slate-900/70 p-3.5 lg:col-span-1">
          <p className="text-xs font-medium text-slate-400">Export Report</p>
          <div className="mt-2 flex flex-wrap gap-1.5">
            <button
              onClick={handleCopyMarkdown}
              className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1.5 text-xs font-medium text-slate-200 transition hover:border-indigo-500 hover:text-white"
            >
              <Copy className="h-3.5 w-3.5" />
              {copied ? "Copied" : "Copy"}
            </button>
            <button
              onClick={handleDownloadMarkdown}
              className="inline-flex items-center gap-1 rounded-lg bg-indigo-600 px-2.5 py-1.5 text-xs font-medium text-white transition hover:bg-indigo-500"
            >
              <Download className="h-3.5 w-3.5" />
              .MD
            </button>
            <button
              onClick={handleDownloadJson}
              className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1.5 text-xs font-medium text-slate-200 transition hover:border-indigo-500"
            >
              .JSON
            </button>
          </div>
        </div>
      </div>

      {/* 3-Agent Interactive Stage Selector */}
      <div className="flex flex-wrap items-center gap-2 border-b border-slate-800 pb-3">
        <button
          onClick={() => setActiveStage("agent1")}
          className={`inline-flex items-center gap-2 rounded-lg px-3.5 py-2 text-sm font-medium transition ${
            activeStage === "agent1"
              ? "bg-blue-600 text-white shadow-lg shadow-blue-500/20"
              : "bg-slate-900 text-slate-300 hover:bg-slate-800"
          }`}
        >
          <Layers className="h-4 w-4" />
          Agent 1: Extractor ([M -&gt; D -&gt; R])
        </button>
        <button
          onClick={() => setActiveStage("agent2")}
          className={`inline-flex items-center gap-2 rounded-lg px-3.5 py-2 text-sm font-medium transition ${
            activeStage === "agent2"
              ? "bg-emerald-600 text-white shadow-lg shadow-emerald-500/20"
              : "bg-slate-900 text-slate-300 hover:bg-slate-800"
          }`}
        >
          <FileSpreadsheet className="h-4 w-4" />
          Agent 2: 4-Col Matrix
        </button>
        <button
          onClick={() => setActiveStage("agent3")}
          className={`inline-flex items-center gap-2 rounded-lg px-3.5 py-2 text-sm font-medium transition ${
            activeStage === "agent3"
              ? "bg-violet-600 text-white shadow-lg shadow-violet-500/20"
              : "bg-slate-900 text-slate-300 hover:bg-slate-800"
          }`}
        >
          <ShieldCheck className="h-4 w-4" />
          Agent 3: IEEE CoT &amp; Audit
        </button>
        {result.zero_shot_baseline && (
          <button
            onClick={() => setActiveStage("compare")}
            className={`inline-flex items-center gap-2 rounded-lg px-3.5 py-2 text-sm font-medium transition ${
              activeStage === "compare"
                ? "bg-amber-600 text-white shadow-lg shadow-amber-500/20"
                : "bg-slate-900 text-slate-300 hover:bg-slate-800"
            }`}
          >
            <GitCompare className="h-4 w-4" />
            Zero-Shot vs. HexScholar
          </button>
        )}
      </div>

      {/* AGENT 1 PANEL */}
      {activeStage === "agent1" && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-blue-500/20 bg-blue-950/15 px-4 py-3">
            <div>
              <h3 className="text-sm font-semibold text-blue-200">
                Agent 1 — Methodology &amp; Metric Extractor ({result.agent1.latency_ms} ms)
              </h3>
              <div className="mt-1 flex flex-wrap gap-1.5">
                {result.agent1.prompt_techniques.map((t) => (
                  <span
                    key={t}
                    className="rounded-md border border-blue-500/30 bg-blue-950/40 px-2 py-0.5 text-[11px] text-blue-300"
                  >
                    {t}
                  </span>
                ))}
              </div>
            </div>
            <button
              onClick={() => setShowRawJson((v) => !v)}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-medium text-slate-200 hover:border-blue-500"
            >
              <Code2 className="h-3.5 w-3.5" />
              {showRawJson ? "Structured Cards" : "Inspect Raw JSON"}
            </button>
          </div>

          {showRawJson ? (
            <pre className="max-h-[520px] overflow-auto rounded-xl border border-slate-800 bg-slate-950 p-4 font-mono text-xs text-blue-200">
              {JSON.stringify(result.agent1.extractions, null, 2)}
            </pre>
          ) : (
            <div className="grid gap-4">
              {result.agent1.extractions.map((ext) => (
                <div
                  key={ext.paper_id}
                  className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 transition hover:border-slate-700"
                >
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div>
                      <span className="mr-2 rounded bg-blue-600/20 px-2 py-0.5 font-mono text-xs font-bold text-blue-300">
                        {ext.paper_id}
                      </span>
                      <span className="font-semibold text-white">{ext.title}</span>
                    </div>
                    {ext.missing_fields_flagged.length > 0 ? (
                      <span className="rounded-full border border-amber-500/30 bg-amber-950/40 px-2.5 py-0.5 text-[11px] font-medium text-amber-300">
                        Fallback Flagged: {ext.missing_fields_flagged.join(", ")}
                      </span>
                    ) : (
                      <span className="rounded-full border border-emerald-500/30 bg-emerald-950/40 px-2.5 py-0.5 text-[11px] font-medium text-emerald-300">
                        All Parameters Explicitly Present
                      </span>
                    )}
                  </div>

                  {/* Intermediary Shorthand [M -> D -> R] */}
                  <div className="mt-3 rounded-lg border border-indigo-500/30 bg-indigo-950/30 px-3 py-2 font-mono text-xs text-indigo-200">
                    <span className="mr-2 font-bold text-indigo-400">Shorthand [M -&gt; D -&gt; R]:</span>
                    {ext.shorthand_mdr}
                  </div>

                  <div className="mt-3 grid gap-3 text-xs md:grid-cols-2 lg:grid-cols-3">
                    <div className="rounded-lg bg-slate-950/70 p-2.5">
                      <p className="font-semibold text-slate-400">Core Methodology</p>
                      <p className="mt-1 text-slate-200">{ext.methodology}</p>
                    </div>
                    <div className="rounded-lg bg-slate-950/70 p-2.5">
                      <p className="font-semibold text-slate-400">Dataset &amp; Sample Size</p>
                      <p className="mt-1 text-slate-200">{ext.dataset}</p>
                      <p
                        className={`mt-1 font-mono text-[11px] ${
                          ext.sample_size === "Not Explicitly Stated" ? "text-amber-400" : "text-emerald-300"
                        }`}
                      >
                        Scale: {ext.sample_size}
                      </p>
                    </div>
                    <div className="rounded-lg bg-slate-950/70 p-2.5">
                      <p className="font-semibold text-slate-400">Metrics &amp; Hardware Latency</p>
                      <div className="mt-1 flex flex-wrap gap-1">
                        {ext.evaluation_metrics.map((m, i) => (
                          <span
                            key={i}
                            className="rounded bg-emerald-500/15 px-1.5 py-0.5 font-mono text-[11px] text-emerald-300"
                          >
                            {m}
                          </span>
                        ))}
                      </div>
                      <p
                        className={`mt-1.5 font-mono text-[11px] ${
                          ext.hardware_latency === "Not Explicitly Stated" ? "text-amber-400" : "text-sky-300"
                        }`}
                      >
                        Latency: {ext.hardware_latency}
                      </p>
                    </div>
                  </div>
                  <div className="mt-2.5 rounded-lg bg-slate-950/50 px-3 py-2 text-xs">
                    <span className="font-semibold text-slate-400">Limitations: </span>
                    <span
                      className={
                        ext.limitations === "Not Explicitly Stated" ? "font-mono text-amber-400" : "text-slate-300"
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
          <div className="rounded-xl border border-emerald-500/20 bg-emerald-950/15 px-4 py-3">
            <h3 className="text-sm font-semibold text-emerald-200">
              Agent 2 — Comparative Matrix Synthesizer ({result.agent2.latency_ms} ms)
            </h3>
            <p className="mt-1 text-xs text-slate-300">
              Standardized 4-column comparison matrix synthesized strictly from verified Agent 1 JSON records, tailored
              to senior engineering students.
            </p>
          </div>

          <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/70">
            <table className="w-full border-collapse text-left text-xs">
              <thead>
                <tr className="border-b border-slate-800 bg-slate-900 text-slate-300">
                  {result.agent2.columns.map((col) => (
                    <th key={col} className="px-4 py-3 font-semibold">
                      {col}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/80">
                {result.agent2.rows.map((row) => (
                  <tr key={row.paper_id} className="hover:bg-slate-800/30">
                    <td className="max-w-xs px-4 py-3 text-slate-200">
                      <span className="font-semibold text-white">{row.paper_and_method.replace(/\*\*/g, "")}</span>
                    </td>
                    <td className="px-4 py-3 text-slate-300">{row.dataset_and_scale}</td>
                    <td className="px-4 py-3 font-mono text-[11px] text-emerald-300">{row.metrics_and_results}</td>
                    <td className="max-w-xs px-4 py-3 text-slate-300">{row.limitations_and_tradeoffs}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
            <h4 className="text-xs font-semibold uppercase tracking-wider text-emerald-300">
              Cross-Paper Engineering Trade-off Insights
            </h4>
            <ul className="mt-2.5 space-y-2 text-sm text-slate-200">
              {result.agent2.comparative_insights.map((ins, i) => (
                <li key={i} className="flex items-start gap-2">
                  <Sparkles className="mt-0.5 h-4 w-4 shrink-0 text-emerald-400" />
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
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-violet-500/25 bg-violet-950/20 px-4 py-3">
            <div>
              <h3 className="text-sm font-semibold text-violet-200">
                Agent 3 — IEEE Peer Reviewer &amp; Thesis Advisor ({result.agent3.latency_ms} ms)
              </h3>
              <p className="mt-1 text-xs text-slate-300">{result.agent3.advisor_summary}</p>
            </div>
            <span
              className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-bold ${
                result.agent3.safety_audit_status === "PASS"
                  ? "bg-emerald-500/20 text-emerald-300 border border-emerald-500/40"
                  : "bg-amber-500/20 text-amber-300 border border-amber-500/40"
              }`}
            >
              <CheckCircle2 className="h-4 w-4" />
              AUDIT {result.agent3.safety_audit_status} ({result.agent3.grounding_score.toFixed(1)}%)
            </span>
          </div>

          {/* 4-Step Chain of Thought */}
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
            <h4 className="text-xs font-semibold uppercase tracking-wider text-violet-300">
              4-Step Chain-of-Thought (CoT) Verification Trace
            </h4>
            <ol className="mt-3 space-y-2.5 text-xs text-slate-200">
              {result.agent3.chain_of_thought.map((step, idx) => (
                <li key={idx} className="flex items-start gap-2.5 rounded-lg bg-slate-950/70 p-2.5">
                  <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-violet-600/30 font-mono text-[11px] font-bold text-violet-300">
                    {idx + 1}
                  </span>
                  <span>{step}</span>
                </li>
              ))}
            </ol>
          </div>

          {/* Verifiable One-Semester Research Gaps */}
          <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
            {result.agent3.research_gaps.map((gap) => (
              <div
                key={gap.gap_id}
                className="flex flex-col justify-between rounded-xl border border-violet-500/25 bg-slate-900/80 p-4"
              >
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <span className="rounded bg-violet-600/25 px-2 py-0.5 font-mono text-xs font-bold text-violet-300">
                      {gap.gap_id}
                    </span>
                    <span
                      className={`rounded-full px-2 py-0.5 text-[11px] font-semibold ${
                        gap.feasibility_one_semester === "High"
                          ? "bg-emerald-500/15 text-emerald-300"
                          : "bg-sky-500/15 text-sky-300"
                      }`}
                    >
                      1-Sem Feasibility: {gap.feasibility_one_semester}
                    </span>
                  </div>
                  <h5 className="mt-2.5 text-sm font-bold text-white">{gap.title}</h5>
                  <p className="mt-1.5 text-xs text-slate-300">{gap.rationale}</p>
                  <div className="mt-3 space-y-1.5 border-t border-slate-800 pt-2.5 text-[11px]">
                    <p>
                      <span className="font-semibold text-slate-400">Method: </span>
                      <span className="text-slate-200">{gap.suggested_methodology}</span>
                    </p>
                    <p>
                      <span className="font-semibold text-slate-400">Dataset: </span>
                      <span className="text-sky-300">{gap.target_dataset}</span>
                    </p>
                    <p>
                      <span className="font-semibold text-slate-400">Target Metric: </span>
                      <span className="text-emerald-300">{gap.expected_metric}</span>
                    </p>
                  </div>
                </div>
                <div className="mt-3 flex flex-wrap gap-1 pt-2">
                  {gap.grounded_in_papers.map((pid) => (
                    <span key={pid} className="rounded bg-slate-800 px-1.5 py-0.5 font-mono text-[10px] text-slate-300">
                      Grounded: {pid}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>

          {/* Field-by-Field Programmatic Safety Audit Table */}
          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
            <h4 className="mb-3 text-xs font-semibold uppercase tracking-wider text-slate-400">
              Programmatic Grounding Guardrail Log ({result.agent3.audit_findings.length} Field Checks)
            </h4>
            <div className="max-h-60 overflow-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400">
                    <th className="py-2 pr-3">Paper</th>
                    <th className="py-2 pr-3">Field</th>
                    <th className="py-2 pr-3">Status</th>
                    <th className="py-2">Evidence</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {result.agent3.audit_findings.map((f, idx) => (
                    <tr key={idx}>
                      <td className="py-1.5 pr-3 font-mono font-semibold text-slate-200">{f.paper_id}</td>
                      <td className="py-1.5 pr-3 font-mono text-slate-300">{f.field}</td>
                      <td className="py-1.5 pr-3">
                        <span
                          className={`rounded px-1.5 py-0.5 text-[10px] font-bold ${
                            f.status === "VERIFIED"
                              ? "bg-emerald-500/20 text-emerald-300"
                              : f.status === "FALLBACK_CORRECT"
                              ? "bg-sky-500/20 text-sky-300"
                              : "bg-rose-500/20 text-rose-300"
                          }`}
                        >
                          {f.status}
                        </span>
                      </td>
                      <td className="py-1.5 text-slate-400">{f.evidence}</td>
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
          <div className="rounded-xl border border-amber-500/30 bg-amber-950/15 p-4">
            <div className="flex items-center justify-between">
              <h3 className="flex items-center gap-2 text-sm font-bold text-amber-300">
                <AlertTriangle className="h-4 w-4" />
                Naive Zero-Shot Single Prompt (Control Baseline)
              </h3>
              <span className="rounded bg-rose-500/20 px-2 py-0.5 text-[11px] font-semibold text-rose-300">
                Unstructured
              </span>
            </div>
            <div className="mt-3 whitespace-pre-wrap rounded-lg border border-slate-800 bg-slate-950/80 p-3 text-xs text-slate-300">
              {result.zero_shot_baseline.raw_summary}
            </div>
            <h4 className="mt-3 text-xs font-semibold text-amber-300">Diagnosed Prompt Engineering Flaws:</h4>
            <ul className="mt-1.5 space-y-1 text-xs text-amber-200/90">
              {result.zero_shot_baseline.diagnosed_flaws.map((f, i) => (
                <li key={i}>• {f}</li>
              ))}
            </ul>
          </div>

          <div className="rounded-xl border border-emerald-500/30 bg-emerald-950/15 p-4">
            <div className="flex items-center justify-between">
              <h3 className="flex items-center gap-2 text-sm font-bold text-emerald-300">
                <CheckCircle2 className="h-4 w-4" />
                HexScholar 3-Agent Structured Pipeline
              </h3>
              <span className="rounded bg-emerald-500/20 px-2 py-0.5 text-[11px] font-semibold text-emerald-300">
                Grounding {result.agent3.grounding_score.toFixed(1)}%
              </span>
            </div>
            <div className="mt-3 space-y-2.5 text-xs text-slate-200">
              <div className="rounded-lg bg-slate-950/80 p-3">
                <p className="font-semibold text-blue-300">1. Agent 1 Shorthand &amp; Strict JSON:</p>
                <p className="mt-1 font-mono text-[11px] text-indigo-200">
                  {result.agent1.extractions[0]?.shorthand_mdr}
                </p>
              </div>
              <div className="rounded-lg bg-slate-950/80 p-3">
                <p className="font-semibold text-emerald-300">2. Agent 2 Standardized 4-Column Matrix:</p>
                <p className="mt-1 text-slate-300">
                  {result.agent2.rows.length} aligned rows with verbatim metrics and explicit &apos;Not Explicitly
                  Stated&apos; fallbacks for omitted parameters.
                </p>
              </div>
              <div className="rounded-lg bg-slate-950/80 p-3">
                <p className="font-semibold text-violet-300">3. Agent 3 IEEE Audit &amp; Grounded Capstone Gap:</p>
                <p className="mt-1 text-slate-200">{result.agent3.research_gaps[0]?.title}</p>
                <p className="mt-1 text-slate-400">{result.agent3.research_gaps[0]?.rationale}</p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
