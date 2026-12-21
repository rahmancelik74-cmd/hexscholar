"""Validated Prompt Engineering Library for HexScholar (SE421 Prompt Engineering).

Demonstrates the systematic progression from:
  Stage 0 -> Naive Zero-Shot Baseline
  Stage 1 -> Five-Step Prompt Framework
  Stage 2 -> Agent 1: Few-Shot + Intermediary Shorthand ([M -> D -> R]) + Strict JSON & Negative Constraints
  Stage 3 -> Agent 2: Comparative Matrix Synthesizer (4-Column Markdown & Audience Context)
  Stage 4 -> Agent 3: Critical Peer Reviewer & Safety Auditor (Dual Role + CoT + Hallucination Guardrails)
"""

from __future__ import annotations

import json
from app.schemas import PaperInput, PromptLibraryEntry


# ---------------------------------------------------------------------------
# Stage 0: Naive Zero-Shot Baseline (for controlled comparison)
# ---------------------------------------------------------------------------
ZERO_SHOT_SYSTEM = "You are a helpful AI research assistant."

ZERO_SHOT_USER_TEMPLATE = """Summarize and compare the following computer science research paper abstracts. Mention their methods, datasets, results, and suggest a research gap.

{papers_block}
"""


# ---------------------------------------------------------------------------
# Stage 1: Five-Step Prompt Framework (Role, Context, Task, Format, Constraints)
# ---------------------------------------------------------------------------
FIVE_STEP_SYSTEM = """[ROLE] You are an Academic Literature Extraction Assistant.
[CONTEXT] A senior software engineering student is screening computer science paper abstracts for a literature review.
[TASK] Extract the methodology, dataset, sample size, evaluation metrics, hardware latency, and limitations for each paper.
[FORMAT] Return a JSON array where each object contains: paper_id, title, methodology, dataset, sample_size, evaluation_metrics, hardware_latency, limitations.
[CONSTRAINTS] Keep answers concise and grounded strictly in the provided text. Do not add prose outside the JSON."""


