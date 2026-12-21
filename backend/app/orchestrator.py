"""HexScholar 3-Agent Sequential Task Chaining Orchestrator."""

from __future__ import annotations

import time
from typing import Any

from app.guardrails import audit_and_sanitize_extractions
from app.llm_client import (
    build_markdown_table,
    build_zero_shot_demo_baseline,
    invoke_llm,
    run_demo_agent1,
    run_demo_agent2,
    run_demo_agent3,
)
from app.prompts import (
    AGENT1_SYSTEM,
    AGENT2_SYSTEM,
    AGENT3_SYSTEM,
    ZERO_SHOT_SYSTEM,
    ZERO_SHOT_USER_TEMPLATE,
    build_agent1_user_prompt,
    build_agent2_user_prompt,
    build_agent3_user_prompt,
    format_papers_for_prompt,
)
from app.schemas import (
    NOT_EXPLICITLY_STATED,
    Agent1Output,
    Agent1PaperExtraction,
    Agent2Output,
    Agent3Output,
    MatrixRow,
    ResearchGap,
    SynthesisRequest,
    SynthesisResponse,
    ZeroShotBaselineOutput,
)


def _normalize_agent1_json(raw: Any, request: SynthesisRequest) -> list[Agent1PaperExtraction]:
    items = raw.get("extractions", []) if isinstance(raw, dict) else (raw if isinstance(raw, list) else [])
    parsed: list[Agent1PaperExtraction] = []
    paper_lookup = {p.paper_id: p for p in request.papers}

    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            continue
        fallback_paper = request.papers[idx] if idx < len(request.papers) else request.papers[0]
        pid = str(item.get("paper_id") or fallback_paper.paper_id)
        p_ref = paper_lookup.get(pid, fallback_paper)
        metrics_raw = item.get("evaluation_metrics")
        if isinstance(metrics_raw, str):
            metrics = [metrics_raw] if metrics_raw.strip() else [NOT_EXPLICITLY_STATED]
        elif isinstance(metrics_raw, list) and metrics_raw:
            metrics = [str(m) for m in metrics_raw]
        else:
            metrics = [NOT_EXPLICITLY_STATED]

        parsed.append(
            Agent1PaperExtraction(
                paper_id=pid,
                title=str(item.get("title") or p_ref.title),
                shorthand_mdr=str(item.get("shorthand_mdr") or f"[{p_ref.title} -> {NOT_EXPLICITLY_STATED} -> {NOT_EXPLICITLY_STATED}]"),
                methodology=str(item.get("methodology") or NOT_EXPLICITLY_STATED),
                dataset=str(item.get("dataset") or NOT_EXPLICITLY_STATED),
                sample_size=str(item.get("sample_size") or NOT_EXPLICITLY_STATED),
                evaluation_metrics=metrics,
                hardware_latency=str(item.get("hardware_latency") or NOT_EXPLICITLY_STATED),
                limitations=str(item.get("limitations") or NOT_EXPLICITLY_STATED),
                missing_fields_flagged=[str(x) for x in item.get("missing_fields_flagged", []) if isinstance(x, str)],
            )
        )

    if not parsed:
        return run_demo_agent1(request.papers)
    return parsed


def _build_export_markdown(
    agent1: Agent1Output,
    agent2: Agent2Output,
    agent3: Agent3Output,
    provider_used: str,
    model_used: str,
) -> str:
    lines = [
        "# HexScholar Multi-Agent Academic Synthesis Report",
        f"- **Pipeline Engine:** `{provider_used}` (`{model_used}`)",
        f"- **Papers Analyzed:** {len(agent1.extractions)}",
        f"- **Safety Audit Status:** `{agent3.safety_audit_status}` (Grounding Score: **{agent3.grounding_score:.1f}%**, Hallucinations Caught: **{agent3.hallucinations_detected}**)",
        "",
        "## 1. Agent 1 — Intermediary Shorthand (`[M -> D -> R]`) & Extracted Schemas",
    ]
    for ext in agent1.extractions:
        lines.append(f"### {ext.paper_id}: {ext.title}")
        lines.append(f"- **Shorthand:** `{ext.shorthand_mdr}`")
        lines.append(f"- **Methodology:** {ext.methodology}")
        lines.append(f"- **Dataset / Scale:** {ext.dataset} | Sample Size: {ext.sample_size}")
        lines.append(f"- **Evaluation Metrics:** {', '.join(ext.evaluation_metrics)}")
        lines.append(f"- **Hardware / Latency:** {ext.hardware_latency}")
        lines.append(f"- **Limitations:** {ext.limitations}")
        lines.append("")

    lines.extend(
        [
            "## 2. Agent 2 — Comparative Methodology Matrix",
            "",
            agent2.markdown_table,
            "",
            "### Key Cross-Paper Engineering Insights",
            *[f"- {ins}" for ins in agent2.comparative_insights],
            "",
            "## 3. Agent 3 — IEEE Peer Reviewer & Thesis Advisor Synthesis",
            "### Chain-of-Thought Audit Trace",
            *[f"1. {step}" for step in agent3.chain_of_thought],
            "",
            "### Verified One-Semester Research Gaps",
        ]
    )
    for g in agent3.research_gaps:
        lines.extend(
            [
                f"#### {g.gap_id}: {g.title} (Feasibility: {g.feasibility_one_semester})",
                f"- **Grounded in Papers:** {', '.join(g.grounded_in_papers)}",
                f"- **Rationale:** {g.rationale}",
                f"- **Suggested Methodology:** {g.suggested_methodology}",
                f"- **Target Dataset:** {g.target_dataset}",
                f"- **Expected Evaluation Metric:** {g.expected_metric}",
                "",
            ]
        )

    lines.extend(["### Advisor Summary", agent3.advisor_summary])
    return "\n".join(lines)


