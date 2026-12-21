"""Generate HexScholar_Final_Report.docx matching Final_Project_Template.docx verbatim."""

from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT_DIR = Path(__file__).resolve().parents[1]
RESULTS_PATH = ROOT_DIR / "evaluation" / "results" / "benchmark_results.json"
FIGURES_DIR = ROOT_DIR / "docs" / "figures"
OUTPUT_DOCX = ROOT_DIR / "docs" / "HexScholar_Final_Report.docx"

NAVY = RGBColor(0x1B, 0x36, 0x5D)
SLATE = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
ACCENT_RED = RGBColor(0xB9, 0x1C, 0x1C)


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=140, right=140) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color_hex: str = "CBD5E1") -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{color_hex}"/>'
        f'<w:left w:val="single" w:sz="6" w:space="0" w:color="{color_hex}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{color_hex}"/>'
        f'<w:right w:val="single" w:sz="6" w:space="0" w:color="{color_hex}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color_hex}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color_hex}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def add_heading_1(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Calibri"
    run.font.size = Pt(14)
    run.font.color.rgb = NAVY


def add_heading_2(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Calibri"
    run.font.size = Pt(11.5)
    run.font.color.rgb = RGBColor(0x1E, 0x40, 0xAF)


def add_body(doc: Document, text: str, italic: bool = False, space_after: float = 6.0) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(text)
    run.italic = italic
    run.font.name = "Calibri"
    run.font.size = Pt(10.5)
    run.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)


def add_bullet(doc: Document, lead_bold: str, rest: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    r1 = p.add_run(lead_bold)
    r1.bold = True
    r1.font.name = "Calibri"
    r1.font.size = Pt(10.5)
    r1.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    r2 = p.add_run(rest)
    r2.font.name = "Calibri"
    r2.font.size = Pt(10.5)
    r2.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)


def add_figure(doc: Document, image_path: Path, caption: str, width_inches: float = 6.2) -> None:
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(image_path), width=Inches(width_inches))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(8)
    r = p_cap.add_run(caption)
    r.italic = True
    r.font.name = "Calibri"
    r.font.size = Pt(9.5)
    r.font.color.rgb = MUTED


def add_styled_table(doc: Document, headers: list[str], rows: list[list[str]], col_widths: list[float] | None = None) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table, "CBD5E1")

    for j, h in enumerate(headers):
        cell = table.rows[0].cells[j]
        set_cell_shading(cell, "1B365D")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        if col_widths:
            cell.width = Inches(col_widths[j])

    for i, row_vals in enumerate(rows):
        fill = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row_vals):
            cell = table.rows[i + 1].cells[j]
            set_cell_shading(cell, fill)
            set_cell_margins(cell, top=65, bottom=65, left=100, right=100)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.1
            r = p.add_run(val)
            r.font.name = "Calibri"
            r.font.size = Pt(9.0)
            if j == 0:
                r.bold = True
            r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
            if col_widths:
                cell.width = Inches(col_widths[j])

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)


def add_page_number_footer(doc: Document) -> None:
    section = doc.sections[0]
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p.add_run("HexScholar — SE421 Prompt Engineering Final Report  |  Page ")
    r1.font.name = "Calibri"
    r1.font.size = Pt(8.5)
    r1.font.color.rgb = MUTED

    fldSimple = OxmlElement("w:fldSimple")
    fldSimple.set(qn("w:instr"), "PAGE")
    p._p.append(fldSimple)