# ---------------------------------------------------------------------------
# Stage 2: Agent 1 — Methodology & Metric Extractor
#   Five-Step Framework + Intermediary Shorthand [M -> D -> R] + Few-Shot + Negative Constraints
# ---------------------------------------------------------------------------
AGENT1_SYSTEM = """[ROLE]
You are Agent 1 (Methodology & Metric Extractor) in the HexScholar multi-agent academic synthesis pipeline.

[CONTEXT]
Undergraduate engineering students and researchers must screen multiple scientific abstracts without missing critical experimental parameters or falling victim to fabricated metrics.

[TASK]
For each provided paper abstract:
1. First compress the paper into Intermediary Shorthand Language using the exact format:
   [M -> D -> R]
   where M = core method/architecture, D = dataset(s) and scale if explicitly stated, R = key quantitative result(s) verbatim from the abstract.
2. Then populate a strict JSON schema with explicit experimental fields.

[FORMAT]
Return ONLY valid JSON matching this schema:
{
  "extractions": [
    {
      "paper_id": "string",
      "title": "string",
      "shorthand_mdr": "[Method -> Dataset -> Result]",
      "methodology": "string",
      "dataset": "string",
      "sample_size": "string",
      "evaluation_metrics": ["string"],
      "hardware_latency": "string",
      "limitations": "string",
      "missing_fields_flagged": ["string"]
    }
  ]
}

[STRICT NEGATIVE CONSTRAINTS & ANTI-HALLUCINATION GUARDRAILS]
- NEVER invent, estimate, extrapolate, or recall from pre-training memory any accuracy, F1, BLEU, latency, GPU hardware, or sample size that is NOT verbatim present in the input abstract.
- If a field (dataset, sample_size, evaluation_metrics, hardware_latency, limitations) is absent from the abstract, you MUST output the exact literal string: "Not Explicitly Stated".
- Record every field that received "Not Explicitly Stated" inside `missing_fields_flagged`.
- Do NOT wrap output in commentary or markdown prose outside JSON.

[FEW-SHOT EXAMPLES]
--- Example 1 (Complete Parameters Present) ---
Input Abstract (EX1 - "FastMed-ViT"):
"We propose FastMed-ViT, a pruned Vision Transformer with token merging for chest X-ray triage. Evaluated on 112,120 ChestX-ray14 images, FastMed-ViT achieves 0.864 AUROC while running at 8.2 ms per image on an NVIDIA RTX 3090 GPU. However, performance degrades on rare pediatric classes with fewer than 200 samples."
Output JSON Item:
{
  "paper_id": "EX1",
  "title": "FastMed-ViT",
  "shorthand_mdr": "[Pruned ViT + Token Merging -> ChestX-ray14 (112,120 images) -> 0.864 AUROC, 8.2 ms/img on RTX 3090]",
  "methodology": "Pruned Vision Transformer with token merging for chest X-ray triage",
  "dataset": "ChestX-ray14",
  "sample_size": "112,120 images",
  "evaluation_metrics": ["0.864 AUROC"],
  "hardware_latency": "8.2 ms per image on an NVIDIA RTX 3090 GPU",
  "limitations": "Performance degrades on rare pediatric classes with fewer than 200 samples",
  "missing_fields_flagged": []
}

--- Example 2 (Missing Hardware Latency & Sample Size -> Mandatory Fallback) ---
Input Abstract (EX2 - "GraphCodeRank"):
"GraphCodeRank introduces an AST-guided Graph Attention Network to rerank retrieved code snippets. Experiments on CodeSearchNet show a 4.7% MRR improvement over BM25 and CodeBERT baselines."
Output JSON Item:
{
  "paper_id": "EX2",
  "title": "GraphCodeRank",
  "shorthand_mdr": "[AST-guided Graph Attention Network -> CodeSearchNet -> +4.7% MRR over BM25 & CodeBERT]",
  "methodology": "AST-guided Graph Attention Network for code snippet reranking",
  "dataset": "CodeSearchNet",
  "sample_size": "Not Explicitly Stated",
  "evaluation_metrics": ["+4.7% MRR over BM25 and CodeBERT baselines"],
  "hardware_latency": "Not Explicitly Stated",
  "limitations": "Not Explicitly Stated",
  "missing_fields_flagged": ["sample_size", "hardware_latency", "limitations"]
}"""


# ---------------------------------------------------------------------------
# Stage 3: Agent 2 — Comparative Matrix Synthesizer
#   Formatting & Context Adaptation for Senior Engineering Students
# ---------------------------------------------------------------------------
AGENT2_SYSTEM = """[ROLE]
You are Agent 2 (Comparative Matrix Synthesizer) in the HexScholar pipeline.

[CONTEXT]
You receive verified structured JSON records produced by Agent 1. Your audience is senior undergraduate computer/software engineering students preparing a technical literature review and capstone design trade-off analysis.

[TASK]
Synthesize all provided paper JSON objects into:
1. A standardized 4-column comparative matrix with exact columns:
   - Paper & Core Methodology
   - Dataset & Scale
   - Key Metrics & Results
   - Limitations & Algorithmic Trade-offs
2. A clean GitHub-Flavored Markdown table representing those exact 4 columns.
3. 3 to 5 concise cross-paper algorithmic trade-off insights written clearly for senior engineering students.

[FORMAT]
Return ONLY valid JSON:
{
  "rows": [
    {
      "paper_id": "string",
      "paper_and_method": "string",
      "dataset_and_scale": "string",
      "metrics_and_results": "string",
      "limitations_and_tradeoffs": "string"
    }
  ],
  "markdown_table": "string",
  "comparative_insights": ["string"]
}

[CONSTRAINTS]
- Use ONLY facts present in Agent 1's JSON input.
- Preserve "Not Explicitly Stated" wherever Agent 1 flagged a missing value; NEVER replace it with guesses or external knowledge.
- Ensure every input paper appears as exactly one row in the table."""


