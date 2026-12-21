"""Automated test suite for HexScholar 3-Agent Pipeline & Hallucination Guardrails."""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.guardrails import audit_and_sanitize_extractions
from app.main import app
from app.schemas import NOT_EXPLICITLY_STATED, Agent1PaperExtraction, PaperInput

client = TestClient(app)


SAMPLE_PAPERS = [
    {
        "paper_id": "P1",
        "title": "FastMed-ViT: Token-Merged Vision Transformers for Clinical Triage",
        "authors": "A. Patel et al.",
        "year": 2025,
        "venue": "IEEE TMI",
        "abstract": (
            "We propose FastMed-ViT, a pruned Vision Transformer with adaptive token merging for rapid chest X-ray triage. "
            "Evaluated on 112,120 ChestX-ray14 images, FastMed-ViT achieves 0.864 AUROC while running at 8.2 ms per image on an NVIDIA RTX 3090 GPU. "
            "However, diagnostic sensitivity degrades on rare pediatric classes containing fewer than 200 labeled samples."
        ),
    },
    {
        "paper_id": "P2",
        "title": "GraphCodeRank: AST-Guided Reranking for Code Search",
        "authors": "L. Zhang et al.",
        "year": 2025,
        "venue": "ACL",
        "abstract": (
            "GraphCodeRank introduces an AST-guided Graph Attention Network to rerank candidate source code snippets. "
            "Experiments on CodeSearchNet demonstrate a +4.7% MRR improvement over BM25 and CodeBERT baselines. "
            "The model struggles when abstract syntax trees are incomplete due to syntactically invalid user queries."
        ),
    },
]


def test_health_and_prompt_library() -> None:
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    prompts_res = client.get("/api/prompts")
    assert prompts_res.status_code == 200
    prompts = prompts_res.json()
    assert len(prompts) == 5
    ids = [p["id"] for p in prompts]
    assert "zero_shot_v1" in ids
    assert "agent1_extractor_v3" in ids
    assert "agent2_synthesizer_v3" in ids
    assert "agent3_auditor_v3" in ids


def test_full_three_agent_synthesis_demo_mode() -> None:
    res = client.post(
        "/api/synthesize",
        json={
            "papers": SAMPLE_PAPERS,
            "provider": "demo",
            "include_zero_shot_comparison": True,
        },
    )
    assert res.status_code == 200
    data = res.json()

    assert data["paper_count"] == 2
    assert len(data["agent1"]["extractions"]) == 2

    # P1 has explicit latency & sample size; P2 omits both -> must fallback to 'Not Explicitly Stated'
    p1_ext = data["agent1"]["extractions"][0]
    p2_ext = data["agent1"]["extractions"][1]
    assert "ChestX-ray14" in p1_ext["dataset"]
    assert "112,120" in p1_ext["sample_size"]
    assert "8.2 ms" in p1_ext["hardware_latency"]
    assert p1_ext["shorthand_mdr"].startswith("[") and "->" in p1_ext["shorthand_mdr"]

    assert "CodeSearchNet" in p2_ext["dataset"]
    assert p2_ext["sample_size"] == NOT_EXPLICITLY_STATED
    assert p2_ext["hardware_latency"] == NOT_EXPLICITLY_STATED
    assert "hardware_latency" in p2_ext["missing_fields_flagged"]

    # Agent 2 produces standardized 4-column Markdown table
    assert len(data["agent2"]["columns"]) == 4
    assert len(data["agent2"]["rows"]) == 2
    assert "| Paper & Core Methodology | Dataset & Scale |" in data["agent2"]["markdown_table"]

    # Agent 3 produces 4-step CoT + verified research gaps + 100% grounding score
    assert len(data["agent3"]["chain_of_thought"]) == 4
    assert data["agent3"]["safety_audit_status"] == "PASS"
    assert data["agent3"]["grounding_score"] == 100.0
    assert data["agent3"]["hallucinations_detected"] == 0
    assert len(data["agent3"]["research_gaps"]) >= 2

    # Zero-shot baseline comparison included
    assert data["zero_shot_baseline"] is not None
    assert data["zero_shot_baseline"]["schema_compliant"] is False


def test_guardrail_catches_and_sanitizes_injected_hallucinations() -> None:
    paper = PaperInput(**SAMPLE_PAPERS[1])
    hallucinated_extraction = Agent1PaperExtraction(
        paper_id="P2",
        title=paper.title,
        shorthand_mdr="[AST-GAT -> CodeSearchNet -> +4.7% MRR]",
        methodology="AST-guided Graph Attention Network",
        dataset="CodeSearchNet",
        sample_size="250,000 functions",  # HALLUCINATED! Not in abstract
        evaluation_metrics=["+4.7% MRR", "96.4% accuracy"],  # 96.4% is HALLUCINATED!
        hardware_latency="3.8 ms per query on NVIDIA A100",  # HALLUCINATED!
        limitations="Struggles on syntactically invalid user queries.",
        missing_fields_flagged=[],
    )

    sanitized, findings, grounding_score, hallucinations = audit_and_sanitize_extractions(
        [paper], [hallucinated_extraction]
    )

    assert hallucinations == 3
    assert grounding_score < 100.0
    assert sanitized[0].sample_size == NOT_EXPLICITLY_STATED
    assert sanitized[0].hardware_latency == NOT_EXPLICITLY_STATED
    assert sanitized[0].evaluation_metrics == ["+4.7% MRR"]
    flagged_fields = {f.field for f in findings if f.status == "HALLUCINATION_FLAGGED"}
    assert flagged_fields == {"sample_size", "hardware_latency", "evaluation_metrics"}
