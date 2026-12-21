# HexScholar: A Multi-Agent Academic Research & Methodology Synthesis System

**Course:** SE421 – Prompt Engineering (2026–2027 Fall), Üsküdar University  
**Instructor:** Asst. Prof. Dr. Faezeh Rohani  
**Author:** Abdurrahman Çelik (`220201003`)

HexScholar is a structured 3-Agent Task Chaining web application and evaluation framework designed to eliminate verbosity, parameter omission, and metric hallucination during computer science literature reviews.

---

## System Architecture (3-Agent Task Chaining + Safety Guardrail)

1. **Agent 1 — Methodology & Metric Extractor (`agent1_extractor_v3`)**
   - Applies the **Five-Step Prompt Framework** (Role, Context, Task, Format, Constraints), **Intermediary Shorthand Language (`[M -> D -> R]`)**, **Few-Shot Input/Output Templates**, and strict negative constraints (`"Not Explicitly Stated"` fallback).
   - Emits strict Pydantic-validated JSON records (`methodology`, `dataset`, `sample_size`, `evaluation_metrics`, `hardware_latency`, `limitations`).
2. **Programmatic Safety & Grounding Guardrail (`backend/app/guardrails.py`)**
   - Cross-verifies every extracted numeric value, dataset, sample scale, and latency claim directly against the raw source abstract.
   - Auto-sanitizes ungrounded figures to `"Not Explicitly Stated"` and computes a verifiable `grounding_score` (0–100%).
3. **Agent 2 — Comparative Matrix Synthesizer (`agent2_synthesizer_v3`)**
   - Consumes verified Agent 1 JSON records to construct a standardized **4-column Markdown comparison matrix** tailored to senior undergraduate engineering students.
4. **Agent 3 — Critical Peer Reviewer & Safety Auditor (`agent3_auditor_v3`)**
   - Combines dual personas (**IEEE Transactions Peer Reviewer** + **Undergraduate Thesis Advisor**) with **4-step Chain-of-Thought (CoT)** reasoning to verify factual grounding and propose feasible **1-semester (14-week) research gaps**.

---

## Repository Structure

```
hexscholar/
├── backend/                  # FastAPI 3-Agent Orchestrator & Guardrails
│   ├── app/
│   │   ├── main.py           # REST API endpoints (/health, /api/synthesize, /api/prompts, /api/presets, /api/benchmark)
│   │   ├── orchestrator.py   # Sequential 3-agent task chaining + Zero-Shot baseline comparison
│   │   ├── prompts.py        # Validated Prompt Engineering Library (Stages 0–4)
│   │   ├── guardrails.py     # Deterministic numeric & lexical grounding auditor
│   │   ├── llm_client.py     # Google Gemini API, OpenAI API, and Interactive Demo Engine
│   │   └── schemas.py        # Strict Pydantic v2 schemas
│   └── tests/                # Pytest verification suite
├── frontend/                 # Next.js 15 + TypeScript + Tailwind CSS Dashboard
├── evaluation/               # CS-12 Benchmark Dataset, Evaluation Runner & Matplotlib Figures
│   ├── cs_benchmark_12.json
│   ├── run_benchmark.py
│   └── generate_charts.py
└── docs/                     # Final Report (.docx), Figures, & Presentation Script
    ├── HexScholar_Final_Report.docx
    ├── Presentation_Script_5to10min.md
    └── figures/
```

---

## Quick Start (Local Development)

### 1. Run Python FastAPI Backend
```powershell
cd backend
..\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```
*(Optional: copy `backend/.env.example` to `backend/.env` and add `GEMINI_API_KEY` or `OPENAI_API_KEY` for live LLM inference. Interactive Demo Mode works out-of-the-box without an API key.)*

### 2. Run Next.js HexScholar Dashboard
```powershell
cd frontend
npm install
npm run dev
```
Open **http://localhost:3000** in your browser.

### 3. Run Automated Tests & CS-12 Benchmark Evaluation
```powershell
# Run pytest unit & guardrail tests
.\.venv\Scripts\pytest.exe backend/tests -v

# Run CS-12 Benchmark Evaluation (offline deterministic + 24-case hallucination stress test)
.\.venv\Scripts\python.exe evaluation/run_benchmark.py --mode offline

# Optional: Run live LLM API benchmark with your Gemini or OpenAI key
.\.venv\Scripts\python.exe evaluation/run_benchmark.py --mode gemini --api-key YOUR_GEMINI_KEY
```

---

## Key Evaluation Results (CS-12 Benchmark)

| Metric | Measured Result |
| :--- | :--- |
| Field Extraction Accuracy (12 CS Abstracts, 60 Fields) | **96.67%** |
| Strict JSON Schema Compliance | **100.0%** |
| Missing-Field Fallback Accuracy (`'Not Explicitly Stated'`) | **92.86%** |
| Adversarial Guardrail Recall (24 Injected Hallucinations) | **100.0% (24/24)** |
| Adversarial Guardrail Precision (Clean Abstracts) | **100.0% (0 False Positives)** |
| Post-Audit Residual Hallucinations | **0** |