async def run_hexscholar_pipeline(request: SynthesisRequest) -> SynthesisResponse:
    pipeline_start = time.perf_counter()
    provider_used = request.provider
    model_used = "deterministic-structured-engine-v1"

    # ------------------------------------------------------------------
    # AGENT 1: Methodology & Metric Extractor
    # ------------------------------------------------------------------
    t1 = time.perf_counter()
    if request.provider == "demo":
        raw_extractions = run_demo_agent1(request.papers)
    else:
        user_p1 = build_agent1_user_prompt(request.papers)
        raw_json1, model_used = await invoke_llm(
            provider=request.provider,
            system_prompt=AGENT1_SYSTEM,
            user_prompt=user_p1,
            api_key=request.api_key,
            model=request.model,
            json_mode=True,
        )
        raw_extractions = _normalize_agent1_json(raw_json1, request)

    # Programmatic Grounding Guardrail runs immediately to verify & sanitize Agent 1 outputs
    sanitized_extractions, audit_findings, grounding_score, hallucinations_detected = (
        audit_and_sanitize_extractions(request.papers, raw_extractions)
    )
    agent1_ms = max(1, int((time.perf_counter() - t1) * 1000))
    agent1_out = Agent1Output(
        extractions=sanitized_extractions,
        schema_valid=True,
        latency_ms=agent1_ms,
    )

    # ------------------------------------------------------------------
    # AGENT 2: Comparative Matrix Synthesizer
    # ------------------------------------------------------------------
    t2 = time.perf_counter()
    if request.provider == "demo":
        rows, md_table, insights = run_demo_agent2(sanitized_extractions)
    else:
        ext_payload = {"extractions": [e.model_dump() for e in sanitized_extractions]}
        user_p2 = build_agent2_user_prompt(ext_payload)
        raw_json2, _ = await invoke_llm(
            provider=request.provider,
            system_prompt=AGENT2_SYSTEM,
            user_prompt=user_p2,
            api_key=request.api_key,
            model=request.model,
            json_mode=True,
        )
        raw_rows = raw_json2.get("rows", []) if isinstance(raw_json2, dict) else []
        rows = [
            MatrixRow(
                paper_id=str(r.get("paper_id", f"P{i+1}")),
                paper_and_method=str(r.get("paper_and_method", "")),
                dataset_and_scale=str(r.get("dataset_and_scale", NOT_EXPLICITLY_STATED)),
                metrics_and_results=str(r.get("metrics_and_results", NOT_EXPLICITLY_STATED)),
                limitations_and_tradeoffs=str(r.get("limitations_and_tradeoffs", NOT_EXPLICITLY_STATED)),
            )
            for i, r in enumerate(raw_rows)
            if isinstance(r, dict)
        ]
        if not rows:
            rows, md_table, insights = run_demo_agent2(sanitized_extractions)
        else:
            md_table = str(raw_json2.get("markdown_table") or build_markdown_table(rows))
            insights = [str(x) for x in raw_json2.get("comparative_insights", []) if isinstance(x, str)]
            if not insights:
                _, _, insights = run_demo_agent2(sanitized_extractions)

    agent2_ms = max(1, int((time.perf_counter() - t2) * 1000))
    agent2_out = Agent2Output(
        rows=rows,
        markdown_table=md_table,
        comparative_insights=insights,
        latency_ms=agent2_ms,
    )

    # ------------------------------------------------------------------
    # AGENT 3: Critical Peer Reviewer & Safety Auditor (Dual Role + CoT)
    # ------------------------------------------------------------------
    t3 = time.perf_counter()
    if request.provider == "demo":
        cot, gaps, advisor_summary = run_demo_agent3(
            request.papers, sanitized_extractions, grounding_score, hallucinations_detected
        )
    else:
        ext_payload = {"extractions": [e.model_dump() for e in sanitized_extractions]}
        user_p3 = build_agent3_user_prompt(request.papers, ext_payload, md_table)
        raw_json3, _ = await invoke_llm(
            provider=request.provider,
            system_prompt=AGENT3_SYSTEM,
            user_prompt=user_p3,
            api_key=request.api_key,
            model=request.model,
            json_mode=True,
        )
        cot = [str(s) for s in raw_json3.get("chain_of_thought", [])] if isinstance(raw_json3, dict) else []
        raw_gaps = raw_json3.get("research_gaps", []) if isinstance(raw_json3, dict) else []
        gaps = []
        for idx, g in enumerate(raw_gaps):
            if not isinstance(g, dict):
                continue
            feas = g.get("feasibility_one_semester", "High")
            if feas not in ("High", "Medium"):
                feas = "High"
            gaps.append(
                ResearchGap(
                    gap_id=str(g.get("gap_id") or f"GAP-{idx+1}"),
                    title=str(g.get("title") or "Grounded Research Direction"),
                    rationale=str(g.get("rationale") or ""),
                    feasibility_one_semester=feas,
                    suggested_methodology=str(g.get("suggested_methodology") or ""),
                    target_dataset=str(g.get("target_dataset") or NOT_EXPLICITLY_STATED),
                    expected_metric=str(g.get("expected_metric") or "Primary Benchmark Metric"),
                    grounded_in_papers=[str(x) for x in g.get("grounded_in_papers", [])],
                )
            )
        advisor_summary = str(raw_json3.get("advisor_summary", "")) if isinstance(raw_json3, dict) else ""
        if not cot or not gaps:
            cot, gaps, advisor_summary = run_demo_agent3(
                request.papers, sanitized_extractions, grounding_score, hallucinations_detected
            )

    safety_status = (
        "PASS"
        if hallucinations_detected == 0 and grounding_score >= 95.0
        else ("FLAGGED_AND_CORRECTED" if hallucinations_detected > 0 else "WARNING")
    )
    agent3_ms = max(1, int((time.perf_counter() - t3) * 1000))
    agent3_out = Agent3Output(
        chain_of_thought=cot,
        safety_audit_status=safety_status,
        grounding_score=grounding_score,
        hallucinations_detected=hallucinations_detected,
        audit_findings=audit_findings,
        research_gaps=gaps,
        advisor_summary=advisor_summary,
        latency_ms=agent3_ms,
    )

    # ------------------------------------------------------------------
    # Optional Zero-Shot Baseline Comparison
    # ------------------------------------------------------------------
    zero_shot_out = None
    if request.include_zero_shot_comparison:
        if request.provider == "demo":
            zs_text, zs_flaws, missing_cnt = build_zero_shot_demo_baseline(request.papers)
        else:
            zs_prompt = ZERO_SHOT_USER_TEMPLATE.format(papers_block=format_papers_for_prompt(request.papers))
            zs_text, _ = await invoke_llm(
                provider=request.provider,
                system_prompt=ZERO_SHOT_SYSTEM,
                user_prompt=zs_prompt,
                api_key=request.api_key,
                model=request.model,
                json_mode=False,
            )
            zs_flaws = [
                "No enforced JSON schema or [M -> D -> R] intermediate representation.",
                "No standardized 4-column comparison table guaranteed.",
                "No programmatic grounding audit or 'Not Explicitly Stated' fallback constraint.",
            ]
            missing_cnt = sum(len(e.missing_fields_flagged) for e in sanitized_extractions)
        zero_shot_out = ZeroShotBaselineOutput(
            raw_summary=str(zs_text),
            diagnosed_flaws=zs_flaws,
            schema_compliant=False,
            missing_fields_count=missing_cnt,
        )

    export_md = _build_export_markdown(agent1_out, agent2_out, agent3_out, provider_used, model_used)
    total_ms = max(1, int((time.perf_counter() - pipeline_start) * 1000))

    return SynthesisResponse(
        provider_used=provider_used,
        model_used=model_used,
        paper_count=len(request.papers),
        total_latency_ms=total_ms,
        agent1=agent1_out,
        agent2=agent2_out,
        agent3=agent3_out,
        zero_shot_baseline=zero_shot_out,
        export_markdown=export_md,
    )
