import { NextResponse } from "next/server";
import fs from "node:fs";
import path from "node:path";

const FASTAPI_URL = process.env.FASTAPI_URL || "http://127.0.0.1:8000";

export async function GET() {
  try {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 1500);
    const res = await fetch(`${FASTAPI_URL}/api/benchmark`, { signal: controller.signal });
    clearTimeout(timeout);
    if (res.ok) {
      return NextResponse.json(await res.json());
    }
  } catch {
    // Fallback to local benchmark JSON file
  }
  const resultsPath = path.resolve(process.cwd(), "..", "evaluation", "results", "benchmark_results.json");
  if (fs.existsSync(resultsPath)) {
    return NextResponse.json(JSON.parse(fs.readFileSync(resultsPath, "utf-8")));
  }
  return NextResponse.json({ status: "not_generated" }, { status: 404 });
}
