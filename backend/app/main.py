"""FastAPI Application Entrypoint for HexScholar."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.orchestrator import run_hexscholar_pipeline
from app.prompts import get_prompt_library
from app.schemas import PromptLibraryEntry, SynthesisRequest, SynthesisResponse

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parents[2]
BENCHMARK_DATASET_PATH = ROOT_DIR / "evaluation" / "cs_benchmark_12.json"
BENCHMARK_RESULTS_PATH = ROOT_DIR / "evaluation" / "results" / "benchmark_results.json"

app = FastAPI(
    title="HexScholar API — Multi-Agent Academic Synthesis Engine",
    description=(
        "SE421 Prompt Engineering Final Project (Üsküdar University) by Abdurrahman Çelik (220201003). "
        "3-Agent Task Chaining pipeline with [M -> D -> R] shorthand, Few-Shot extraction, "
        "4-column comparative matrix synthesis, and IEEE CoT safety auditing."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "HexScholar FastAPI 3-Agent Orchestrator"}


@app.get("/api/prompts", response_model=list[PromptLibraryEntry])
def list_prompts() -> list[PromptLibraryEntry]:
    return get_prompt_library()


@app.get("/api/presets")
def list_benchmark_presets() -> dict[str, Any]:
    if not BENCHMARK_DATASET_PATH.exists():
        return {"papers": [], "groups": []}
    data = json.loads(BENCHMARK_DATASET_PATH.read_text(encoding="utf-8"))
    return data


@app.get("/api/benchmark")
def get_benchmark_results() -> dict[str, Any]:
    if not BENCHMARK_RESULTS_PATH.exists():
        return {"status": "not_generated", "summary": []}
    return json.loads(BENCHMARK_RESULTS_PATH.read_text(encoding="utf-8"))


@app.post("/api/synthesize", response_model=SynthesisResponse)
async def synthesize_papers(request: SynthesisRequest) -> SynthesisResponse:
    try:
        return await run_hexscholar_pipeline(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Synthesis pipeline error: {exc}") from exc
