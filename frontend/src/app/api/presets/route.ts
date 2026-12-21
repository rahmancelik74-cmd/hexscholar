import { NextResponse } from "next/server";
import fs from "node:fs";
import path from "node:path";

const FASTAPI_URL = process.env.FASTAPI_URL || "http://127.0.0.1:8000";

export async function GET() {
  try {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 1500);
    const res = await fetch(`${FASTAPI_URL}/api/presets`, { signal: controller.signal });
    clearTimeout(timeout);
    if (res.ok) {
      return NextResponse.json(await res.json());
    }
  } catch {
    // Fallback to local evaluation JSON file
  }
  const datasetPath = path.resolve(process.cwd(), "..", "evaluation", "cs_benchmark_12.json");
  if (fs.existsSync(datasetPath)) {
    return NextResponse.json(JSON.parse(fs.readFileSync(datasetPath, "utf-8")));
  }
  return NextResponse.json({ benchmark_name: "CS-12", preset_groups: [], papers: [] });
}
