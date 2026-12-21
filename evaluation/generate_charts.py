"""Generate publication-quality matplotlib figures for the HexScholar Final Project Report."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as patches

ROOT_DIR = Path(__file__).resolve().parents[1]
RESULTS_PATH = ROOT_DIR / "evaluation" / "results" / "benchmark_results.json"
FIGURES_DIR = ROOT_DIR / "docs" / "figures"

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.8


def generate_architecture_diagram() -> Path:
    fig, ax = plt.subplots(figsize=(11, 5.2), dpi=300)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    # Title banner
    ax.text(
        5.5,
        4.85,
        "HexScholar: 3-Agent Task Chaining Architecture & Hallucination Guardrail Pipeline",
        ha="center",
        va="center",
        fontsize=12.5,
        fontweight="bold",
        color="#0F172A",
    )

    def draw_box(x, y, w, h, title, body, facecolor, edgecolor, title_color="#0F172A"):
        rect = patches.FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.08,rounding_size=0.14",
            linewidth=1.5,
            edgecolor=edgecolor,
            facecolor=facecolor,
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h - 0.32, title, ha="center", va="center", fontsize=9.2, fontweight="bold", color=title_color)
        ax.text(x + w / 2, y + h / 2 - 0.22, body, ha="center", va="center", fontsize=7.8, color="#334155", linespacing=1.35)

    # Input Box
    draw_box(
        0.2,
        2.05,
        1.75,
        2.2,
        "Input Layer",
        "Raw Scientific\nAbstracts\n(1-15 Papers)\n\nNext.js Dashboard\n+ CS-12 Presets",
        "#F8FAFC",
        "#64748B",
    )

    # Agent 1
    draw_box(
        2.35,
        2.05,
        2.25,
        2.2,
        "Agent 1: Extractor",
        "5-Step Prompt Framework\nFew-Shot Templates\nShorthand [M -> D -> R]\n\nStrict JSON Schema +\n'Not Explicitly Stated'",
        "#EFF6FF",
        "#2563EB",
        "#1E40AF",
    )

    # Agent 2
    draw_box(
        5.1,
        2.05,
        2.25,
        2.2,
        "Agent 2: Synthesizer",
        "Task-Chained JSON Input\nAudience Context:\nSenior Eng. Students\n\n4-Column Markdown\nComparison Matrix",
        "#F0FDF4",
        "#16A34A",
        "#166534",
    )

    # Agent 3
    draw_box(
        7.85,
        2.05,
        2.9,
        2.2,
        "Agent 3: Reviewer & Auditor",
        "Dual Role Assignment:\nIEEE Peer Reviewer +\nThesis Advisor\n\n4-Step Chain-of-Thought\nFeasible 1-Sem. Gaps",
        "#FAF5FF",
        "#7C3AED",
        "#5B21B6",
    )

    # Programmatic Guardrail bar underneath Agent 1 -> Agent 3
    draw_box(
        2.35,
        0.35,
        8.4,
        1.15,
        "Programmatic Safety & Grounding Guardrail (FastAPI + Pydantic v2 Verification Layer)",
        "Cross-verifies every numeric metric, sample size, dataset, and hardware latency against raw source abstracts.\n"
        "Flags ungrounded claims -> Auto-sanitizes to 'Not Explicitly Stated' -> Outputs Grounding Score (0-100%) & Audit Trail.",
        "#FFF7ED",
        "#EA580C",
        "#9A3412",
    )

    arrow_kw = dict(arrowstyle="-|>,head_length=0.55,head_width=0.3", lw=1.6, color="#334155")
    ax.annotate("", xy=(2.32, 3.15), xytext=(1.98, 3.15), arrowprops=arrow_kw)
    ax.annotate("", xy=(5.07, 3.15), xytext=(4.63, 3.15), arrowprops=arrow_kw)
    ax.annotate("", xy=(7.82, 3.15), xytext=(7.38, 3.15), arrowprops=arrow_kw)

    # Guardrail vertical connectors
    guard_arrow = dict(arrowstyle="<->,head_length=0.45,head_width=0.25", lw=1.3, color="#EA580C", linestyle="--")
    ax.annotate("", xy=(3.47, 1.54), xytext=(3.47, 2.02), arrowprops=guard_arrow)
    ax.annotate("", xy=(9.30, 1.54), xytext=(9.30, 2.02), arrowprops=guard_arrow)

    # Raw abstract verification arc into Guardrail
    ax.annotate(
        "",
        xy=(2.32, 0.92),
        xytext=(1.08, 2.02),
        arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.28", lw=1.3, color="#EA580C", connectionstyle="angle,angleA=-90,angleB=180,rad=8"),
    )
    ax.text(0.95, 1.38, "Source Abstract\nGround Truth", ha="right", va="center", fontsize=7.6, color="#9A3412", fontweight="bold")

    out_path = FIGURES_DIR / "fig1_architecture.png"
    fig.tight_layout(pad=0.3)
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out_path


def generate_prompt_progression_chart(results: dict) -> Path:
    stages = results["stage_comparison"]
    labels = [
        "Tier 0:\nZero-Shot",
        "Tier 1:\n5-Step\nFramework",
        "Tier 2:\nAgent 1\nFew-Shot+[M->D->R]",
        "Tier 3:\nFull HexScholar\n3-Agent+Auditor",
    ]
    schema_vals = [s["schema_compliance_pct"] for s in stages]
    fallback_vals = [s["missing_field_fallback_pct"] for s in stages]
    catch_vals = [s["guardrail_hallucination_catch_pct"] for s in stages]

    x = list(range(len(labels)))
    width = 0.25

    fig, ax = plt.subplots(figsize=(9.5, 4.8), dpi=300)
    b1 = ax.bar([i - width for i in x], schema_vals, width, label="Strict JSON Schema Compliance (%)", color="#2563EB")
    b2 = ax.bar(x, fallback_vals, width, label="'Not Explicitly Stated' Fallback Accuracy (%)", color="#0D9488")
    b3 = ax.bar([i + width for i in x], catch_vals, width, label="Hallucination Detection Recall (%)", color="#7C3AED")

    ax.set_ylabel("Score (%)", fontsize=10, fontweight="bold", color="#1E293B")
    ax.set_title("HexScholar Prompt Engineering Progression Across CS-12 Benchmark", fontsize=12, fontweight="bold", color="#0F172A", pad=34)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9, color="#1E293B")
    ax.set_ylim(0, 114)
    ax.yaxis.grid(True, linestyle="--", alpha=0.45, color="#94A3B8")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            ax.annotate(
                f"{h:.1f}%",
                xy=(bar.get_x() + bar.get_width() / 2, h),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=7.8,
                fontweight="bold",
                color="#334155",
            )

    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.12), ncol=3, frameon=True, facecolor="#F8FAFC", edgecolor="#CBD5E1", fontsize=8.3)
    out_path = FIGURES_DIR / "fig2_prompt_progression.png"
    fig.tight_layout()
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out_path


def generate_domain_and_guardrail_chart(results: dict) -> Path:
    domains = results["domain_summary"]
    stress = results["adversarial_stress_test"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.4), dpi=300)

    # Left: Per-Domain Extraction Accuracy
    dom_labels = [d["domain"].replace(" & ", "\n& ") for d in domains]
    dom_vals = [d["avg_extraction_accuracy_pct"] for d in domains]
    colors = ["#2563EB", "#0EA5E9", "#10B981", "#F59E0B"]
    bars = ax1.barh(dom_labels, dom_vals, color=colors, height=0.55)
    ax1.set_xlim(0, 115)
    ax1.set_xlabel("Field Extraction Accuracy (%)", fontsize=9.5, fontweight="bold", color="#1E293B")
    ax1.set_title("A. Extraction Accuracy by CS Subfield (CS-12)", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
    ax1.xaxis.grid(True, linestyle="--", alpha=0.45, color="#94A3B8")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for bar in bars:
        w = bar.get_width()
        ax1.text(w + 1.8, bar.get_y() + bar.get_height() / 2, f"{w:.1f}%", va="center", fontsize=8.8, fontweight="bold", color="#1E293B")

    # Right: Adversarial Hallucination Stress Test (24 injected fabrications)
    metrics_labels = [
        "Guardrail\nRecall",
        "Guardrail\nPrecision",
        "Post-Audit\nGrounding",
        "Clean Run\nFalse Pos.",
    ]
    metrics_vals = [
        stress["detection_recall_pct"],
        stress["detection_precision_pct"],
        stress["post_sanitization_grounding_pct"],
        stress["false_positives_on_clean"],
    ]
    bar_colors = ["#7C3AED", "#16A34A", "#2563EB", "#DC2626"]
    bars2 = ax2.bar(metrics_labels, metrics_vals, color=bar_colors, width=0.52)
    ax2.set_ylim(0, 118)
    ax2.set_ylabel("Percentage / Count", fontsize=9.5, fontweight="bold", color="#1E293B")
    ax2.set_title("B. Adversarial Stress Test (24 Injected Hallucinations)", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
    ax2.yaxis.grid(True, linestyle="--", alpha=0.45, color="#94A3B8")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for idx, bar in enumerate(bars2):
        h = bar.get_height()
        lbl = f"{int(h)}" if idx == 3 else f"{h:.1f}%"
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 2.5, lbl, ha="center", va="bottom", fontsize=8.8, fontweight="bold", color="#1E293B")

    out_path = FIGURES_DIR / "fig3_domain_guardrail.png"
    fig.tight_layout(w_pad=2.5)
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out_path


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    results = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    p1 = generate_architecture_diagram()
    p2 = generate_prompt_progression_chart(results)
    p3 = generate_domain_and_guardrail_chart(results)
    print("Generated figures:")
    for p in (p1, p2, p3):
        print(f"  - {p}")


if __name__ == "__main__":
    main()
