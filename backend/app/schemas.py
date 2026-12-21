"""Strict Pydantic v2 schemas for HexScholar's 3-Agent Task Chaining pipeline."""

from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator


NOT_EXPLICITLY_STATED = "Not Explicitly Stated"


class PaperInput(BaseModel):
    paper_id: str = Field(..., min_length=1, max_length=64, description="Short unique identifier, e.g. P1")
    title: str = Field(..., min_length=3, max_length=300)
    authors: str = Field(default="Unknown Authors", max_length=300)
    year: Optional[int] = Field(default=None, ge=1950, le=2030)
    venue: str = Field(default="Academic Venue", max_length=160)
    abstract: str = Field(..., min_length=30, max_length=8000)

    @field_validator("abstract", "title")
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be empty whitespace.")
        return cleaned


class Agent1PaperExtraction(BaseModel):
    paper_id: str
    title: str
    shorthand_mdr: str = Field(
        ...,
        description="Intermediary Shorthand Language [M -> D -> R] capturing Method -> Dataset -> Result",
    )
    methodology: str = Field(..., description="Core algorithm, architecture, or experimental method")
    dataset: str = Field(default=NOT_EXPLICITLY_STATED)
    sample_size: str = Field(default=NOT_EXPLICITLY_STATED)
    evaluation_metrics: list[str] = Field(default_factory=lambda: [NOT_EXPLICITLY_STATED])
    hardware_latency: str = Field(default=NOT_EXPLICITLY_STATED)
    limitations: str = Field(default=NOT_EXPLICITLY_STATED)
    missing_fields_flagged: list[str] = Field(default_factory=list)


class Agent1Output(BaseModel):
    prompt_id: str = "agent1_extractor_v3"
    prompt_techniques: list[str] = Field(
        default_factory=lambda: [
            "Five-Step Prompt Framework",
            "Intermediary Shorthand Language ([M -> D -> R])",
            "Few-Shot Input/Output Template",
            "Strict Negative Constraints ('Not Explicitly Stated' Fallback)",
        ]
    )
    extractions: list[Agent1PaperExtraction]
    schema_valid: bool = True
    latency_ms: int = 0


class MatrixRow(BaseModel):
    paper_id: str
    paper_and_method: str
    dataset_and_scale: str
    metrics_and_results: str
    limitations_and_tradeoffs: str


class Agent2Output(BaseModel):
    prompt_id: str = "agent2_synthesizer_v3"
    prompt_techniques: list[str] = Field(
        default_factory=lambda: [
            "Context-Constrained Formatting",
            "Audience Adaptation (Senior Engineering Students)",
            "Standardized 4-Column Markdown Synthesis",
        ]
    )
    columns: list[str] = Field(
        default_factory=lambda: [
            "Paper & Core Methodology",
            "Dataset & Scale",
            "Key Metrics & Results",
            "Limitations & Algorithmic Trade-offs",
        ]
    )
    rows: list[MatrixRow]
    markdown_table: str
    comparative_insights: list[str]
    latency_ms: int = 0


class AuditFinding(BaseModel):
    paper_id: str
    field: str
    extracted_value: str
    status: Literal["VERIFIED", "FALLBACK_CORRECT", "HALLUCINATION_FLAGGED"]
    evidence: str


class ResearchGap(BaseModel):
    gap_id: str
    title: str
    rationale: str
    feasibility_one_semester: Literal["High", "Medium"]
    suggested_methodology: str
    target_dataset: str
    expected_metric: str
    grounded_in_papers: list[str]


class Agent3Output(BaseModel):
    prompt_id: str = "agent3_auditor_v3"
    prompt_techniques: list[str] = Field(
        default_factory=lambda: [
            "Dual Role Assignment (IEEE Peer Reviewer + Thesis Advisor)",
            "4-Step Chain-of-Thought (CoT) Reasoning",
            "Cross-Source Grounding Audit & Hallucination Guardrail",
        ]
    )
    chain_of_thought: list[str]
    safety_audit_status: Literal["PASS", "FLAGGED_AND_CORRECTED", "WARNING"]
    grounding_score: float = Field(..., ge=0.0, le=100.0)
    hallucinations_detected: int = Field(default=0, ge=0)
    audit_findings: list[AuditFinding]
    research_gaps: list[ResearchGap]
    advisor_summary: str
    latency_ms: int = 0


class ZeroShotBaselineOutput(BaseModel):
    prompt_id: str = "zero_shot_v1"
    raw_summary: str
    diagnosed_flaws: list[str]
    schema_compliant: bool = False
    missing_fields_count: int = 0


class SynthesisRequest(BaseModel):
    papers: list[PaperInput] = Field(..., min_length=1, max_length=15)
    provider: Literal["demo", "gemini", "openai"] = "demo"
    api_key: Optional[str] = Field(default=None, description="Optional user-supplied API key (never persisted)")
    model: Optional[str] = Field(default=None, description="Optional model override, e.g. gemini-2.5-flash or gpt-4o-mini")
    include_zero_shot_comparison: bool = True


class SynthesisResponse(BaseModel):
    system_version: str = "HexScholar v1.0 (SE421)"
    provider_used: str
    model_used: str
    paper_count: int
    total_latency_ms: int
    agent1: Agent1Output
    agent2: Agent2Output
    agent3: Agent3Output
    zero_shot_baseline: Optional[ZeroShotBaselineOutput] = None
    export_markdown: str


class PromptLibraryEntry(BaseModel):
    id: str
    stage: str
    name: str
    agent_role: str
    techniques: list[str]
    purpose: str
    system_prompt: str
    user_template: str
    expected_improvement: str
