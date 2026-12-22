import { NextResponse } from "next/server";
import bundledPresets from "@/data/cs_benchmark_12.json";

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
    // Fallback to bundled CS-12 dataset (works seamlessly on Vercel)
  }
  return NextResponse.json(bundledPresets);
}
