"""Generate revised HexScholar_Final_Report.docx matching Final_Project_Template.docx
and incorporating all 10 peer-review improvements:
  1. Explicit disclosure of offline deterministic evaluation mode vs. live LLM CLI hooks.
  2. Full Prompt Library Appendix (Appendix A: Agent 1, Agent 2, Agent 3 verbatim prompts + 4 CoT steps)
     plus prompt iteration / failed-attempt discussion.
  3. Honest guardrail blind-spot analysis (P10 in-text slot confusion, easy out-of-text stress test,
     'Not Explicitly Stated' vs. sanitized label collision).
  4. Restrained, precise scientific tone (removed untested superlatives, consistent solo voice).
  5. Explicit CS-12 synthetic provenance, 5 evaluated fields (12x5=60), token-overlap scoring rule,
     explicit link of missed fallback (13/14) to P10, Threats to Validity, and Ethical Use.
  6. Unified guardrail naming ('Pydantic v2 schema validation + custom grounding checker') & placement.
  7. Concrete Agent 3 research-gap output + 3-criterion self-evaluation rubric + Figure 4 UI screenshots.
  8. Proper numbered Table 1-4 captions, N/A in Figure 2, clean percentage-only Figure 3B.
  9. Expanded & verified IEEE References [1]-[16] (all cited in-text, including SelfCheckGPT, FActScore, RAGAS).
 10. Crisp, readable 190-215 word Abstract strictly within template's 150-250 word range.
"""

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
BLUE_H2 = RGBColor(0x1E, 0x40, 0xAF)
BODY_COLOR = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x64, 0x74, 0x8B)
CODE_BG = "F1F5F9"


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=75, bottom=75, left=130, right=130) -> None:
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
    run.font.color.rgb = BLUE_H2


def add_body(doc: Document, text: str, italic: bool = False, space_after: float = 5.5) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(text)
    run.italic = italic
    run.font.name = "Calibri"
    run.font.size = Pt(10.5)
    run.font.color.rgb = BODY_COLOR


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
    r2.font.color.rgb = BODY_COLOR


def add_table_caption(doc: Document, caption: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(caption)
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(9.5)
    r.font.color.rgb = NAVY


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


def add_dual_figure(doc: Document, img1: Path, img2: Path, caption: str) -> None:
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, img in enumerate((img1, img2)):
        cell = tbl.rows[0].cells[j]
        cell.width = Inches(3.3)
        set_cell_margins(cell, top=30, bottom=30, left=45, right=45)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.add_run().add_picture(str(img), width=Inches(3.15))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(3)
    p_cap.paragraph_format.space_after = Pt(8)
    r = p_cap.add_run(caption)
    r.italic = True
    r.font.name = "Calibri"
    r.font.size = Pt(9.5)
    r.font.color.rgb = MUTED


def add_styled_table(
    doc: Document,
    caption: str,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float] | None = None,
) -> None:
    add_table_caption(doc, caption)
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table, "CBD5E1")

    for j, h in enumerate(headers):
        cell = table.rows[0].cells[j]
        set_cell_shading(cell, "1B365D")
        set_cell_margins(cell, top=75, bottom=75, left=95, right=95)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(9.2)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        if col_widths:
            cell.width = Inches(col_widths[j])

    for i, row_vals in enumerate(rows):
        fill = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row_vals):
            cell = table.rows[i + 1].cells[j]
            set_cell_shading(cell, fill)
            set_cell_margins(cell, top=60, bottom=60, left=95, right=95)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.1
            r = p.add_run(val)
            r.font.name = "Calibri"
            r.font.size = Pt(8.8)
            if j == 0:
                r.bold = True
            r.font.color.rgb = BODY_COLOR
            if col_widths:
                cell.width = Inches(col_widths[j])

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)


