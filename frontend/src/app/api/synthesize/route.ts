import { NextResponse } from "next/server";
import { runStandalonePipeline } from "@/lib/pipelineEngine";
import type { PaperInput } from "@/lib/types";

const FASTAPI_URL = process.env.FASTAPI_URL || "http://127.0.0.1:8000";

export async function POST(req: Request) {
  try {
    const body = await req.json();
    const papers: PaperInput[] = body.papers ?? [];
    if (!Array.isArray(papers) || papers.length === 0) {
      return NextResponse.json({ detail: "At least one paper abstract is required." }, { status: 400 });
    }

    // Try proxying to local Python FastAPI 3-Agent Orchestrator first
    try {
      const controller = new AbortController();
      const timeout = setTimeout(() => controller.abort(), body.provider === "demo" ? 5000 : 55000);
      const upstream = await fetch(`${FASTAPI_URL}/api/synthesize`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
        signal: controller.signal,
      });
      clearTimeout(timeout);
      if (upstream.ok) {
        const data = await upstream.json();
        return NextResponse.json(data);
      }
      if (body.provider !== "demo") {
        const err = await upstream.json().catch(() => ({ detail: "FastAPI upstream error" }));
        return NextResponse.json(err, { status: upstream.status });
      }
    } catch {
      // Fall back cleanly to standalone TypeScript engine when FastAPI is offline (e.g., Vercel deploy)
      if (body.provider !== "demo") {
        return NextResponse.json(
          {
            detail:
              "FastAPI backend is not reachable for live LLM API execution. Start the Python FastAPI server (uvicorn app.main:app --port 8000) or switch to Interactive Demo Mode.",
          },
          { status: 503 }
        );
      }
    }

    const standalone = await runStandalonePipeline(papers, body.include_zero_shot_comparison ?? true);
    return NextResponse.json(standalone);
  } catch (err) {
    return NextResponse.json(
      { detail: err instanceof Error ? err.message : "Invalid request payload" },
      { status: 400 }
    );
  }
}
