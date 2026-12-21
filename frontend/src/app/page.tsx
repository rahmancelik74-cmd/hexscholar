"use client";

import React, { useEffect, useState } from "react";
import {
  BarChart3,
  BookOpen,
  Cpu,
  FlaskConical,
  Hexagon,
  KeyRound,
  Loader2,
  Play,
  Plus,
  Trash2,
} from "lucide-react";
import AgentPipelineView from "@/components/AgentPipelineView";
import BenchmarkDashboardView from "@/components/BenchmarkDashboardView";
import PromptLibraryView from "@/components/PromptLibraryView";
import type {
  BenchmarkResults,
  PaperInput,
  PresetsResponse,
  PromptLibraryEntry,
  SynthesisResponse,
} from "@/lib/types";

type MainTab = "workbench" | "prompts" | "benchmark";

const DEFAULT_PAPERS: PaperInput[] = [
  {
    paper_id: "P1",
    title: "CiteGuard-RAG: Self-Verifying Retrieval-Augmented Generation for Scientific QA",
    authors: "M. Lin, S. Rao, D. Chen",
    year: 2025,
    venue: "ACL 2025",
    abstract:
      "We propose CiteGuard-RAG, a two-stage retrieval-augmented generation architecture that couples dense passage retrieval with an entailment-based claim verifier for scientific question answering. Evaluated on 14,500 PubMedQA and SciFact queries, CiteGuard-RAG achieves 84.6% F1-score and reduces unsupported citation hallucinations by 41.2% compared to standard RAG baselines. However, the dual-pass entailment verifier introduces a 2.4x compute overhead and degrades when relevant evidence spans more than three documents.",
  },
  {
    paper_id: "P2",
    title: "SparseLoRA: Dynamic Rank Allocation for Parameter-Efficient Instruction Tuning",
    authors: "K. Takahashi, E. Morales",
    year: 2025,
    venue: "EMNLP 2025",
    abstract:
      "We introduce SparseLoRA, a gradient-sensitivity pruning schedule that dynamically reallocates low-rank adapter capacity across Transformer layers during instruction fine-tuning. Benchmarked on MMLU and GSM8K, SparseLoRA attains 73.8% accuracy on MMLU and 68.4% accuracy on GSM8K while training only 0.4% of base parameters. Inference latency remains 18.5 ms per token on a single NVIDIA A100 GPU. Despite strong parameter efficiency, dynamic rank pruning is sensitive to the warmup learning rate.",
  },
  {
    paper_id: "P3",
    title: "SchemaPrompt: Grammar-Constrained Decoding for Structured Clinical Extraction",
    authors: "R. Alvarez, T. Ndiaye",
    year: 2024,
    venue: "NAACL 2024",
    abstract:
      "SchemaPrompt presents a finite-state grammar-constrained decoding pipeline combined with five-step few-shot prompt templates to extract medication dosages from unstructured electronic health records. Tested on 8,200 MIMIC-IV clinical notes, SchemaPrompt achieves 99.4% JSON validity and 91.2% exact match accuracy over unconstrained prompting.",
  },
];

