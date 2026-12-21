"use client";

import React, { useState } from "react";
import { Check, Copy, Terminal } from "lucide-react";
import type { PromptLibraryEntry } from "@/lib/types";

interface Props {
  prompts: PromptLibraryEntry[];
}

export default function PromptLibraryView({ prompts }: Props) {
  const [selectedId, setSelectedId] = useState<string>(prompts[2]?.id ?? prompts[0]?.id ?? "");
  const [copiedId, setCopiedId] = useState<string | null>(null);

  const selected = prompts.find((p) => p.id === selectedId) ?? prompts[0];

  const handleCopy = async (entry: PromptLibraryEntry) => {
    const full = `SYSTEM PROMPT:\n${entry.system_prompt}\n\nUSER TEMPLATE:\n${entry.user_template}`;
    await navigator.clipboard.writeText(full);
    setCopiedId(entry.id);
    setTimeout(() => setCopiedId(null), 1600);
  };

  if (!selected) return null;

  return (
    <div className="grid gap-5 lg:grid-cols-12">
      {/* Progression Sidebar */}
      <div className="space-y-2.5 lg:col-span-4">
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
          <h3 className="text-sm font-bold text-white">Validated Prompt Engineering Library</h3>
          <p className="mt-1 text-xs text-slate-400">
            Iterative SE421 progression from unstructured Zero-Shot prompting to HexScholar&apos;s 3-Agent Task Chaining
            architecture.
          </p>
        </div>

        {prompts.map((entry) => {
          const active = entry.id === selected.id;
          return (
            <button
              key={entry.id}
              onClick={() => setSelectedId(entry.id)}
              className={`w-full rounded-xl border p-3.5 text-left transition ${
                active
                  ? "border-indigo-500 bg-indigo-950/40 shadow-lg shadow-indigo-500/10"
                  : "border-slate-800 bg-slate-900/60 hover:border-slate-700"
              }`}
            >
              <div className="flex items-center justify-between gap-2">
                <span className="font-mono text-[11px] font-bold text-indigo-300">{entry.stage}</span>
                <span className="rounded bg-slate-800 px-1.5 py-0.5 font-mono text-[10px] text-slate-400">
                  {entry.id}
                </span>
              </div>
              <p className="mt-1 text-sm font-semibold text-white">{entry.name}</p>
              <p className="mt-1 text-xs text-slate-400">{entry.agent_role}</p>
            </button>
          );
        })}
      </div>

      {/* Prompt Detail Inspector */}
      <div className="space-y-4 lg:col-span-8">
        <div className="rounded-xl border border-slate-800 bg-slate-900/80 p-5">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <span className="rounded-md bg-indigo-600/20 px-2.5 py-1 font-mono text-xs font-bold text-indigo-300">
                {selected.stage}
              </span>
              <h2 className="mt-2 text-lg font-bold text-white">{selected.name}</h2>
              <p className="mt-1 text-xs text-slate-300">{selected.purpose}</p>
            </div>
            <button
              onClick={() => handleCopy(selected)}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-medium text-slate-200 hover:border-indigo-500"
            >
              {copiedId === selected.id ? <Check className="h-3.5 w-3.5 text-emerald-400" /> : <Copy className="h-3.5 w-3.5" />}
              {copiedId === selected.id ? "Copied" : "Copy Template"}
            </button>
          </div>

          <div className="mt-3 flex flex-wrap gap-1.5">
            {selected.techniques.map((t) => (
              <span
                key={t}
                className="rounded-full border border-indigo-500/30 bg-indigo-950/40 px-2.5 py-0.5 text-[11px] text-indigo-200"
              >
                {t}
              </span>
            ))}
          </div>

          <div className="mt-4 space-y-3">
            <div>
              <div className="mb-1.5 flex items-center gap-1.5 text-xs font-semibold text-slate-300">
                <Terminal className="h-3.5 w-3.5 text-indigo-400" />
                System Prompt
              </div>
              <pre className="max-h-80 overflow-auto whitespace-pre-wrap rounded-xl border border-slate-800 bg-slate-950 p-4 font-mono text-xs text-slate-200">
                {selected.system_prompt}
              </pre>
            </div>

            <div>
              <div className="mb-1.5 text-xs font-semibold text-slate-300">User Input Template</div>
              <pre className="overflow-auto whitespace-pre-wrap rounded-xl border border-slate-800 bg-slate-950 p-3.5 font-mono text-xs text-sky-200">
                {selected.user_template}
              </pre>
            </div>

            <div className="rounded-lg border border-emerald-500/25 bg-emerald-950/20 px-3.5 py-2.5 text-xs text-emerald-200">
              <span className="font-bold">Measured / Expected Impact: </span>
              {selected.expected_improvement}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