def add_code_box(doc: Document, title: str, code_text: str) -> None:
    add_table_caption(doc, title)
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, "CBD5E1")
    cell = tbl.rows[0].cells[0]
    cell.width = Inches(6.7)
    set_cell_shading(cell, CODE_BG)
    set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.08
    r = p.add_run(code_text.strip())
    r.font.name = "Consolas"
    r.font.size = Pt(8.2)
    r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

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
        sec.top_margin = Inches(0.82)
        sec.bottom_margin = Inches(0.82)
        sec.left_margin = Inches(0.88)
        sec.right_margin = Inches(0.88)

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
    r_title.font.size = Pt(17.5)
    r_title.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(11)
    r_sub = p_sub.add_run("Final Project Report")
    r_sub.font.name = "Calibri"
    r_sub.font.size = Pt(11.5)
    r_sub.font.color.rgb = MUTED

    meta_rows = [
        ("Course", "SE421 – Prompt Engineering (2026–2027 Fall) | Üsküdar University | Instructor: Asst. Prof. Dr. Faezeh Rohani"),
        ("Group number", "Individual Project (Solo)"),
        ("Group members", "Abdurrahman Çelik – 220201003"),
        ("Submitted by", "Abdurrahman Çelik"),
        ("Presentation video", "https://youtu.be/VIeiL_isrJs"),
        ("App / code link (optional)", "https://github.com/rahmancelik74-cmd/hexscholar"),
        ("Date", "25.12.2026"),
    ]
    meta_tbl = doc.add_table(rows=len(meta_rows), cols=2)
    meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(meta_tbl, "64748B")
    for idx, (label, val) in enumerate(meta_rows):
        c0 = meta_tbl.rows[idx].cells[0]
        c1 = meta_tbl.rows[idx].cells[1]
        c0.width = Inches(1.9)
        c1.width = Inches(4.8)
        set_cell_shading(c0, "E8EEF5")
        set_cell_shading(c1, "FFFFFF")
        set_cell_margins(c0, top=70, bottom=70, left=115, right=115)
        set_cell_margins(c1, top=70, bottom=70, left=115, right=115)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_before = Pt(0)
        p0.paragraph_format.space_after = Pt(0)
        r0 = p0.add_run(label)
        r0.bold = True
        r0.font.name = "Calibri"
        r0.font.size = Pt(9.8)
        r0.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_before = Pt(0)
        p1.paragraph_format.space_after = Pt(0)
        r1 = p1.add_run(val)
        r1.font.name = "Calibri"
        r1.font.size = Pt(9.8)
        r1.font.color.rgb = BODY_COLOR

    # ------------------------------------------------------------------
    # ABSTRACT (Clean, readable sentences; strictly 150-250 words!)
    # ------------------------------------------------------------------
    add_heading_1(doc, "Abstract")
    abstract_text = (
        "Engineering students conducting literature reviews must screen numerous scientific abstracts to compare "
        "methodologies, datasets, quantitative metrics, and limitations. Using a general-purpose Large Language Model "
        "(LLM) with a single zero-shot prompt often produces three recurring failures: unstructured narrative summaries, "
        "silent omission of parameters such as sample size or hardware latency, and fabrication of metrics absent from "
        "the source text. To address these issues, I designed and built HexScholar, a full-stack multi-agent academic "
        "synthesis prototype grounded in structured prompt engineering. HexScholar chains three specialized agents: "
        "Agent 1 extracts strict JSON records using the Five-Step Prompt Framework, an intermediary shorthand notation "
        "([M -> D -> R]), and few-shot examples with literal 'Not Explicitly Stated' fallbacks. Immediately after "
        "Agent 1, Pydantic v2 schema validation and a custom deterministic grounding checker verify extracted numbers "
        "against the raw abstracts and sanitize ungrounded claims. Agent 2 formats the verified JSON into a four-column "
        "Markdown comparison matrix, while Agent 3 combines IEEE Peer Reviewer and Thesis Advisor roles with four-step "
        "Chain-of-Thought reasoning to surface the audit trail and propose one-semester capstone research gaps. "
        "Evaluated in offline deterministic mode on a synthetic 12-abstract benchmark (CS-12) and a 24-injection stress "
        "test, HexScholar achieved 96.67% field extraction accuracy, 100.0% JSON schema compliance, 92.86% missing-field "
        "fallback accuracy, and 100.0% recall on out-of-text numeric injections with 0/60 clean-run false positives."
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
        "A structured literature review is an essential starting point for undergraduate capstone projects and graduate "
        "research. In rapidly evolving computer science subfields—such as Retrieval-Augmented Generation (RAG), "
        "parameter-efficient fine-tuning, medical computer vision, and edge inference—students must extract and compare "
        "heterogeneous experimental details across many published abstracts. Manual screening is slow and prone to "
        "oversight, especially when abstracts omit deployment metadata such as dataset scale or inference latency.",
    )
    add_body(
        doc,
        "Although students frequently rely on Large Language Models (LLMs) to accelerate reading, naive single-prompt "
        "zero-shot queries exhibit three well-documented weaknesses [1], [2]: (1) verbose prose summaries that resist "
        "side-by-side technical comparison; (2) quiet omission of technical constraints such as sample size, hardware, "
        "or latency; and (3) factual hallucination, where autoregressive models emit plausible numbers recalled from "
        "pre-training priors rather than the supplied text [3]. Related factual verification methods—including "
        "Retrieval-Augmented Generation [4], SelfCheckGPT [11], FActScore [12], and RAGAS [13]—typically rely on "
        "multi-sample LLM self-consistency or auxiliary LLM judges, which add inference cost and remain stochastic. "
        "HexScholar complements these approaches by combining structured prompt templates with a lightweight, "
        "deterministic post-extraction numeric and lexical checker.",
    )
    add_body(
        doc,
        "Prior work on Few-Shot In-Context Learning [5], Chain-of-Thought (CoT) prompting [6], prompt pattern catalogs "
        "[7], single-agent reasoning-and-acting loops (ReAct) [9], and multi-agent task decomposition (AutoGen) [8] "
        "shows that decomposing complex analytical workflows into schema-constrained stages improves output structure "
        "and auditability. Guided by the prompt engineering principles taught in SE421 [14], this project pursues four "
        "objectives:",
    )
    add_bullet(
        doc,
        "Automated Structured Extraction: ",
        "Design a prompt library combining the Five-Step Prompt Framework, Intermediary Shorthand Language "
        "([M -> D -> R]), and Few-Shot templates to extract six fields (methodology, dataset, sample size, evaluation "
        "metrics, hardware latency, and limitations) into validated JSON.",
    )
    add_bullet(
        doc,
        "Multi-Paper Comparative Synthesis: ",
        "Generate standardized four-column Markdown tables tailored to senior undergraduate engineering students so "
        "algorithmic and systems trade-offs can be compared side-by-side.",
    )
    add_bullet(
        doc,
        "Verifiable Research Gap Identification: ",
        "Use dual role assignment (IEEE Peer Reviewer and Thesis Advisor) with four-step CoT reasoning to suggest "
        "feasible one-semester (14-week) capstone research gaps citing specific input papers.",
    )
    add_bullet(
        doc,
        "Hallucination Mitigation & Auditability: ",
        "Enforce literal 'Not Explicitly Stated' fallbacks in prompts paired with a custom deterministic grounding "
        "checker that verifies extracted numbers and tokens against raw source abstracts.",
    )
    add_body(
        doc,
        "The remainder of this report is organized as follows. Section 2 details the three-agent architecture, prompt "
        "library progression and failed early iterations, the custom grounding checker, full-stack implementation, "
        "synthetic CS-12 benchmark design, empirical results, error analysis, threats to validity, and ethical "
        "considerations. Section 3 summarizes achievements, limitations, and future work, followed by References and "
        "Appendix A containing the complete prompt templates.",
    )

    # ------------------------------------------------------------------
    # 2. METHOD
    # ------------------------------------------------------------------
    add_heading_1(doc, "2. Method")

    add_heading_2(doc, "2.1 System Design and Three-Agent Task Chaining Architecture")
    add_body(
        doc,
        "HexScholar decomposes literature synthesis into a sequential three-agent task-chaining pipeline coupled with "
        "Pydantic v2 schema validation [15] and a custom deterministic grounding checker (backend/app/guardrails.py), "
        "illustrated in Figure 1. Rather than conflating extraction, formatting, and critical review inside one prompt, "
        "each stage consumes the validated output of the previous stage. Crucially, schema validation and grounding "
        "verification execute immediately after Agent 1 (prior to Agent 2): sanitized JSON flows forward to Agent 2, "
        "while the per-field audit trail and Grounding Score are surfaced inside Agent 3's final review.",
    )
    add_figure(
        doc,
        FIGURES_DIR / "fig1_architecture.png",
        "Figure 1: HexScholar Three-Agent Task Chaining Architecture with Post-Agent-1 Schema Validation and Custom Grounding Checker.",
        width_inches=6.3,
    )

    add_heading_2(doc, "2.2 Validated Prompt Library, CoT Design, and Iterative Refinement")
    add_body(
        doc,
        "To document how SE421 prompt techniques [14] structure each responsibility, I built a five-stage Prompt "
        "Engineering Library (backend/app/prompts.py), summarized in Table 1. Full verbatim system prompts for Agents "
        "1, 2, and 3 are provided in Appendix A.",
    )

    prompt_table_rows = [
        [
            "Stage 0: Baseline\n(zero_shot_v1)",
            "Zero-Shot Prompting",
            "General Assistant",
            "Control baseline returning unstructured prose without schema or missing-field rules.",
        ],
        [
            "Stage 1: Structured\n(five_step_v2)",
            "Five-Step Framework (Role, Context, Task, Format, Constraints) [14]",
            "Literature Extraction Assistant",
            "Introduces explicit JSON keys and role framing, but lacks negative few-shot fallback demonstrations.",
        ],
        [
            "Stage 2: Agent 1\n(agent1_extractor_v3)",
            "5-Step + Intermediary Shorthand [M -> D -> R] + Few-Shot + Negative Constraints",
            "Methodology & Metric Extractor",
            "Forces [Method -> Dataset -> Result] compression before JSON emission; two few-shot demos enforce 'Not Explicitly Stated'.",
        ],
        [
            "Stage 3: Agent 2\n(agent2_synthesizer_v3)",
            "Task Chaining (JSON -> Markdown) + Audience Adaptation",
            "Comparative Matrix Synthesizer",
            "Consumes only sanitized Agent 1 JSON to generate a 4-column engineering matrix while preserving fallbacks verbatim.",
        ],
        [
            "Stage 4: Agent 3\n(agent3_auditor_v3)",
            "Dual Role (IEEE Reviewer + Thesis Advisor) + 4-Step CoT",
            "Critical Peer Reviewer & Safety Auditor",
            "Reviews raw abstracts, Agent 1 JSON, and Agent 2 matrix using 4 explicit CoT steps to propose cited 14-week capstone gaps.",
        ],
    ]
    add_styled_table(
        doc,
        "Table 1: Five-Stage Validated Prompt Engineering Library Implemented in backend/app/prompts.py.",
        ["Stage & Prompt ID", "Prompt Engineering Techniques", "Assigned Agent Role", "Architectural Purpose"],
        prompt_table_rows,
        col_widths=[1.35, 1.7, 1.35, 2.3],
    )

    add_body(
        doc,
        "Agent 3's Four-Step Chain-of-Thought (CoT) Protocol: Unlike open-ended review prompts, Agent 3 is instructed "
        "to emit four explicit reasoning steps in sequence: (1) Source-Grounding Audit — cross-verify numbers, datasets, "
        "and latencies against raw source abstracts alongside the checker's audit log; (2) Cross-Paper Bottleneck "
        "Analysis — detect shared experimental blind spots such as omitted latency or small sample scale; (3) "
        "One-Semester Feasibility Filter — discard compute-heavy pretraining ideas unsuitable for a 14-week capstone "
        "budget; and (4) Verifiable Gap Formulation — synthesize 2–3 concrete research gap proposals citing exact input "
        "Paper IDs.",
    )
    add_body(
        doc,
        "Iterative Refinement & Observed Failure Modes: Early prompt iterations revealed two concrete failure patterns "
        "that shaped the final library. First, Stage 0 zero-shot prompts consistently produced multi-paragraph summaries "
        "that dropped hardware latency and returned generic future-work suggestions ('train on larger datasets'). "
        "Second, Stage 1 Five-Step JSON prompts improved key structure, but when an abstract omitted sample size or "
        "latency, unstructured JSON instructions allowed inconsistent missing-value tokens (e.g., null, 'N/A', 'None', "
        "or inferred estimates). Adding Few-Shot Example 2 (GraphCodeRank) in Stage 2—explicitly pairing an abstract "
        "missing sample_size, hardware_latency, and limitations with literal 'Not Explicitly Stated' outputs—resolved "
        "this formatting ambiguity.",
    )

    add_heading_2(doc, "2.3 Custom Deterministic Grounding Checker (guardrails.py)")
    add_body(
        doc,
        "Because prompt instructions alone cannot guarantee zero fabrication in stochastic LLMs [3], HexScholar runs "
        "Pydantic v2 schema validation [15] followed by a custom deterministic grounding checker (backend/app/guardrails.py) "
        "immediately after Agent 1. While Pydantic validates field types and required keys, grounding verification is "
        "performed entirely by custom Python logic across five factual fields prone to fabrication: dataset, sample_size, "
        "evaluation_metrics, hardware_latency, and limitations (excluding free-text methodology paraphrases).",
    )
    add_body(
        doc,
        "For each checked field, the checker normalizes numeric tokens (stripping commas and trailing decimal zeroes, "
        "e.g., 112,120 -> 112120 and 38.0 -> 38) and extracts non-stopword lexical tokens. Every numeric token emitted "
        "in a field must be a strict subset of the normalized numbers present in the corresponding raw abstract, paired "
        "with at least one grounded lexical token. Ungrounded values are logged as HALLUCINATION_FLAGGED and sanitized "
        "to 'Not Explicitly Stated'. The Grounding Score is computed as (Verified Checks + Valid Fallback Checks) / "
        "Total Field Checks x 100%.",
    )

    add_heading_2(doc, "2.4 Full-Stack Software Implementation and Testing")
    add_body(
        doc,
        "The working prototype implements the planned full-stack architecture using open-source frameworks and supports "
        "batches of 1 to 15 paper abstracts per synthesis request (enforced via Pydantic Field constraints in schemas.py):",
    )
    add_bullet(
        doc,
        "Backend Orchestrator (Python 3.12 + FastAPI [10] + Pydantic v2 [15]): ",
        "Exposes REST endpoints (/health, /api/synthesize, /api/prompts, /api/presets, /api/benchmark) implementing "
        "sequential 3-agent chaining, post-Agent-1 grounding checks, optional Zero-Shot comparison, and Markdown/JSON export.",
    )
    add_bullet(
        doc,
        "Multi-Provider Execution Engine: ",
        "Supports live JSON-mode inference via Google Gemini API (gemini-2.5-flash, temperature=0.1) and OpenAI API "
        "(gpt-4o-mini / gpt-4o, temperature=0.1) [16], alongside an offline deterministic rule-based extraction engine "
        "('demo' mode) so instructors can inspect every pipeline stage without configuring paid API keys.",
    )
    add_bullet(
        doc,
        "Frontend Web Application (Next.js 15 + TypeScript + Tailwind CSS [16]): ",
        "Provides the HexScholar Dashboard with three views—3-Agent Workbench, Prompt Library, and CS-12 Evaluation—"
        "illustrated in Figure 4.",
    )
    add_bullet(
        doc,
        "Automated Tests & Build Checks: ",
        "The backend includes 3 automated pytest tests (backend/tests/test_pipeline.py) verifying: (1) /health and "
        "/api/prompts endpoints, (2) end-to-end 3-agent demo execution and missing-field fallbacks on a 2-paper sample, "
        "and (3) detection and sanitization of 3 injected hallucinations (fabricated sample size, metric, and latency). "
        "Separately, frontend TypeScript type-checking and Next.js production compilation (next build) verify build "
        "integrity (0 compilation errors), alongside manual end-to-end browser verification on localhost:3000.",
    )
    add_dual_figure(
        doc,
        FIGURES_DIR / "ui_agent1.png",
        FIGURES_DIR / "ui_agent3.png",
        "Figure 4: Live HexScholar Dashboard (Next.js 15) — Left: Agent 1 [M -> D -> R] Shorthand & Amber Fallback Badges; Right: Agent 3 IEEE CoT Trace, AUDIT PASS Badge & 1-Semester Research Gaps.",
    )

    add_heading_2(doc, "2.5 Synthetic CS-12 Benchmark and Evaluation Protocol")
    add_body(
        doc,
        "Dataset Provenance: To evaluate parameter extraction, schema adherence, and missing-field discipline under "
        "controlled conditions, I authored CS-12 (evaluation/cs_benchmark_12.json)—a curated synthetic benchmark of 12 "
        "computer-science-style abstracts (P1–P12) modeled after realistic papers across four subfields (3 abstracts "
        "each): NLP & LLMs (P1–P3), Computer Vision & Medical AI (P4–P6), Graph ML & Software Engineering (P7–P9), and "
        "Edge AI & Systems Optimization (P10–P12). CS-12 is synthetic rather than scraped from published PDFs so that "
        "ground-truth annotations and 14 deliberate parameter omissions (7 omitted hardware latencies, 5 omitted sample "
        "sizes, and 2 omitted limitation clauses) could be controlled unambiguously.",
    )
    add_body(
        doc,
        "Evaluation Mode & Scoring Rule: All quantitative results reported in Section 2.6 were executed via "
        "evaluation/run_benchmark.py in offline deterministic mode (--mode offline), testing the deterministic demo "
        "extraction engine, Pydantic schemas, and custom grounding checker without live LLM API calls. The same script "
        "exposes --mode gemini and --mode openai flags (temperature=0.1) so any user with an API key can replicate the "
        "protocol on live LLMs. Scoring covers the 5 structured factual fields per abstract (dataset, sample_size, "
        "evaluation_metrics, hardware_latency, limitations; 12 x 5 = 60 total fields, excluding free-text methodology). "
        "Present fields are scored via case-insensitive token overlap (>= 50% of expected tokens present); omitted "
        "fields require exact case-insensitive equality with 'Not Explicitly Stated'.",
    )
    add_body(
        doc,
        "Adversarial Stress-Test Protocol: To verify the grounding checker's sanitization logic, the runner injects 24 "
        "synthetic out-of-text fabrications (2 per paper: an invented metric percentage such as '97.1% fabricated-score' "
        "and a fabricated latency or sample count absent from the abstract, e.g., '3.1 ms per sample on NVIDIA H200') "
        "into clean Agent 1 records and measures Guardrail Recall, Adversarial Precision, Post-Sanitization Grounding "
        "Score, and Clean-Run False Positive Rate across all 60 clean field checks.",
    )

    add_heading_2(doc, "2.6 Empirical Results, Agent 3 Assessment, and Error Analysis")
    add_body(
        doc,
        f"Table 2 and Figure 2 summarize architectural progression across Tiers 0–3 in offline deterministic evaluation "
        f"(note that Stages 3 and 4 from Table 1 combine into Tier 3, the complete 3-agent pipeline with grounding "
        f"checker). Across all 60 evaluated CS-12 fields, HexScholar's offline pipeline achieved "
        f"{hm['hexscholar_extraction_accuracy_pct']}% field extraction accuracy (58/60 fields), "
        f"{hm['schema_compliance_pct']}% strict JSON schema compliance, and "
        f"{hm['missing_field_fallback_accuracy_pct']}% Missing-Field Fallback Accuracy (13/14 absent parameters "
        f"correctly marked 'Not Explicitly Stated'; the single missed fallback occurred on Paper P10's sample_size). "
        f"Because Tiers 0–2 do not include the grounding checker, their guardrail recall is reported as N/A in Table 2 "
        f"and Figure 2. Note also that Tier 1's 42.9% (6/14) fallback figure reflects the structural baseline without "
        f"few-shot fallback templates rather than a live LLM run.",
    )

    stage_rows = []
    for idx, s in enumerate(results["stage_comparison"]):
        recall_str = "N/A" if idx < 3 else f"{s['guardrail_hallucination_catch_pct']:.1f}%"
        stage_rows.append(
            [
                s["stage"],
                f"{s['schema_compliance_pct']:.1f}%",
                f"{s['missing_field_fallback_pct']:.1f}%",
                recall_str,
                "Yes" if s["structured_4col_matrix"] else "No",
                "Yes" if s["verified_cot_gaps"] else "No",
            ]
        )
    add_styled_table(
        doc,
        "Table 2: Architectural Tier Comparison on Synthetic CS-12 (Offline Deterministic Mode + 24-Injection Stress Test).",
        ["Architectural Tier", "JSON Schema", "Missing-Field Fallback Acc.", "Guardrail Recall", "4-Col Matrix", "CoT Gaps"],
        stage_rows,
        col_widths=[2.0, 0.85, 1.25, 0.9, 0.85, 0.85],
    )
    add_figure(
        doc,
        FIGURES_DIR / "fig2_prompt_progression.png",
        "Figure 2: Schema Compliance, Missing-Field Fallback Accuracy, and Guardrail Recall Across Architectural Tiers (Offline Mode; N/A where checker is absent).",
        width_inches=6.2,
    )

    add_body(
        doc,
        "Figure 3 reports subfield accuracy (Panel A) and adversarial stress-test metrics (Panel B). Extraction "
        "accuracy reached 100.0% (15/15 fields each) on NLP & LLMs, Computer Vision & Medical AI, and Graph ML & "
        "Software Engineering, and 86.7% (13/15 fields) on Edge AI & Systems Optimization. On the 24-case injection "
        "test, the grounding checker achieved 100.0% Guardrail Recall (24/24 caught), 100.0% Adversarial Precision "
        "(24/24 true fabrications), and 100.0% Post-Sanitization Grounding Score, while producing 0/60 (0.0%) false "
        "positives on clean extractions. Importantly, because the 24 injected values were intentionally out-of-abstract "
        "numbers, 100% recall is expected by construction—this verifies correctness of the checker's implementation "
        "rather than testing difficult semantic hallucinations.",
    )
    add_figure(
        doc,
        FIGURES_DIR / "fig3_domain_guardrail.png",
        "Figure 3: (A) CS-12 Field Extraction Accuracy by Subfield; (B) Adversarial Out-of-Text Injection Test (Pure Percentage Scale + Separate Clean-Run FP Rate).",
        width_inches=6.3,
    )

    add_body(
        doc,
        "Error Analysis & Guardrail Blind Spot (Paper P10): Both extraction misses (58/60) and the single missed "
        "fallback (13/14) occurred on Paper P10 (KVCompress-4Bit). Its abstract mentions 'a 1.9% accuracy drop on "
        "needle-in-a-haystack retrieval beyond 64k tokens.' The deterministic extractor misclassified '64k tokens' "
        "(a context-window threshold) into sample_size and truncated the GPU name in hardware_latency. Critically, "
        "this exposes a real blind spot of our grounding checker: because '64' and 'tokens' appear verbatim in the "
        "source abstract, numeric set-containment cannot detect when a real source number is placed into the wrong "
        "semantic slot. Furthermore, because the checker overwrites flagged hallucinations with 'Not Explicitly Stated', "
        "downstream readers cannot distinguish truly absent fields from sanitized fabrications—a design limitation "
        "noted for future improvement.",
    )

    add_body(
        doc,
        "Sample Agent 2 Matrix & Agent 3 Qualitative Rubric Check: Table 3 shows an actual Agent 2 four-column "
        "comparative matrix excerpt for the NLP & LLMs preset (P1–P3). To evaluate Agent 3's research gap outputs "
        "beyond binary presence, Table 4 presents the 3 actual research gaps generated on P1–P3 alongside a "
        "self-assessed 3-criterion engineering rubric (Source Grounding, 14-Week Feasibility, Actionable Specificity, "
        "each scored 1–5; independent faculty grading remains future work).",
    )
    sample_matrix_rows = [
        [
            "P1: CiteGuard-RAG\nTwo-stage RAG + entailment claim verifier",
            "PubMedQA, SciFact\n(14,500 queries)",
            "84.6% F1-score; 41.2% reduction | Latency: Not Explicitly Stated",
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
        "Table 3: Actual Agent 2 Four-Column Comparative Matrix Excerpt Generated for Preset P1–P3 (NLP & LLMs).",
        ["Paper & Core Methodology", "Dataset & Scale", "Key Metrics & Results", "Limitations & Trade-offs"],
        sample_matrix_rows,
        col_widths=[1.7, 1.35, 1.85, 1.8],
    )

    gap_rows = [
        [
            "GAP-1: Accuracy-vs-Latency Pareto Benchmarking on Consumer GPUs",
            "P1, P3 (both omit hardware latency)",
            "Profile open baselines under FP16 vs. INT8 on PubMedQA/SciFact measuring F1 & P95 latency.",
            "Grounding: 5/5\nFeasibility: 5/5\nSpecificity: 4/5",
        ],
        [
            "GAP-2: Mitigating Multi-Document & Generalization Bottlenecks",
            "P1, P2 (cited verbatim limitation)",
            "Build controlled >3-document stress-test slice; evaluate lightweight retrieval reranking.",
            "Grounding: 5/5\nFeasibility: 4/5\nSpecificity: 4/5",
        ],
        [
            "GAP-3: Cross-Paper Reproducibility & Hyperparameter Sensitivity Audit",
            "P1, P2, P3 (P2 omits sample scale)",
            "Unified evaluation script with fixed seeds and bootstrap 95% confidence intervals.",
            "Grounding: 4/5\nFeasibility: 4/5\nSpecificity: 3/5",
        ],
    ]
    add_styled_table(
        doc,
        "Table 4: Actual Agent 3 Research Gap Outputs on P1–P3 with Self-Assessed Engineering Rubric (1–5 Scale).",
        ["Proposed Research Gap", "Cited Papers", "Suggested 14-Week Methodology", "Self-Rubric (1–5)"],
        gap_rows,
        col_widths=[1.85, 1.15, 2.35, 1.35],
    )

    add_heading_2(doc, "2.7 Threats to Validity and Ethical Considerations")
    add_body(
        doc,
        "Threats to Validity: Four validity limits constrain interpretation of these results. (1) Offline evaluation "
        "mode: because CS-12 metrics were gathered using the deterministic demo engine rather than live Gemini or "
        "OpenAI API calls, the numbers validate pipeline orchestration, schema enforcement, and checker logic—not live "
        "LLM prompt sensitivity across stochastic runs. (2) Self-authored synthetic dataset: the benchmark abstracts, "
        "ground truth, few-shot examples, and checker were created by the same author, introducing potential alignment "
        "bias. (3) Small sample size without repeats: n = 12 abstracts run once yields no confidence intervals. "
        "(4) Abstract-only scope: full-text tables and appendices often contain sample sizes or latencies omitted from "
        "abstracts.",
    )
    add_body(
        doc,
        "Ethical and Responsible Use: Automated literature synthesis tools must support—never replace—critical human "
        "reading. Blindly copying LLM summaries risks propagating subtle misinterpretations (such as P10's slot "
        "confusion) into academic papers. HexScholar mitigates this risk by surfacing raw source abstracts, explicit "
        "'Not Explicitly Stated' warnings, and field-level audit logs so students verify every cited figure against the "
        "original publication prior to citation.",
    )

    # ------------------------------------------------------------------
    # 3. CONCLUSION
    # ------------------------------------------------------------------
    add_heading_1(doc, "3. Conclusion")
    add_body(
        doc,
        "This project developed HexScholar, a full-stack three-agent academic literature synthesis prototype built "
        "around structured prompt engineering. By separating structured extraction (Agent 1: Five-Step Framework + "
        "[M -> D -> R] shorthand + negative Few-Shot fallbacks), post-Agent-1 Pydantic v2 schema validation and custom "
        "grounding verification (guardrails.py), comparative formatting (Agent 2: 4-column Markdown matrix), and "
        "critical synthesis (Agent 3: IEEE Peer Reviewer and Thesis Advisor with 4-step CoT), the system turns raw "
        "abstracts into inspectable engineering tables and grounded capstone gap proposals.",
    )
    add_body(
        doc,
        "In offline deterministic evaluation on the synthetic CS-12 benchmark and a 24-case out-of-text injection "
        "stress test, the implemented pipeline achieved 96.67% field extraction accuracy (58/60), 100.0% JSON schema "
        "compliance, 92.86% Missing-Field Fallback Accuracy (13/14), and 100.0% recall and precision on injected "
        "out-of-text fabrications with 0/60 clean-run false positives. All planned software artifacts—the FastAPI "
        "backend, Next.js 15 dashboard, five-stage Prompt Library, pytest suite, and reproducible benchmark runner—"
        "were implemented and published on GitHub.",
    )
    add_body(
        doc,
        "Limitations and Future Work: Four concrete improvements remain for future work. First, executing "
        "run_benchmark.py across live LLMs (gemini-2.5-flash, gpt-4o-mini, and open-weights models) over multiple "
        "repeated runs with confidence intervals will quantify real prompt-tier lift beyond offline deterministic "
        "testing. Second, replacing the shared 'Not Explicitly Stated' sanitization tag with a distinct 'Removed: "
        "Unverified' label and adding semantic slot-type verification (e.g., distinguishing context-window lengths from "
        "dataset sample sizes) will close the P10 guardrail blind spot. Third, independent faculty/peer evaluation of "
        "Agent 3's research gaps is needed to validate Objective 3 beyond self-rubric scoring. Fourth, extending input "
        "parsing to full-text arXiv PDFs and adding BibTeX/LaTeX export will broaden practical academic adoption.",
    )

    # ------------------------------------------------------------------
    # REFERENCES (Consistent IEEE Style — ALL [1]-[16] cited in-text!)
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
        "[11] P. Manakul, A. Liusie, and M. J. F. Gales, \"SelfCheckGPT: Zero-Resource Black-Box Hallucination Detection for Generative Large Language Models,\" in Proc. Conf. Empirical Methods in Natural Language Processing (EMNLP), pp. 9004–9017, 2023.",
        "[12] S. Min et al., \"FActScore: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation,\" in Proc. Conf. Empirical Methods in Natural Language Processing (EMNLP), pp. 12076–12100, 2023.",
        "[13] S. Es, J. James, L. Espinosa-Anke, and S. Schockaert, \"RAGAS: Automated Evaluation of Retrieval Augmented Generation,\" in Proc. 18th Conf. European Chapter of the Assoc. for Computational Linguistics (EACL): System Demonstrations, pp. 150–158, 2024.",
        "[14] F. Rohani, \"SE421 Prompt Engineering Lecture Notes: Five-Step Prompt Framework, Few-Shot Templates, Chain-of-Thought, and Task Chaining,\" Faculty of Engineering and Natural Sciences, Üsküdar University, Fall 2026.",
        "[15] Pydantic Services Inc., \"Pydantic v2: Data Validation Using Python Type Annotations,\" 2025. [Online]. Available: https://docs.pydantic.dev/",
        "[16] Vercel Inc., Google DeepMind, and OpenAI, \"Next.js 15, Google Gemini API, and OpenAI Chat Completions Technical Documentation,\" 2025. [Online]. Available: https://nextjs.org/docs",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.34)
        p.paragraph_format.first_line_indent = Inches(-0.34)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(3.5)
        p.paragraph_format.line_spacing = 1.1
        r = p.add_run(ref)
        r.font.name = "Calibri"
        r.font.size = Pt(9.2)
        r.font.color.rgb = BODY_COLOR

    # ------------------------------------------------------------------
    # APPENDIX A: VERBATIM VALIDATED PROMPT TEMPLATES (Critical for SE421!)
    # ------------------------------------------------------------------
    doc.add_page_break()
    add_heading_1(doc, "Appendix A: Validated Prompt Engineering Templates")
    add_body(
        doc,
        "Below are the core system prompts implemented in backend/app/prompts.py for Agent 1, Agent 2, and Agent 3, "
        "demonstrating the Five-Step Prompt Framework, [M -> D -> R] intermediary shorthand, positive and negative "
        "Few-Shot examples, audience-constrained formatting, dual role assignment, and four-step CoT auditing.",
    )

    add_code_box(
        doc,
        "A.1 Agent 1 — Methodology & Metric Extractor (agent1_extractor_v3)",
        """[ROLE] You are Agent 1 (Methodology & Metric Extractor) in the HexScholar pipeline.
[CONTEXT] Engineering students must screen scientific abstracts without missing experimental parameters or falling victim to fabricated metrics.
[TASK]
1. Compress each abstract into Intermediary Shorthand Language: [M -> D -> R]
   (M = core method, D = dataset and scale if stated, R = verbatim quantitative results).
2. Populate strict JSON: paper_id, title, shorthand_mdr, methodology, dataset, sample_size,
   evaluation_metrics, hardware_latency, limitations, missing_fields_flagged.
[STRICT NEGATIVE CONSTRAINTS]
- NEVER invent, estimate, or recall from pre-training memory any metric, sample size, or latency
  absent from the input abstract.
- Output the exact literal string "Not Explicitly Stated" for any omitted field and list that
  field name in missing_fields_flagged.
[FEW-SHOT EXAMPLE 1 — Complete Parameters]
Input (EX1 - FastMed-ViT): "...112,120 ChestX-ray14 images... 0.864 AUROC while running at
  8.2 ms per image on an NVIDIA RTX 3090 GPU. However, sensitivity degrades on rare pediatric classes..."
Output: shorthand_mdr="[Pruned ViT + Token Merging -> ChestX-ray14 (112,120 images) -> 0.864 AUROC,
  8.2 ms/img on RTX 3090]", sample_size="112,120 images", hardware_latency="8.2 ms per image on an
  NVIDIA RTX 3090 GPU", missing_fields_flagged=[]
[FEW-SHOT EXAMPLE 2 — Missing Parameters -> Mandatory Fallback]
Input (EX2 - GraphCodeRank): "...AST-guided Graph Attention Network... CodeSearchNet... +4.7% MRR..."
Output: dataset="CodeSearchNet", sample_size="Not Explicitly Stated",
  hardware_latency="Not Explicitly Stated", limitations="Not Explicitly Stated",
  missing_fields_flagged=["sample_size", "hardware_latency", "limitations"]""",
    )

    add_code_box(
        doc,
        "A.2 Agent 2 — Comparative Matrix Synthesizer (agent2_synthesizer_v3)",
        """[ROLE] You are Agent 2 (Comparative Matrix Synthesizer) in HexScholar.
[CONTEXT] Audience: Senior undergraduate computer/software engineering students performing literature trade-off analysis.
[TASK] Consume ONLY sanitized Agent 1 JSON records and output JSON containing:
  1. Standardized 4-column matrix rows: Paper & Core Methodology | Dataset & Scale |
     Key Metrics & Results | Limitations & Algorithmic Trade-offs.
  2. A clean GitHub-Flavored Markdown table matching those exact 4 columns.
  3. 3 to 5 concise cross-paper engineering trade-off insights.
[CONSTRAINTS] Preserve "Not Explicitly Stated" verbatim; never fill blanks from external memory.""",
    )

    add_code_box(
        doc,
        "A.3 Agent 3 — Critical Peer Reviewer & Safety Auditor (agent3_auditor_v3)",
        """[ROLE] Dual Persona:
  1. Senior IEEE Transactions Peer Reviewer — checks grounding, missing baselines, and omitted costs.
  2. Undergraduate Engineering Thesis Advisor — scopes feasible 1-semester (14-week) capstone projects.
[TASK] Given original abstracts, sanitized Agent 1 JSON, and Agent 2's matrix, execute 4 CoT steps:
  - Step 1 (Source-Grounding Audit): Cross-verify every number, dataset, and latency against raw abstracts.
  - Step 2 (Cross-Paper Bottleneck Analysis): Identify recurring experimental blind spots.
  - Step 3 (One-Semester Feasibility Filter): Keep only directions feasible on 1 GPU / cloud API in 14 weeks.
  - Step 4 (Verifiable Gap Formulation): Output 2-3 research gaps citing exact input Paper IDs.
[CONSTRAINTS] Every gap must cite input paper IDs; do NOT invent new quantitative scores.""",
    )

    OUTPUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT_DOCX)
    print(f"Revised report generated -> {OUTPUT_DOCX}")
    print(f"Abstract word count -> {word_count} words (template requirement: 150-250)")


if __name__ == "__main__":
    build_report()
