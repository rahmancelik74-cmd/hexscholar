"""Generate publication-quality matplotlib figures for the revised HexScholar Final Report.

Addresses all figure review feedback:
  - Fig 1: Accurate label 'Pydantic v2 Schema Validation + Custom Grounding Checker (guardrails.py)'
           and clear post-Agent-1 sanitization + Agent 3 audit handoff.
  - Fig 2: Displays 'N/A' (instead of misleading 0.0% bars) where no guardrail is present in Tiers 0-2,
           and explicitly labels the offline deterministic evaluation mode.
  - Fig 3B: Pure percentage Y-axis (Recall, Precision, Grounding Score) with '0 / 60 Clean-Run False Positives'
            annotated cleanly rather than mixing count and percentage on a single axis.
"""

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
    fig, ax = plt.subplots(figsize=(11, 5.4), dpi=300)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 5.4)
    ax.axis("off")

    ax.text(
        5.5,
        5.05,
        "HexScholar: 3-Agent Task Chaining Architecture & Post-Agent-1 Grounding Checker",
        ha="center",
        va="center",
        fontsize=12.2,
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
        ax.text(x + w / 2, y + h - 0.30, title, ha="center", va="center", fontsize=9.0, fontweight="bold", color=title_color)
        ax.text(x + w / 2, y + h / 2 - 0.22, body, ha="center", va="center", fontsize=7.6, color="#334155", linespacing=1.35)

    draw_box(
        0.2,
        2.25,
        1.75,
        2.2,
        "Input Layer",
        "Raw Scientific\nAbstracts\n(1–15 Papers)\n\nNext.js 15 UI\n+ CS-12 Presets",
        "#F8FAFC",
        "#64748B",
    )

    draw_box(
        2.35,
        2.25,
        2.25,
        2.2,
        "Agent 1: Extractor",
        "5-Step Prompt Framework\nFew-Shot Templates\nShorthand [M -> D -> R]\n\nStrict JSON Output +\n'Not Explicitly Stated'",
        "#EFF6FF",
        "#2563EB",
        "#1E40AF",
    )

    draw_box(
        5.1,
        2.25,
        2.25,
        2.2,
        "Agent 2: Synthesizer",
        "Consumes Sanitized\nAgent 1 JSON Only\nAudience: Senior Eng.\n\n4-Column Markdown\nComparison Matrix",
        "#F0FDF4",
        "#16A34A",
        "#166534",
    )

    draw_box(
        7.85,
        2.25,
        2.9,
        2.2,
        "Agent 3: Reviewer & Advisor",
        "Dual Role Assignment:\nIEEE Peer Reviewer +\nThesis Advisor\n\n4-Step Chain-of-Thought\nFeasible 1-Sem. Gaps",
        "#FAF5FF",
        "#7C3AED",
        "#5B21B6",
    )

    draw_box(
        2.35,
        0.35,
        8.4,
        1.22,
        "Pydantic v2 Schema Validation + Custom Deterministic Grounding Checker (guardrails.py)",
        "Runs immediately after Agent 1 (before Agent 2): verifies numeric & lexical tokens against raw source abstracts.\n"
        "Sanitizes ungrounded values to 'Not Explicitly Stated' -> passes clean JSON to Agent 2 & audit log + Grounding Score to Agent 3.",
        "#FFF7ED",
        "#EA580C",
        "#9A3412",
    )

    arrow_kw = dict(arrowstyle="-|>,head_length=0.55,head_width=0.3", lw=1.6, color="#334155")
    ax.annotate("", xy=(2.32, 3.35), xytext=(1.98, 3.35), arrowprops=arrow_kw)
    ax.annotate("", xy=(5.07, 3.35), xytext=(4.63, 3.35), arrowprops=arrow_kw)
    ax.annotate("", xy=(7.82, 3.35), xytext=(7.38, 3.35), arrowprops=arrow_kw)

    # Directed guardrail arrows: Agent 1 -> Checker (down), Checker -> Agent 2 (sanitized JSON), Checker -> Agent 3 (audit log)
    guard_down = dict(arrowstyle="-|>,head_length=0.48,head_width=0.26", lw=1.4, color="#EA580C")
    guard_up = dict(arrowstyle="-|>,head_length=0.48,head_width=0.26", lw=1.4, color="#EA580C", linestyle="--")
    ax.annotate("", xy=(3.47, 1.62), xytext=(3.47, 2.22), arrowprops=guard_down)
    ax.annotate("", xy=(6.22, 2.22), xytext=(6.22, 1.62), arrowprops=guard_up)
    ax.annotate("", xy=(9.30, 2.22), xytext=(9.30, 1.62), arrowprops=guard_up)

    ax.text(3.55, 1.92, "Raw JSON", fontsize=7.0, color="#9A3412", fontweight="bold")
    ax.text(6.30, 1.92, "Sanitized JSON", fontsize=7.0, color="#166534", fontweight="bold")
    ax.text(9.38, 1.92, "Audit Log", fontsize=7.0, color="#5B21B6", fontweight="bold")

    # Raw abstract verification arc into Checker
    ax.annotate(
        "",
        xy=(2.32, 0.96),
        xytext=(1.08, 2.22),
        arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.28", lw=1.35, color="#EA580C", connectionstyle="angle,angleA=-90,angleB=180,rad=8"),
    )
    ax.text(0.96, 1.50, "Source Abstract\nGround Truth", ha="right", va="center", fontsize=7.5, color="#9A3412", fontweight="bold")

    out_path = FIGURES_DIR / "fig1_architecture.png"
    fig.tight_layout(pad=0.3)
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out_path


def generate_prompt_progression_chart(results: dict) -> Path:
    stages = results["stage_comparison"]
    labels = [
        "Tier 0:\nZero-Shot\n(Stage 0)",
        "Tier 1:\n5-Step\n(Stage 1)",
        "Tier 2:\nAgent 1\n(Stage 2)",
        "Tier 3:\nFull 3-Agent\n(Stages 2–4 + Checker)",
    ]
    schema_vals = [s["schema_compliance_pct"] for s in stages]
    fallback_vals = [s["missing_field_fallback_pct"] for s in stages]
    # Tiers 0-2 do not include the grounding checker -> represent as None (rendered as N/A, not misleading 0%)
    catch_vals = [None, None, None, stages[3]["guardrail_hallucination_catch_pct"]]

    x = list(range(len(labels)))
    width = 0.25

    fig, ax = plt.subplots(figsize=(9.6, 5.0), dpi=300)
    b1 = ax.bar([i - width for i in x], schema_vals, width, label="Strict JSON Schema Compliance (%)", color="#2563EB")
    b2 = ax.bar(x, fallback_vals, width, label="Missing-Field Fallback Accuracy (%)", color="#0D9488")
    b3_plot = [v if v is not None else 0.0 for v in catch_vals]
    b3 = ax.bar([i + width for i in x], b3_plot, width, label="Adversarial Guardrail Recall (%)", color="#7C3AED")

    ax.set_ylabel("Score (%)", fontsize=10, fontweight="bold", color="#1E293B")
    ax.set_title(
        "HexScholar Architectural Progression on CS-12 (Offline Deterministic Mode)",
        fontsize=11.8,
        fontweight="bold",
        color="#0F172A",
        pad=34,
    )
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.8, color="#1E293B")
    ax.set_ylim(0, 114)
    ax.yaxis.grid(True, linestyle="--", alpha=0.45, color="#94A3B8")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for bar in b1:
        h = bar.get_height()
        ax.annotate(f"{h:.1f}%", xy=(bar.get_x() + bar.get_width() / 2, h), xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#1E3A8A")
    for bar in b2:
        h = bar.get_height()
        ax.annotate(f"{h:.1f}%", xy=(bar.get_x() + bar.get_width() / 2, h), xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#115E59")
    for idx, bar in enumerate(b3):
        val = catch_vals[idx]
        if val is None:
            ax.annotate("N/A", xy=(bar.get_x() + bar.get_width() / 2, 2.5), ha="center", va="bottom", fontsize=7.6, fontweight="bold", color="#64748B", style="italic")
        else:
            ax.annotate(f"{val:.1f}%", xy=(bar.get_x() + bar.get_width() / 2, val), xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#5B21B6")

    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.12), ncol=3, frameon=True, facecolor="#F8FAFC", edgecolor="#CBD5E1", fontsize=8.2)
    out_path = FIGURES_DIR / "fig2_prompt_progression.png"
    fig.tight_layout()
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out_path


def generate_domain_and_guardrail_chart(results: dict) -> Path:
    domains = results["domain_summary"]
    stress = results["adversarial_stress_test"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.6), dpi=300)

    # Left: Per-Domain Extraction Accuracy (60 fields = 15 per subfield)
    dom_labels = [d["domain"].replace(" & ", "\n& ") for d in domains]
    dom_vals = [d["avg_extraction_accuracy_pct"] for d in domains]
    colors = ["#2563EB", "#0EA5E9", "#10B981", "#F59E0B"]
    bars = ax1.barh(dom_labels, dom_vals, color=colors, height=0.54)
    ax1.set_xlim(0, 118)
    ax1.set_xlabel("Field Extraction Accuracy (%, 15 fields/subfield)", fontsize=9.0, fontweight="bold", color="#1E293B")
    ax1.set_title("A. CS-12 Extraction Accuracy by Subfield", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
    ax1.xaxis.grid(True, linestyle="--", alpha=0.45, color="#94A3B8")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for bar in bars:
        w = bar.get_width()
        ax1.text(w + 1.8, bar.get_y() + bar.get_height() / 2, f"{w:.1f}%", va="center", fontsize=8.8, fontweight="bold", color="#1E293B")

    # Right: Pure Percentage Y-Axis for Adversarial Stress Test (no count mixed onto % axis!)
    metrics_labels = [
        "Guardrail\nRecall\n(24/24)",
        "Adversarial\nPrecision\n(24/24)",
        "Post-Sanitization\nGrounding Score\n(60/60)",
    ]
    metrics_vals = [
        stress["detection_recall_pct"],
        stress["detection_precision_pct"],
        stress["post_sanitization_grounding_pct"],
    ]
    bar_colors = ["#7C3AED", "#16A34A", "#2563EB"]
    bars2 = ax2.bar(metrics_labels, metrics_vals, color=bar_colors, width=0.48)
    ax2.set_ylim(0, 122)
    ax2.set_ylabel("Percentage (%)", fontsize=9.2, fontweight="bold", color="#1E293B")
    ax2.set_title("B. Adversarial Injection Test (24 Out-of-Text Claims)", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
    ax2.yaxis.grid(True, linestyle="--", alpha=0.45, color="#94A3B8")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for bar in bars2:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 2.5, f"{h:.1f}%", ha="center", va="bottom", fontsize=9.0, fontweight="bold", color="#1E293B")

    # Clean callout banner for clean-run false positive rate (separate from % bars)
    ax2.text(
        0.5,
        0.92,
        f"Clean-Run False Positive Rate: {stress['false_positives_on_clean']}/60 field checks (0.0%)",
        transform=ax2.transAxes,
        ha="center",
        va="center",
        fontsize=8.2,
        fontweight="bold",
        color="#166534",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F0FDF4", edgecolor="#86EFAC", lw=1.0),
    )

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
    print("Regenerated review-fixed figures:")
    for p in (p1, p2, p3):
        print(f"  - {p}")


if __name__ == "__main__":
    main()