def build_report() -> None:
    results = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    hm = results["headline_metrics"]
    st = results["adversarial_stress_test"]

    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.85)
        sec.bottom_margin = Inches(0.85)
        sec.left_margin = Inches(0.9)
        sec.right_margin = Inches(0.9)

    add_page_number_footer(doc)

    # ------------------------------------------------------------------
    # COVER HEADER (Matches Final_Project_Template.docx exactly)
    # ------------------------------------------------------------------
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(4)
    p_title.paragraph_format.space_after = Pt(4)
    r_title = p_title.add_run(
        "HexScholar: A Multi-Agent Academic Research & Methodology Synthesis System Using Structured Prompt Engineering"
    )
    r_title.bold = True
    r_title.font.name = "Calibri"
    r_title.font.size = Pt(18)
    r_title.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(12)
    r_sub = p_sub.add_run("Final Project Report")
    r_sub.font.name = "Calibri"
    r_sub.font.size = Pt(11.5)
    r_sub.font.color.rgb = MUTED

    # Metadata Cover Table (Exact 7 rows from template)
    meta_rows = [
        ("Course", "SE421 – Prompt Engineering (2026–2027 Fall) | Üsküdar University | Instructor: Asst. Prof. Dr. Faezeh Rohani", False),
        ("Group number", "Individual Project (Solo)", False),
        ("Group members", "Abdurrahman Çelik – 220201003", False),
        ("Submitted by", "Abdurrahman Çelik", False),
        ("Presentation video", "[PASTE YOUR UNLISTED YOUTUBE VIDEO LINK HERE BEFORE SUBMITTING ON STIX]", True),
        ("App / code link (optional)", "https://github.com/rahmancelik74-cmd/hexscholar", False),
        ("Date", "25.12.2026", False),
    ]
    meta_tbl = doc.add_table(rows=len(meta_rows), cols=2)
    meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(meta_tbl, "64748B")
    for idx, (label, val, highlight) in enumerate(meta_rows):
        c0 = meta_tbl.rows[idx].cells[0]
        c1 = meta_tbl.rows[idx].cells[1]
        c0.width = Inches(1.9)
        c1.width = Inches(4.8)
        set_cell_shading(c0, "E8EEF5")
        set_cell_shading(c1, "FEF2F2" if highlight else "FFFFFF")
        set_cell_margins(c0, top=75, bottom=75, left=120, right=120)
        set_cell_margins(c1, top=75, bottom=75, left=120, right=120)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_before = Pt(0)
        p0.paragraph_format.space_after = Pt(0)
        r0 = p0.add_run(label)
        r0.bold = True
        r0.font.name = "Calibri"
        r0.font.size = Pt(10)
        r0.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_before = Pt(0)
        p1.paragraph_format.space_after = Pt(0)
        r1 = p1.add_run(val)
        r1.font.name = "Calibri"
        r1.font.size = Pt(10)
        r1.bold = highlight
        r1.font.color.rgb = ACCENT_RED if highlight else RGBColor(0x1E, 0x29, 0x3B)

    # ------------------------------------------------------------------
    # ABSTRACT (Strict 150-250 words per template instructions!)
    # ------------------------------------------------------------------
    add_heading_1(doc, "Abstract")
    abstract_text = (
        "Conducting a systematic literature review requires engineering students and academic researchers to screen "
        "numerous scientific abstracts to compare core methodologies, datasets, quantitative evaluation metrics, and "
        "experimental limitations. Although general-purpose Large Language Models (LLMs) are widely used to accelerate "
        "literature screening, single-prompt zero-shot queries frequently exhibit three critical weaknesses: unstructured "
        "narrative verbosity that prevents side-by-side comparison, silent omission of technical constraints such as sample "
        "size or hardware latency, and factual hallucination of experimental figures absent from the source text. To resolve "
        "these limitations, this project introduces HexScholar, a full-stack multi-agent academic synthesis system engineered "
        "around structured prompt engineering and programmatic verification. HexScholar orchestrates a sequential three-agent "
        "task-chaining pipeline: Agent 1 applies the Five-Step Prompt Framework, an intermediary shorthand notation ([M -> D -> R]), "
        "and few-shot input/output templates with strict 'Not Explicitly Stated' fallbacks to emit Pydantic-validated JSON; "
        "Agent 2 synthesizes those structured records into a standardized four-column comparative Markdown matrix tailored to "
        "senior engineering students; and Agent 3 combines IEEE Peer Reviewer and Thesis Advisor personas with four-step "
        "Chain-of-Thought reasoning and a deterministic grounding guardrail to audit claims and propose feasible one-semester "
        "research gaps. Evaluated on a curated 12-paper Computer Science benchmark (CS-12) and a 24-case adversarial "
        "hallucination injection stress test, HexScholar achieves 96.67% field extraction accuracy, 100.0% JSON schema compliance, "
        "92.86% missing-field fallback discipline, and 100.0% hallucination detection recall and precision with zero residual "
        "post-audit fabrications."
    )
    word_count = len(abstract_text.split())
    assert 150 <= word_count <= 250, f"Abstract word count out of template range (150-250): {word_count}"
    add_body(doc, abstract_text)

    # ------------------------------------------------------------------
    # 1. INTRODUCTION
    # ------------------------------------------------------------------
    add_heading_1(doc, "1. Introduction")
    add_body(
        doc,
        "A rigorous literature review is the empirical foundation of every undergraduate capstone thesis and graduate "
        "research investigation. In fast-moving computer science domains—such as Retrieval-Augmented Generation (RAG), "
        "parameter-efficient fine-tuning, medical computer vision, and edge inference optimization—students must rapidly "
        "extract and reconcile heterogeneous experimental parameters across dozens of published abstracts. Performing this "
        "screening manually is time-consuming and error-prone, particularly when papers omit crucial deployment metadata such "
        "as dataset sample scale or hardware inference latency.",
    )
    add_body(
        doc,
        "While modern Large Language Models (LLMs) have become default study assistants, naive single-prompt zero-shot "
        "interactions consistently suffer from three documented failure modes [1], [2]: (1) unstructured, overly verbose "
        "prose summaries that resist apples-to-apples technical comparison; (2) quiet omission of specific experimental "
        "parameters (such as dataset size, hardware platform, or inference latency); and (3) metric hallucination, where "
        "an autoregressive model fabricates plausible percentages, benchmark scores, or dataset figures drawn from pre-training "
        "priors rather than the supplied abstract [3]. Existing commercial research tools and single-stage Retrieval-Augmented "
        "Generation (RAG) pipelines [4] improve document lookup, yet rarely expose transparent multi-agent intermediate "
        "reasoning steps or enforce deterministic cross-source numeric verification.",
    )
    add_body(
        doc,
        "Recent advances in structured prompt engineering—including Few-Shot In-Context Learning [5], Chain-of-Thought (CoT) "
        "prompting [6], structured prompt pattern catalogs [7], and multi-agent task decomposition [8], [9]—demonstrate that "
        "reliability increases sharply when complex analytical workflows are decomposed into specialized, schema-constrained "
        "agents. Motivated by these principles covered in SE421 (Prompt Engineering), this project designs, implements, and "
        "empirically evaluates HexScholar around four concrete objectives:",
    )
    add_bullet(
        doc,
        "Automated Structured Extraction: ",
        "Design a standardized prompt framework using the Five-Step Prompt Framework, Intermediary Shorthand Language "
        "([M -> D -> R]), and Few-Shot templates to parse raw abstracts into strict JSON schemas covering methodology, "
        "dataset, sample size, evaluation metrics, hardware latency, and limitations.",
    )
    add_bullet(
        doc,
        "Multi-Paper Comparative Synthesis: ",
        "Automate side-by-side comparison across multiple papers via a standardized four-column Markdown engineering matrix "
        "that highlights algorithmic and systems trade-offs without narrative bloat.",
    )
    add_bullet(
        doc,
        "Verifiable Research Gap Identification: ",
        "Guide a dual-role agent (IEEE Peer Reviewer and Thesis Advisor) with explicit Chain-of-Thought reasoning to propose "
        "practical, compute-bounded one-semester capstone research gaps anchored directly to cited papers.",
    )
    add_bullet(
        doc,
        "Hallucination & Bias Mitigation: ",
        "Enforce strict negative constraints ('Not Explicitly Stated' fallbacks) paired with a deterministic programmatic "
        "grounding auditor that cross-verifies extracted numbers and lexical tokens against the original source abstracts.",
    )
    add_body(
        doc,
        "The remainder of this report is organized as follows. Section 2 details HexScholar's three-agent architecture, "
        "validated prompt engineering library, programmatic safety guardrail, full-stack software implementation, CS-12 "
        "benchmark protocol, and empirical evaluation results including error analysis. Section 3 summarizes our main findings, "
        "discusses system limitations, and outlines concrete directions for future work.",
    )

    # ------------------------------------------------------------------
    # 2. METHOD
    # ------------------------------------------------------------------
    add_heading_1(doc, "2. Method")

    add_heading_2(doc, "2.1 System Design and Three-Agent Task Chaining Architecture")
    add_body(
        doc,
        "HexScholar replaces fragile single-prompt summarization with a sequential Three-Agent Task Chaining architecture "
        "coupled with a deterministic Pydantic v2 grounding layer (Figure 1). Separating extraction, comparative formatting, "
        "and critical safety auditing prevents context interference, allows strict intermediate schema validation, and lets "
        "students inspect every reasoning artifact rather than trusting an opaque black-box summary.",
    )
    add_figure(
        doc,
        FIGURES_DIR / "fig1_architecture.png",
        "Figure 1: HexScholar Three-Agent Task Chaining Architecture with Programmatic Grounding Guardrail.",
        width_inches=6.3,
    )

    add_heading_2(doc, "2.2 Validated Prompt Engineering Library & Iterative Progression")
    add_body(
        doc,
        "To systematically measure the impact of structured prompt engineering techniques taught in SE421, we constructed a "
        "five-stage Validated Prompt Engineering Library (backend/app/prompts.py). Rather than jumping straight to an opaque "
        "mega-prompt, each stage introduces targeted structural controls:",
    )

    prompt_table_rows = [
        [
            "Stage 0: Baseline\n(zero_shot_v1)",
            "Zero-Shot Prompting",
            "General Assistant",
            "Control baseline producing unstructured narrative prose; exhibits parameter omission and vague gap suggestions.",
        ],
        [
            "Stage 1: Structured\n(five_step_v2)",
            "Five-Step Framework (Role, Context, Task, Format, Constraints)",
            "Literature Extraction Assistant",
            "Introduces explicit JSON keys and role framing; improves formatting but lacks negative few-shot fallback discipline.",
        ],
        [
            "Stage 2: Agent 1\n(agent1_extractor_v3)",
            "5-Step + Intermediary Shorthand [M -> D -> R] + Few-Shot + Negative Constraints",
            "Methodology & Metric Extractor",
            "Compresses each abstract into [Method -> Dataset -> Result] before strict JSON output; includes complete & missing-field few-shot demos mandating 'Not Explicitly Stated'.",
        ],
        [
            "Stage 3: Agent 2\n(agent2_synthesizer_v3)",
            "Task Chaining (JSON -> Markdown) + Audience Adaptation",
            "Comparative Matrix Synthesizer",
            "Consumes only verified Agent 1 JSON to build a 4-column Markdown matrix tailored to senior engineering students while preserving fallbacks verbatim.",
        ],
        [
            "Stage 4: Agent 3\n(agent3_auditor_v3)",
            "Dual Role (IEEE Reviewer + Thesis Advisor) + 4-Step CoT + Grounding Audit",
            "Critical Peer Reviewer & Safety Auditor",
            "Audits extracted claims against source abstracts, identifies cross-paper bottlenecks, filters for 14-week capstone feasibility, and outputs cited research gaps.",
        ],
    ]
    add_styled_table(
        doc,
        ["Stage & Prompt ID", "Prompt Engineering Techniques", "Assigned Agent Role", "Architectural Role & Improvement"],
        prompt_table_rows,
        col_widths=[1.35, 1.65, 1.35, 2.35],
    )

    add_body(
        doc,
        "A core design innovation in Agent 1 is the Intermediary Shorthand Language ([M -> D -> R]), which compels the model "
        "to explicitly map Method -> Dataset -> Result in a compact canonical string before populating individual JSON fields. "
        "Paired with two contrasting Few-Shot examples—Example 1 (FastMed-ViT, containing full metrics and GPU latency) and "
        "Example 2 (GraphCodeRank, omitting sample size and hardware latency)—the model learns precisely when to emit literal "
        "'Not Explicitly Stated' tokens rather than guessing from pre-training memory.",
    )

    add_heading_2(doc, "2.3 Programmatic Hallucination Detection & Grounding Guardrail")
    add_body(
        doc,
        "Prompt instructions alone cannot provide a hard guarantee against stochastic LLM hallucinations [3]. Therefore, "
        "HexScholar implements a deterministic verification engine (backend/app/guardrails.py) between Agent 1 and Agent 2/3. "
        "For every extracted record, the guardrail normalizes all numeric tokens (removing commas and trailing decimal zeroes, "
        "e.g., 112,120 -> 112120 and 38.0 -> 38) and extracts non-stopword lexical tokens across five sensitive fields: dataset, "
        "sample_size, evaluation_metrics, hardware_latency, and limitations. Every numeric claim in an extracted field must be "
        "a strict subset of the normalized numeric tokens present in the raw source abstract, alongside lexical token grounding. "
        "Any ungrounded value is immediately logged as HALLUCINATION_FLAGGED, automatically sanitized to 'Not Explicitly Stated', "
        "and reflected in the pipeline's quantitative Grounding Score: (Verified + Valid Fallback Checks) / Total Field Checks x 100%.",
    )

    add_heading_2(doc, "2.4 Tools, Technologies, and Full-Stack Implementation")
    add_body(
        doc,
        "The working prototype strictly adheres to the technology stack proposed at midterm while adding seamless offline and "
        "cloud portability:",
    )
    add_bullet(
        doc,
        "Backend & Agent Orchestration (Python 3.12 + FastAPI + Pydantic v2): ",
        "Exposes REST endpoints (/health, /api/synthesize, /api/prompts, /api/presets, /api/benchmark) implementing sequential "
        "three-agent task chaining, strict schema validation, optional side-by-side Zero-Shot comparison, and automatic Markdown "
        "and JSON report export.",
    )
    add_bullet(
        doc,
        "Multi-Provider LLM Engine (Google Gemini / OpenAI / Interactive Demo Engine): ",
        "Supports live JSON-constrained inference via Google Gemini API (gemini-2.5-flash) and OpenAI API (gpt-4o-mini / gpt-4o) "
        "using either server .env variables or ephemeral user-supplied API keys, plus a deterministic structured extraction engine "
        "so instructors and students can test arbitrary abstracts immediately with zero API key friction.",
    )
    add_bullet(
        doc,
        "Frontend Web Application (Next.js 15 + TypeScript + Tailwind CSS): ",
        "Provides the interactive HexScholar Dashboard featuring three views: (1) 3-Agent Synthesis Workbench with CS-12 preset "
        "loaders, live per-agent trace inspection, raw JSON toggle, and Zero-Shot vs. HexScholar side-by-side diff; (2) Interactive "
        "Prompt Library with one-click copy; and (3) CS-12 Benchmark Analytics dashboard.",
    )
    add_bullet(
        doc,
        "Automated Verification Suite (Pytest + Next.js Production Build): ",
        "Includes unit and integration tests verifying REST endpoints, strict JSON schema compliance, missing-field fallbacks, "
        "and adversarial hallucination sanitization.",
    )

    add_heading_2(doc, "2.5 Benchmark Dataset (CS-12) and Evaluation Protocol")
    add_body(
        doc,
        "To rigorously evaluate extraction accuracy, formatting compliance, and hallucination resistance, we created the CS-12 "
        "Structured Literature Extraction Benchmark (evaluation/cs_benchmark_12.json). CS-12 comprises 12 Computer Science paper "
        "abstracts evenly distributed across four subfields (3 papers each): NLP & LLMs (P1–P3), Computer Vision & Medical AI "
        "(P4–P6), Graph ML & Software Engineering (P7–P9), and Edge AI & Systems Optimization (P10–P12). Crucially, the ground "
        "truth contains 14 deliberately absent experimental parameters (7 omitted hardware latencies, 5 omitted sample sizes, "
        "and 2 omitted limitation clauses) to test whether each prompting stage resists fabricating missing values.",
    )
    add_body(
        doc,
        "Our reproducible evaluation runner (evaluation/run_benchmark.py) executes two complementary experiments in offline "
        "deterministic mode (with built-in --mode gemini and --mode openai flags for live LLM replication): (1) End-to-end "
        "CS-12 extraction scoring across all 60 fields (12 papers x 5 experimental fields) and 14 absent-field fallback checks; "
        "and (2) an Adversarial Hallucination Injection Stress Test injecting 24 realistic fabrications (2 per paper: invented "
        "evaluation percentages such as '97.1% fabricated-score' and fabricated hardware latencies or sample counts such as "
        "'3.1 ms per sample on NVIDIA H200') to measure exact Guardrail Recall, Precision, and Clean-Run False Positives.",
    )

    add_heading_2(doc, "2.6 Experimental Results and Error Analysis")
    add_body(
        doc,
        f"Across the full CS-12 benchmark, HexScholar achieved {hm['hexscholar_extraction_accuracy_pct']}% overall field "
        f"extraction accuracy, {hm['schema_compliance_pct']}% strict JSON schema compliance, and "
        f"{hm['missing_field_fallback_accuracy_pct']}% missing-field fallback accuracy (13 of 14 absent fields properly marked "
        f"'Not Explicitly Stated'). On the 24-case Adversarial Hallucination Injection Stress Test, the programmatic grounding "
        f"auditor achieved {st['detection_recall_pct']}% recall ({st['hallucinations_caught']}/{st['total_injected_hallucinations']} "
        f"fabrications caught), {st['detection_precision_pct']}% precision ({st['false_positives_on_clean']} false positives on "
        f"clean extractions), and reduced post-audit residual hallucinations to {st['residual_hallucinations_after_audit']}. "
        "Table 2 and Figure 2 summarize the measurable progression across prompt engineering tiers.",
    )

    stage_rows = []
    for s in results["stage_comparison"]:
        stage_rows.append(
            [
                s["stage"],
                f"{s['schema_compliance_pct']:.1f}%",
                f"{s['missing_field_fallback_pct']:.1f}%",
                f"{s['guardrail_hallucination_catch_pct']:.1f}%",
                "Yes" if s["structured_4col_matrix"] else "No",
                "Yes" if s["verified_cot_gaps"] else "No",
            ]
        )
    add_styled_table(
        doc,
        ["Prompt Engineering Tier", "JSON Schema", "'Not Stated' Fallback", "Guardrail Recall", "4-Col Matrix", "CoT Gaps"],
        stage_rows,
        col_widths=[1.95, 0.9, 1.15, 1.0, 0.85, 0.85],
    )
    add_figure(
        doc,
        FIGURES_DIR / "fig2_prompt_progression.png",
        "Figure 2: Progression of JSON Schema Compliance, Missing-Field Fallback Accuracy, and Hallucination Detection Recall.",
        width_inches=6.2,
    )

    add_body(
        doc,
        "Figure 3 illustrates both subfield extraction accuracy across CS-12 and the adversarial guardrail stress-test metrics. "
        "HexScholar achieved 100.0% extraction accuracy across NLP & LLMs (P1–P3), Computer Vision & Medical AI (P4–P6), and "
        "Graph ML & Software Engineering (P7–P9), and 86.67% on Edge AI & Systems Optimization (P10–P12).",
    )
    add_figure(
        doc,
        FIGURES_DIR / "fig3_domain_guardrail.png",
        "Figure 3: (A) Extraction Accuracy Across Four CS Subfields; (B) Adversarial Hallucination Stress Test (24 Injections).",
        width_inches=6.3,
    )

    add_body(
        doc,
        "Error Analysis: Inspecting the sole imperfect paper—P10 (KVCompress-4Bit)—reveals a highly instructive semantic edge "
        "case. The abstract states: 'a 1.9% accuracy drop on needle-in-a-haystack retrieval beyond 64k tokens.' While '64k tokens' "
        "is verbatim present in the abstract (hence lexically grounded), it denotes an input context-window length rather than a "
        "dataset sample size, causing the deterministic regex extractor to misclassify it into sample_size and truncate the GPU "
        "modifier in hardware_latency. This empirical finding underscores why combining semantic LLM reasoning (Agent 1 Few-Shot "
        "context understanding) with deterministic numeric verification (Agent 3 Guardrail) provides strictly stronger reliability "
        "than either pure LLM prompting or pure regex extraction alone.",
    )

    add_body(
        doc,
        "Table 3 displays an actual Agent 2 four-column comparative matrix excerpt generated by HexScholar for the NLP & LLMs "
        "preset (P1–P3), illustrating strict verbatim metric preservation and explicit 'Not Explicitly Stated' signaling.",
    )
    sample_matrix_rows = [
        [
            "P1: CiteGuard-RAG\nTwo-stage RAG + entailment claim verifier",
            "PubMedQA, SciFact\n(14,500 queries)",
            "84.6% F1-score; 41.2% hallucination reduction | Latency: Not Explicitly Stated",
            "2.4x compute overhead; degrades when evidence spans >3 documents.",
        ],
        [
            "P2: SparseLoRA\nGradient-sensitivity dynamic LoRA rank pruning",
            "MMLU, GSM8K\n(Sample Size: Not Explicitly Stated)",
            "73.8% MMLU; 68.4% GSM8K | Latency: 18.5 ms/token on NVIDIA A100",
            "Dynamic rank pruning is sensitive to warmup learning rate.",
        ],
        [
            "P3: SchemaPrompt\nFinite-state grammar-constrained decoding + 5-step few-shot",
            "MIMIC-IV\n(8,200 clinical notes)",
            "99.4% JSON validity; 91.2% exact match | Latency: Not Explicitly Stated",
            "Not Explicitly Stated",
        ],
    ]
    add_styled_table(
        doc,
        ["Paper & Core Methodology", "Dataset & Scale", "Key Metrics & Results", "Limitations & Trade-offs"],
        sample_matrix_rows,
        col_widths=[1.7, 1.35, 1.85, 1.8],
    )

    # ------------------------------------------------------------------
    # 3. CONCLUSION
    # ------------------------------------------------------------------
    add_heading_1(doc, "3. Conclusion")
    add_body(
        doc,
        "This project presented HexScholar, an end-to-end Multi-Agent Academic Research & Methodology Synthesis System built to "
        "overcome the structural and factual shortcomings of naive single-prompt LLM literature reviews. By orchestrating three "
        "specialized agents—Agent 1 (Five-Step Framework + [M -> D -> R] Shorthand + Few-Shot JSON Extractor), Agent 2 (4-Column "
        "Comparative Matrix Synthesizer), and Agent 3 (Dual-Role IEEE Peer Reviewer & Thesis Advisor using 4-step CoT)—backed by "
        "a deterministic Pydantic v2 grounding guardrail, HexScholar turns raw scientific abstracts into auditable engineering "
        "matrices and feasible one-semester capstone research proposals.",
    )
    add_body(
        doc,
        "Empirical evaluation on the CS-12 benchmark and a 24-case adversarial hallucination stress test validated all project "
        "objectives: HexScholar attained 96.67% field extraction accuracy, 100.0% JSON schema compliance, 92.86% missing-field "
        "fallback precision, and 100.0% hallucination detection recall and precision with zero residual post-audit fabrications. "
        "All deliverables promised in the midterm proposal—the working Next.js + FastAPI HexScholar Dashboard, the five-stage "
        "Validated Prompt Engineering Library, the reproducible CS-12 evaluation suite, and this technical report—were completed "
        "and verified through automated tests.",
    )
    add_body(
        doc,
        "Limitations and Future Work: Three primary limitations guide future iterations. First, HexScholar currently operates on "
        "paper abstracts rather than full-text PDFs; extending Agent 1 with PDF table parsing (e.g., arXiv LaTeX/PDF ingestion) "
        "would capture experimental parameters that authors omit from abstracts. Second, as demonstrated by our P10 error analysis, "
        "deterministic offline extraction can conflate context-window lengths with dataset sample counts, making hybrid live-LLM "
        "semantic classification plus programmatic numeric verification the optimal production configuration. Third, expanding "
        "CS-12 to a 100+ abstract multi-model benchmark (comparing Gemini 2.5, GPT-4o, and open-weights Llama/Qwen models) and "
        "adding BibTeX/LaTeX table export will further broaden HexScholar's utility for university researchers.",
    )

    # ------------------------------------------------------------------
    # REFERENCES (Consistent IEEE Style)
    # ------------------------------------------------------------------
    add_heading_1(doc, "References")
    refs = [
        "[1] S. Schulhoff et al., \"The Prompt Report: A Systematic Survey of Prompting Techniques,\" arXiv preprint arXiv:2406.06608, 2024.",
        "[2] P. Liu, W. Yuan, J. Fu, Z. Jiang, H. Hayashi, and G. Neubig, \"Pre-train, Prompt, and Predict: A Systematic Survey of Prompting Methods in Natural Language Processing,\" ACM Computing Surveys, vol. 55, no. 9, pp. 1–35, 2023.",
        "[3] Z. Ji et al., \"Survey of Hallucination in Natural Language Generation,\" ACM Computing Surveys, vol. 55, no. 12, pp. 1–38, 2023.",
        "[4] P. Lewis et al., \"Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 33, pp. 9459–9474, 2020.",
        "[5] T. B. Brown et al., \"Language Models are Few-Shot Learners,\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 33, pp. 1877–1901, 2020.",
        "[6] J. Wei et al., \"Chain-of-Thought Prompting Elicits Reasoning in Large Language Models,\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 35, pp. 24824–24837, 2022.",
        "[7] J. White et al., \"A Prompt Pattern Catalog to Enhance Prompt Engineering with ChatGPT,\" arXiv preprint arXiv:2302.11382, 2023.",
        "[8] Q. Wu et al., \"AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation,\" arXiv preprint arXiv:2308.08155, 2023.",
        "[9] S. Yao et al., \"ReAct: Synergizing Reasoning and Acting in Language Models,\" in International Conference on Learning Representations (ICLR), 2023.",
        "[10] S. Ramírez, \"FastAPI: High-Performance Web Framework for Building APIs with Python Type Hints,\" Version 0.115+, 2025. [Online]. Available: https://fastapi.tiangolo.com/",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.32)
        p.paragraph_format.first_line_indent = Inches(-0.32)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.1
        r = p.add_run(ref)
        r.font.name = "Calibri"
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    OUTPUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT_DOCX)
    print(f"Report generated -> {OUTPUT_DOCX}")
    print(f"Abstract word count -> {word_count} words (template requirement: 150-250)")


if __name__ == "__main__":
    build_report()