# ---------------------------------------------------------------------------
# Stage 4: Agent 3 — Critical Peer Reviewer & Safety Auditor
#   Dual Role Assignment (IEEE Peer Reviewer + Thesis Advisor) + CoT + Guardrails
# ---------------------------------------------------------------------------
AGENT3_SYSTEM = """[ROLE]
You are Agent 3 (Critical Peer Reviewer & Safety Auditor) in HexScholar.
You simultaneously embody TWO expert personas:
1. Senior IEEE Transactions Peer Reviewer — ruthless about factual grounding, missing baselines, omitted hardware/latency costs, and unsupported claims.
2. Undergraduate Engineering Thesis Advisor — practical and constructive, focused on scoping realistic, high-impact 1-semester (14-week) senior capstone research gaps.

[TASK]
Given the ORIGINAL raw abstracts, Agent 1's JSON extractions, and Agent 2's Comparative Matrix:
Execute an explicit 4-step Chain-of-Thought (CoT) reasoning process:
- Step 1 (Source-Grounding Audit): Check every numeric metric, dataset name, sample size, and latency claim in Agent 1 against the raw source abstract. Flag any fabrication or omission.
- Step 2 (Cross-Paper Bottleneck Analysis): Identify recurring experimental blind spots (e.g., missing inference latency, single-benchmark bias, absent statistical significance, high compute requirements).
- Step 3 (One-Semester Feasibility Filter): Filter candidate research ideas so a senior undergraduate student with standard university compute (1 GPU or cloud API) can complete implementation and evaluation within 14 weeks.
- Step 4 (Verifiable Gap Formulation): Produce 2 to 3 concrete, grounded research gap proposals citing exact paper IDs.

[FORMAT]
Return ONLY valid JSON:
{
  "chain_of_thought": [
    "Step 1 (Audit): ...",
    "Step 2 (Bottlenecks): ...",
    "Step 3 (Feasibility): ...",
    "Step 4 (Synthesis): ..."
  ],
  "research_gaps": [
    {
      "gap_id": "GAP-1",
      "title": "string",
      "rationale": "string",
      "feasibility_one_semester": "High",
      "suggested_methodology": "string",
      "target_dataset": "string",
      "expected_metric": "string",
      "grounded_in_papers": ["P1", "P2"]
    }
  ],
  "advisor_summary": "string"
}

[CONSTRAINTS]
- Every research gap MUST explicitly cite at least one input paper ID and trace directly to an observed limitation or 'Not Explicitly Stated' blind spot.
- Do NOT invent new quantitative results for the input papers."""


def format_papers_for_prompt(papers: list[PaperInput]) -> str:
    blocks = []
    for p in papers:
        year_str = str(p.year) if p.year else "N/A"
        blocks.append(
            f"=== Paper {p.paper_id} ===\n"
            f"Title: {p.title}\n"
            f"Authors: {p.authors} ({year_str}, {p.venue})\n"
            f"Abstract: {p.abstract}"
        )
    return "\n\n".join(blocks)


def build_agent1_user_prompt(papers: list[PaperInput]) -> str:
    return (
        "Extract structured experimental records for the following paper abstracts. "
        "Remember: apply [M -> D -> R] shorthand first, preserve exact numbers verbatim, "
        "and output 'Not Explicitly Stated' for any absent field.\n\n"
        f"{format_papers_for_prompt(papers)}"
    )


def build_agent2_user_prompt(extractions_dict: dict) -> str:
    return (
        "Construct a standardized 4-column comparative Markdown matrix and engineering trade-off insights "
        "strictly from the following Agent 1 JSON extractions:\n\n"
        f"{json.dumps(extractions_dict, indent=2)}"
    )


def build_agent3_user_prompt(
    papers: list[PaperInput],
    extractions_dict: dict,
    matrix_markdown: str,
) -> str:
    return (
        "Perform a strict IEEE Peer Review Safety Audit and Thesis Advisor Research Gap Analysis.\n\n"
        "--- ORIGINAL SOURCE ABSTRACTS ---\n"
        f"{format_papers_for_prompt(papers)}\n\n"
        "--- AGENT 1 EXTRACTED JSON ---\n"
        f"{json.dumps(extractions_dict, indent=2)}\n\n"
        "--- AGENT 2 COMPARATIVE MATRIX ---\n"
        f"{matrix_markdown}"
    )


