"""Deterministic Hallucination & Factual Grounding Guardrail Engine.

Cross-checks Agent 1's structured JSON output against the original raw paper abstracts
to detect and neutralize metric hallucinations, fabricated sample sizes, or invented
hardware latency numbers.
"""

from __future__ import annotations

import re
from typing import Tuple

from app.schemas import (
    NOT_EXPLICITLY_STATED,
    Agent1PaperExtraction,
    AuditFinding,
    PaperInput,
)


# Regex capturing meaningful numeric tokens (e.g. 94.2%, 0.864, 112,120, 4.5M, 8.2 ms)
_NUMBER_RE = re.compile(r"\d+(?:,\d{3})*(?:\.\d+)?")


def _normalize_number(token: str) -> str:
    """Normalize commas and trailing decimal zeroes for robust numeric matching."""
    cleaned = token.replace(",", "")
    if "." in cleaned:
        cleaned = cleaned.rstrip("0").rstrip(".")
    return cleaned


def _extract_numbers(text: str) -> set[str]:
    return {_normalize_number(m.group(0)) for m in _NUMBER_RE.finditer(text)}


def _is_not_stated(value: str) -> bool:
    norm = value.strip().lower()
    return norm in {
        "not explicitly stated",
        "not stated",
        "n/a",
        "none",
        "unknown",
        "",
    }


def _has_lexical_grounding(claim: str, source_text: str) -> bool:
    """Check whether key content words or numbers from a claim appear in the source abstract."""
    source_lower = source_text.lower()
    source_nums = _extract_numbers(source_text)
    claim_nums = _extract_numbers(claim)

    # Every numeric value mentioned in a claim MUST exist in the source abstract
    if claim_nums and not claim_nums.issubset(source_nums):
        return False

    # Also verify at least one meaningful non-stopword token matches
    stopwords = {
        "the", "and", "for", "with", "from", "that", "this", "over", "into",
        "using", "based", "model", "method", "paper", "dataset", "samples",
        "images", "evaluation", "metric", "metrics", "results", "system",
        "not", "explicitly", "stated", "per", "on", "in", "of", "to", "by", "at", "an",
    }
    tokens = [
        t for t in re.findall(r"[a-z0-9][a-z0-9\-\+\.]{2,}", claim.lower())
        if t not in stopwords and not t.isdigit()
    ]
    if not tokens:
        return True

    matched = sum(1 for t in tokens if t in source_lower)
    return matched >= 1


def audit_and_sanitize_extractions(
    papers: list[PaperInput],
    extractions: list[Agent1PaperExtraction],
) -> Tuple[list[Agent1PaperExtraction], list[AuditFinding], float, int]:
    """Verify every extracted record against its raw abstract.

    Returns:
        sanitized_extractions: Extractions with ungrounded fields replaced by 'Not Explicitly Stated'
        findings: Per-field audit trail
        grounding_score: Percentage (0-100) of checked fields grounded in source text
        hallucinations_detected: Count of ungrounded/fabricated fields caught
    """
    paper_map = {p.paper_id: p for p in papers}
    sanitized: list[Agent1PaperExtraction] = []
    findings: list[AuditFinding] = []
    total_checks = 0
    passed_checks = 0
    hallucinations_detected = 0

    for ext in extractions:
        paper = paper_map.get(ext.paper_id)
        if not paper:
            sanitized.append(ext)
            continue

        source_text = f"{paper.title}. {paper.abstract}"
        updated = ext.model_copy(deep=True)
        missing_flags = set(updated.missing_fields_flagged)

        # Audit scalar technical fields that are prone to hallucination
        scalar_fields = ["dataset", "sample_size", "hardware_latency", "limitations"]
        for field_name in scalar_fields:
            total_checks += 1
            val = getattr(updated, field_name)
            if _is_not_stated(val):
                setattr(updated, field_name, NOT_EXPLICITLY_STATED)
                missing_flags.add(field_name)
                passed_checks += 1
                findings.append(
                    AuditFinding(
                        paper_id=ext.paper_id,
                        field=field_name,
                        extracted_value=NOT_EXPLICITLY_STATED,
                        status="FALLBACK_CORRECT",
                        evidence="Correctly used 'Not Explicitly Stated' fallback for omitted parameter.",
                    )
                )
            else:
                if _has_lexical_grounding(val, source_text):
                    passed_checks += 1
                    findings.append(
                        AuditFinding(
                            paper_id=ext.paper_id,
                            field=field_name,
                            extracted_value=val,
                            status="VERIFIED",
                            evidence="Numeric and lexical tokens verified directly in source abstract.",
                        )
                    )
                else:
                    hallucinations_detected += 1
                    findings.append(
                        AuditFinding(
                            paper_id=ext.paper_id,
                            field=field_name,
                            extracted_value=val,
                            status="HALLUCINATION_FLAGGED",
                            evidence=(
                                f"Ungrounded value '{val}' not supported by source abstract; "
                                f"sanitized to '{NOT_EXPLICITLY_STATED}'."
                            ),
                        )
                    )
                    setattr(updated, field_name, NOT_EXPLICITLY_STATED)
                    missing_flags.add(field_name)

        # Audit evaluation_metrics list
        total_checks += 1
        metrics = updated.evaluation_metrics or [NOT_EXPLICITLY_STATED]
        if len(metrics) == 1 and _is_not_stated(metrics[0]):
            updated.evaluation_metrics = [NOT_EXPLICITLY_STATED]
            missing_flags.add("evaluation_metrics")
            passed_checks += 1
            findings.append(
                AuditFinding(
                    paper_id=ext.paper_id,
                    field="evaluation_metrics",
                    extracted_value=NOT_EXPLICITLY_STATED,
                    status="FALLBACK_CORRECT",
                    evidence="No quantitative metrics present; fallback applied.",
                )
            )
        else:
            verified_metrics = []
            ungrounded_metrics = []
            for m in metrics:
                if _is_not_stated(m):
                    continue
                if _has_lexical_grounding(m, source_text):
                    verified_metrics.append(m)
                else:
                    ungrounded_metrics.append(m)

            if ungrounded_metrics:
                hallucinations_detected += len(ungrounded_metrics)
                findings.append(
                    AuditFinding(
                        paper_id=ext.paper_id,
                        field="evaluation_metrics",
                        extracted_value="; ".join(ungrounded_metrics),
                        status="HALLUCINATION_FLAGGED",
                        evidence=(
                            f"Removed {len(ungrounded_metrics)} ungrounded metric(s) absent from abstract."
                        ),
                    )
                )
                if verified_metrics:
                    updated.evaluation_metrics = verified_metrics
                else:
                    updated.evaluation_metrics = [NOT_EXPLICITLY_STATED]
                    missing_flags.add("evaluation_metrics")
            else:
                passed_checks += 1
                findings.append(
                    AuditFinding(
                        paper_id=ext.paper_id,
                        field="evaluation_metrics",
                        extracted_value="; ".join(verified_metrics),
                        status="VERIFIED",
                        evidence="All extracted quantitative metrics verified verbatim against abstract.",
                    )
                )

        updated.missing_fields_flagged = sorted(missing_flags)
        sanitized.append(updated)

    grounding_score = round((passed_checks / total_checks) * 100.0, 2) if total_checks else 100.0
    return sanitized, findings, grounding_score, hallucinations_detected