export default function HomePage() {
  const [activeTab, setActiveTab] = useState<MainTab>("workbench");
  const [papers, setPapers] = useState<PaperInput[]>(DEFAULT_PAPERS);
  const [provider, setProvider] = useState<"demo" | "gemini" | "openai">("demo");
  const [apiKey, setApiKey] = useState("");
  const [includeZeroShot, setIncludeZeroShot] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<SynthesisResponse | null>(null);

  const [prompts, setPrompts] = useState<PromptLibraryEntry[]>([]);
  const [presets, setPresets] = useState<PresetsResponse | null>(null);
  const [benchmark, setBenchmark] = useState<BenchmarkResults | null>(null);

  useEffect(() => {
    fetch("/api/prompts")
      .then((r) => r.json())
      .then(setPrompts)
      .catch(() => {});
    fetch("/api/presets")
      .then((r) => r.json())
      .then(setPresets)
      .catch(() => {});
    fetch("/api/benchmark")
      .then((r) => (r.ok ? r.json() : null))
      .then(setBenchmark)
      .catch(() => {});
  }, []);

  const handleLoadPresetGroup = (groupId: string) => {
    if (!presets) return;
    const grp = presets.preset_groups.find((g) => g.id === groupId);
    if (!grp) return;
    const matched = presets.papers.filter((p) => grp.paper_ids.includes(p.paper_id));
    if (matched.length > 0) {
      setPapers(matched);
      setResult(null);
      setError(null);
    }
  };

  const handleAddPaper = () => {
    const nextNum = papers.length + 1;
    setPapers([
      ...papers,
      {
        paper_id: `P${nextNum}`,
        title: "",
        authors: "",
        year: 2025,
        venue: "",
        abstract: "",
      },
    ]);
  };

  const handleRemovePaper = (idx: number) => {
    if (papers.length <= 1) return;
    setPapers(papers.filter((_, i) => i !== idx));
  };

  const handleUpdatePaper = (idx: number, field: keyof PaperInput, value: string) => {
    setPapers((prev) =>
      prev.map((p, i) => (i === idx ? { ...p, [field]: field === "year" ? Number(value) || 2025 : value } : p))
    );
  };

  const handleRunSynthesis = async () => {
    setError(null);
    const validPapers = papers.filter((p) => p.title.trim().length >= 3 && p.abstract.trim().length >= 30);
    if (validPapers.length === 0) {
      setError("Please enter at least one paper with a title and abstract (30+ characters).");
      return;
    }

    setLoading(true);
    try {
      const res = await fetch("/api/synthesize", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          papers: validPapers,
          provider,
          api_key: apiKey.trim() || undefined,
          include_zero_shot_comparison: includeZeroShot,
        }),
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || "Synthesis request failed.");
      }
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unexpected error running pipeline.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen pb-16">
      {/* Sticky Top Header */}
      <header className="sticky top-0 z-30 border-b border-slate-800/90 bg-slate-950/85 backdrop-blur-md">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-5 py-3.5">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 shadow-lg shadow-indigo-500/25">
              <Hexagon className="h-5 w-5 text-white" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-base font-extrabold tracking-tight text-white">HexScholar</h1>
                <span className="rounded-full border border-indigo-500/40 bg-indigo-950/60 px-2 py-0.5 font-mono text-[10px] font-semibold text-indigo-300">
                  SE421 Multi-Agent System
                </span>
              </div>
              <p className="text-xs text-slate-400">
                Academic Research &amp; Methodology Synthesis Using Structured Prompt Engineering
              </p>
            </div>
          </div>

          <nav className="flex items-center gap-1.5 rounded-xl border border-slate-800 bg-slate-900/90 p-1">
            <button
              onClick={() => setActiveTab("workbench")}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                activeTab === "workbench" ? "bg-indigo-600 text-white" : "text-slate-400 hover:text-white"
              }`}
            >
              <FlaskConical className="h-3.5 w-3.5" />
              3-Agent Workbench
            </button>
            <button
              onClick={() => setActiveTab("prompts")}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                activeTab === "prompts" ? "bg-indigo-600 text-white" : "text-slate-400 hover:text-white"
              }`}
            >
              <BookOpen className="h-3.5 w-3.5" />
              Prompt Library ({prompts.length || 5})
            </button>
            <button
              onClick={() => setActiveTab("benchmark")}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                activeTab === "benchmark" ? "bg-indigo-600 text-white" : "text-slate-400 hover:text-white"
              }`}
            >
              <BarChart3 className="h-3.5 w-3.5" />
              CS-12 Evaluation
            </button>
          </nav>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-5 pt-6">
        {activeTab === "workbench" && (
          <div className="space-y-6">
            {/* Configuration & Preset Strip */}
            <section className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
              <div className="flex flex-wrap items-center justify-between gap-4">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="text-xs font-semibold text-slate-400">Load CS-12 Presets:</span>
                  {(presets?.preset_groups ?? []).map((grp) => (
                    <button
                      key={grp.id}
                      onClick={() => handleLoadPresetGroup(grp.id)}
                      className="rounded-lg border border-slate-700 bg-slate-800/80 px-2.5 py-1.5 text-xs font-medium text-slate-200 transition hover:border-indigo-500 hover:text-white"
                    >
                      {grp.name}
                    </button>
                  ))}
                </div>

                <div className="flex flex-wrap items-center gap-2.5">
                  <div className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-950 px-2.5 py-1.5">
                    <Cpu className="h-3.5 w-3.5 text-indigo-400" />
                    <select
                      aria-label="LLM Engine Provider"
                      value={provider}
                      onChange={(e) => setProvider(e.target.value as "demo" | "gemini" | "openai")}
                      className="bg-transparent text-xs font-medium text-slate-200 outline-none"
                    >
                      <option value="demo" className="bg-slate-900">
                        Interactive Demo Engine (No Key)
                      </option>
                      <option value="gemini" className="bg-slate-900">
                        Google Gemini API (Live LLM)
                      </option>
                      <option value="openai" className="bg-slate-900">
                        OpenAI GPT-4o API (Live LLM)
                      </option>
                    </select>
                  </div>

                  {provider !== "demo" && (
                    <div className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-950 px-2.5 py-1.5">
                      <KeyRound className="h-3.5 w-3.5 text-amber-400" />
                      <input
                        type="password"
                        value={apiKey}
                        onChange={(e) => setApiKey(e.target.value)}
                        placeholder={`${provider === "gemini" ? "Gemini" : "OpenAI"} API Key (optional if in .env)`}
                        className="w-52 bg-transparent text-xs text-slate-200 placeholder-slate-500 outline-none"
                      />
                    </div>
                  )}

                  <label className="inline-flex cursor-pointer items-center gap-1.5 text-xs text-slate-300">
                    <input
                      type="checkbox"
                      checked={includeZeroShot}
                      onChange={(e) => setIncludeZeroShot(e.target.checked)}
                      className="rounded border-slate-600 accent-indigo-500"
                    />
                    Compare Zero-Shot
                  </label>
                </div>
              </div>
            </section>

            {/* Input Paper Abstracts Editor */}
            <section className="space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h2 className="text-sm font-bold text-white">
                  Input Research Paper Abstracts ({papers.length})
                </h2>
                <div className="flex items-center gap-2">
                  <button
                    onClick={handleAddPaper}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-indigo-500"
                  >
                    <Plus className="h-3.5 w-3.5" />
                    Add Paper
                  </button>
                  <button
                    onClick={handleRunSynthesis}
                    disabled={loading}
                    className="inline-flex items-center gap-2 rounded-lg bg-gradient-to-r from-indigo-600 to-violet-600 px-4 py-2 text-xs font-bold text-white shadow-lg shadow-indigo-500/25 transition hover:from-indigo-500 hover:to-violet-500 disabled:opacity-60"
                  >
                    {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
                    {loading ? "Running 3-Agent Pipeline..." : "Run HexScholar 3-Agent Synthesis"}
                  </button>
                </div>
              </div>

              {error && (
                <div className="rounded-xl border border-rose-500/40 bg-rose-950/30 px-4 py-3 text-xs text-rose-200">
                  {error}
                </div>
              )}

              <div className="grid gap-3 lg:grid-cols-3">
                {papers.map((paper, idx) => (
                  <div
                    key={`${paper.paper_id}-${idx}`}
                    className="flex flex-col rounded-xl border border-slate-800 bg-slate-900/65 p-3.5"
                  >
                    <div className="mb-2 flex items-center justify-between gap-2">
                      <span className="rounded bg-indigo-500/20 px-2 py-0.5 font-mono text-xs font-bold text-indigo-300">
                        {paper.paper_id}
                      </span>
                      <div className="flex items-center gap-1.5">
                        <input
                          value={paper.venue}
                          onChange={(e) => handleUpdatePaper(idx, "venue", e.target.value)}
                          placeholder="Venue (e.g. ACL 2025)"
                          className="w-28 rounded border border-slate-800 bg-slate-950 px-2 py-0.5 text-[11px] text-slate-300 outline-none focus:border-indigo-500"
                        />
                        {papers.length > 1 && (
                          <button
                            onClick={() => handleRemovePaper(idx)}
                            aria-label={`Remove ${paper.paper_id}`}
                            className="rounded p-1 text-slate-500 hover:bg-slate-800 hover:text-rose-400"
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        )}
                      </div>
                    </div>

                    <input
                      value={paper.title}
                      onChange={(e) => handleUpdatePaper(idx, "title", e.target.value)}
                      placeholder="Paper Title"
                      className="mb-2 w-full rounded-lg border border-slate-800 bg-slate-950 px-2.5 py-1.5 text-xs font-semibold text-white placeholder-slate-500 outline-none focus:border-indigo-500"
                    />

                    <textarea
                      rows={5}
                      value={paper.abstract}
                      onChange={(e) => handleUpdatePaper(idx, "abstract", e.target.value)}
                      placeholder="Paste scientific paper abstract here..."
                      className="w-full flex-1 resize-none rounded-lg border border-slate-800 bg-slate-950 px-2.5 py-2 text-xs leading-relaxed text-slate-300 placeholder-slate-500 outline-none focus:border-indigo-500"
                    />
                  </div>
                ))}
              </div>
            </section>

            {/* Pipeline Results */}
            {result && (
              <section className="rounded-2xl border border-slate-800 bg-slate-900/40 p-5">
                <AgentPipelineView result={result} />
              </section>
            )}
          </div>
        )}

        {activeTab === "prompts" && <PromptLibraryView prompts={prompts} />}
        {activeTab === "benchmark" && <BenchmarkDashboardView benchmark={benchmark} />}
      </main>

      <footer className="mx-auto mt-12 max-w-7xl border-t border-slate-800/80 px-5 pt-5 text-center text-xs text-slate-500">
        HexScholar — Üsküdar University | SE421 Prompt Engineering (2026–2027 Fall) | Abdurrahman Çelik (220201003) |
        Instructor: Asst. Prof. Dr. Faezeh Rohani
      </footer>
    </div>
  );
}