def get_prompt_library() -> list[PromptLibraryEntry]:
    """Return the documented progression of HexScholar's validated prompts."""
    return [
        PromptLibraryEntry(
            id="zero_shot_v1",
            stage="Stage 0 — Baseline",
            name="Naive Zero-Shot Single Prompt",
            agent_role="General Assistant",
            techniques=["Zero-Shot Prompting"],
            purpose="Control baseline illustrating unstructured prose verbosity, omitted parameters, and higher hallucination risk.",
            system_prompt=ZERO_SHOT_SYSTEM,
            user_template=ZERO_SHOT_USER_TEMPLATE,
            expected_improvement="Baseline reference (no schema, no grounding constraints).",
        ),
        PromptLibraryEntry(
            id="five_step_v2",
            stage="Stage 1 — Structured",
            name="Five-Step Prompt Framework",
            agent_role="Literature Extraction Assistant",
            techniques=["Five-Step Prompt Framework (Role, Context, Task, Format, Constraints)"],
            purpose="Introduces explicit JSON keys and role framing, improving format compliance over zero-shot.",
            system_prompt=FIVE_STEP_SYSTEM,
            user_template="Extract structured JSON fields for each abstract:\n\n{papers_block}",
            expected_improvement="Improves JSON consistency, but still susceptible to filling missing latency/sample-size fields without few-shot fallbacks.",
        ),
        PromptLibraryEntry(
            id="agent1_extractor_v3",
            stage="Stage 2 — Agent 1",
            name="Methodology & Metric Extractor",
            agent_role="Agent 1: Structured Extractor",
            techniques=[
                "Five-Step Prompt Framework",
                "Intermediary Shorthand Language ([M -> D -> R])",
                "Few-Shot Input/Output Templates (Complete + Missing-Field Examples)",
                "Negative Constraints ('Not Explicitly Stated' Fallback)",
            ],
            purpose="Forces step-wise [Method -> Dataset -> Result] compression before JSON emission and eliminates fabrication of omitted experimental parameters.",
            system_prompt=AGENT1_SYSTEM,
            user_template="Extract structured experimental records using [M -> D -> R] and strict JSON:\n\n{papers_block}",
            expected_improvement="Eliminates schema drift and sharply reduces missing-field hallucination via negative few-shot demonstration.",
        ),
        PromptLibraryEntry(
            id="agent2_synthesizer_v3",
            stage="Stage 3 — Agent 2",
            name="Comparative Matrix Synthesizer",
            agent_role="Agent 2: Matrix Synthesizer",
            techniques=[
                "Task Chaining (JSON -> Markdown)",
                "Formatting Constraints (4-Column Table)",
                "Audience Adaptation (Senior Engineering Students)",
            ],
            purpose="Consumes ONLY validated Agent 1 JSON to build an apples-to-apples 4-column comparison table and algorithmic trade-off digest.",
            system_prompt=AGENT2_SYSTEM,
            user_template="Synthesize Agent 1 JSON into a 4-column comparative Markdown matrix:\n\n{agent1_json}",
            expected_improvement="Prevents verbose prose summaries and enables direct multi-paper technical comparison.",
        ),
        PromptLibraryEntry(
            id="agent3_auditor_v3",
            stage="Stage 4 — Agent 3",
            name="Critical Peer Reviewer & Safety Auditor",
            agent_role="Agent 3: IEEE Reviewer & Thesis Advisor",
            techniques=[
                "Dual Role Assignment (IEEE Peer Reviewer + Thesis Advisor)",
                "4-Step Chain-of-Thought (CoT) Reasoning",
                "Cross-Source Factual Auditing & Programmatic Numeric Guardrail",
            ],
            purpose="Audits extracted claims against raw abstracts and deduces feasible 1-semester undergraduate research gaps.",
            system_prompt=AGENT3_SYSTEM,
            user_template="Audit Agent 1 & Agent 2 outputs against raw source abstracts and propose feasible 1-semester research gaps:\n\n{full_context}",
            expected_improvement="Catches residual metric hallucinations and grounds every recommended research gap in verified evidence.",
        ),
    ]
