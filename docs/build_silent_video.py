"""Generate a SILENT 1080p HD Reveal.js v6 + Live Demo MP4 video & Voiceover Cue Sheet.

Designed specifically so the presenter can record their own voice cleanly over exact
scene timestamps without any synthetic TTS audio.

Outputs:
  - docs/HexScholar_Presentation_Silent.mp4  (1920x1080, H.264, 30fps, silent, ~6m 45s)
  - docs/Voiceover_Cue_Sheet.md              (Exact MM:SS timestamps + English script per scene)
  - Refreshes docs/figures/ui_agent1.png & ui_agent3.png for Reveal.js Slide 7
"""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parents[1]
SLIDES_HTML = ROOT_DIR / "docs" / "HexScholar_Slides.html"
TMP_DIR = ROOT_DIR / "docs" / "video_tmp_silent"
OUTPUT_MP4 = ROOT_DIR / "docs" / "HexScholar_Presentation_Silent.mp4"
CUE_SHEET_MD = ROOT_DIR / "docs" / "Voiceover_Cue_Sheet.md"
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
DASHBOARD_URL = "http://localhost:3000"


@dataclass
class SilentScene:
    scene_id: str
    title: str
    duration_sec: int
    cue_notes: str


# Total duration: 405 seconds = 6 min 45 sec (ideal middle of 5-10 min requirement!)
SCENES: list[SilentScene] = [
    SilentScene(
        "01_slide_01_title",
        "Slide 1 — Title & Project Introduction",
        18,
        "Introduce yourself (Abdurrahman Çelik, ID 220201003, SE421 Prompt Engineering, Üsküdar University) and present the project title: HexScholar — A Multi-Agent Academic Research & Methodology Synthesis System.",
    ),
    SilentScene(
        "02_slide_02_problem",
        "Slide 2 — Problem & 3 Flaws of Zero-Shot LLMs",
        26,
        "Explain why manual literature screening is slow and why naive single-prompt zero-shot LLMs fail in 3 ways: (1) unstructured verbosity, (2) silent omission of sample sizes & hardware latency, and (3) metric hallucination.",
    ),
    SilentScene(
        "03_slide_03_architecture",
        "Slide 3 — 3-Agent Task Chaining + Guardrail Architecture",
        28,
        "Walk through the architecture diagram: Input abstracts -> Agent 1 (Extractor) -> Programmatic Safety & Grounding Guardrail (FastAPI + Pydantic v2) -> Agent 2 (4-Col Matrix) -> Agent 3 (IEEE Reviewer + Thesis Advisor CoT).",
    ),
    SilentScene(
        "04_slide_04_prompts",
        "Slide 4 — SE421 Prompt Engineering Methods (5-Stage Library)",
        26,
        "Explain how SE421 techniques map to each agent: Five-Step Framework + [M -> D -> R] shorthand + Few-Shot negative examples ('Not Explicitly Stated') in Agent 1; Audience-adapted formatting in Agent 2; Dual Role + 4-step CoT in Agent 3.",
    ),
    SilentScene(
        "05_slide_05_code",
        "Slide 5 — Inside Agent 1 JSON & Guardrail Code",
        24,
        "Highlight the concrete negative Few-Shot example (left) and the deterministic Python guardrail in guardrails.py (right) that cross-checks every numeric value against raw source abstracts and auto-sanitizes ungrounded claims.",
    ),
    SilentScene(
        "06_slide_06_stack",
        "Slide 6 — Tech Stack & Live Demo Transition",
        18,
        "Briefly introduce the production stack (Python 3.12 + FastAPI + Pydantic v2, Google Gemini / OpenAI / Demo Engine, Next.js 15 + TypeScript + Tailwind) and transition into the live dashboard demonstration.",
    ),
    SilentScene(
        "07_demo_01_workbench",
        "Live Demo 1 — HexScholar Workbench & CS-12 Presets",
        22,
        "Show the polished Next.js dashboard on localhost:3000. Point out the 4 CS-12 preset buttons and the loaded NLP & RAG abstracts (P1 CiteGuard-RAG, P2 SparseLoRA, P3 SchemaPrompt) where latencies and sample sizes are deliberately omitted.",
    ),
    SilentScene(
        "08_demo_02_agent1_cards",
        "Live Demo 2 — Agent 1: [M -> D -> R] & Fallback Badges",
        26,
        "Show the KPI telemetry strip (3 papers, 100% Valid schema, 100.0% Grounding Score, 3 Verified Gaps) and Agent 1 cards: highlight the [M -> D -> R] shorthand line and amber 'Fallback Flagged' badges ('Not Explicitly Stated').",
    ),
    SilentScene(
        "09_demo_03_agent1_json",
        "Live Demo 3 — Agent 1: Strict Pydantic Raw JSON View",
        16,
        "Show the Inspect Raw JSON view proving strict machine-readable schema compliance and point out the one-click Copy / .MD / .JSON export buttons.",
    ),
    SilentScene(
        "10_demo_04_agent2_matrix",
        "Live Demo 4 — Agent 2: Standardized 4-Column Matrix",
        24,
        "Walk through Agent 2's 4-column comparative table (Paper & Core Methodology, Dataset & Scale, Key Metrics & Results, Limitations & Trade-offs) and the Cross-Paper Engineering Trade-off Insights below.",
    ),
    SilentScene(
        "11_demo_05_agent3_cot",
        "Live Demo 5 — Agent 3: IEEE CoT & 1-Semester Research Gaps",
        26,
        "Highlight the green AUDIT PASS (100.0%) badge, the 4-Step Chain-of-Thought verification trace, and the 3 feasible 1-semester undergraduate capstone research gap cards citing exact paper IDs.",
    ),
    SilentScene(
        "12_demo_06_agent3_log",
        "Live Demo 6 — Programmatic Grounding Guardrail Log",
        16,
        "Point to the 15-row field-by-field audit table verifying every parameter against raw source abstracts (VERIFIED vs FALLBACK_CORRECT).",
    ),
    SilentScene(
        "13_demo_07_zeroshot",
        "Live Demo 7 — Zero-Shot vs. HexScholar Side-by-Side",
        20,
        "Compare the left panel (unstructured verbose zero-shot prose with diagnosed prompt flaws) against the right panel (HexScholar's 100% grounded structured output).",
    ),
    SilentScene(
        "14_demo_08_prompts",
        "Live Demo 8 — Interactive Prompt Engineering Library",
        16,
        "Show the 5 documented stages in the Prompt Library tab (Stage 0 Zero-Shot through Stage 4 Agent 3) with exact system prompts, techniques, and Copy Template button.",
    ),
    SilentScene(
        "15_demo_09_benchmark",
        "Live Demo 9 — CS-12 Benchmark Dashboard",
        18,
        "Show the live CS-12 Evaluation tab inside the app: 96.67% extraction accuracy, 100% JSON compliance, 92.86% fallback accuracy, 100% guardrail recall, and the 12-paper scorecard.",
    ),
    SilentScene(
        "16_slide_07_ui_preview",
        "Slide 7 — Dashboard Showcase Summary",
        12,
        "Brief visual recap linking the live dashboard back into the evaluation slides.",
    ),
    SilentScene(
        "17_slide_08_progression",
        "Slide 8 — CS-12 Quantitative Prompt Progression",
        24,
        "Explain Figure 2: Tier 0 Zero-Shot (0%) -> Tier 1 Five-Step (100% JSON) -> Tier 2 Agent 1 Few-Shot + [M->D->R] (92.9% Fallback) -> Tier 3 Full HexScholar + Auditor (100% Hallucination Detection Recall).",
    ),
    SilentScene(
        "18_slide_09_stress",
        "Slide 9 — Subfield Accuracy, Stress Test & P10 Error Analysis",
        27,
        "Explain Figure 3: 100% accuracy in NLP, Vision, and Graph ML; 86.7% in Edge AI due to the honest P10 ('64k tokens' context window) error case; and 24/24 (100% recall, 100% precision, 0 FP) on the adversarial hallucination injection stress test.",
    ),
    SilentScene(
        "19_slide_10_conclusion",
        "Slide 10 — Conclusion, Deliverables & Future Work",
        18,
        "Summarize the 4 headline KPIs (96.7%, 100%, 92.9%, 24/24), mention future work (full-text arXiv PDFs, multi-model consensus, LaTeX/BibTeX export), share the GitHub repo, and thank Professor Rohani.",
    ),
]


def capture_all_frames(frames_dir: Path) -> None:
    frames_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME_PATH, headless=True)

        # 1. Capture live polished shadcn/ui Dashboard FIRST & refresh Slide 7 embedded UI captures
        ctx_ui = browser.new_context(viewport={"width": 1600, "height": 900}, device_scale_factor=1.5)
        page_ui = ctx_ui.new_page()
        page_ui.goto(DASHBOARD_URL, wait_until="networkidle")
        page_ui.wait_for_timeout(600)
        page_ui.get_by_role("button", name="Run HexScholar 3-Agent Synthesis").click()
        page_ui.get_by_text("Papers Synthesized").wait_for(timeout=15000)
        page_ui.wait_for_timeout(450)
        page_ui.evaluate("window.scrollTo(0, 420)")
        page_ui.wait_for_timeout(250)
        page_ui.screenshot(path=str(ROOT_DIR / "docs" / "figures" / "ui_agent1.png"))
        page_ui.get_by_role("button", name="Agent 3: IEEE CoT & Audit").click()
        page_ui.wait_for_timeout(350)
        page_ui.screenshot(path=str(ROOT_DIR / "docs" / "figures" / "ui_agent3.png"))
        ctx_ui.close()
        print("Refreshed Slide 7 UI captures (ui_agent1.png, ui_agent3.png)")

        # 2. Capture full 1920x1080 Live Dashboard scenes
        ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        page = ctx.new_page()

        page.goto(DASHBOARD_URL, wait_until="networkidle")
        page.wait_for_timeout(600)
        page.screenshot(path=str(frames_dir / "07_demo_01_workbench.png"))

        page.get_by_role("button", name="Run HexScholar 3-Agent Synthesis").click()
        page.get_by_text("Papers Synthesized").wait_for(timeout=15000)
        page.wait_for_timeout(450)
        page.evaluate("window.scrollTo(0, 400)")
        page.wait_for_timeout(250)
        page.screenshot(path=str(frames_dir / "08_demo_02_agent1_cards.png"))

        page.get_by_role("button", name="Inspect Raw JSON").click()
        page.wait_for_timeout(300)
        page.screenshot(path=str(frames_dir / "09_demo_03_agent1_json.png"))
        page.get_by_role("button", name="Structured Cards").click()
        page.wait_for_timeout(200)

        page.get_by_role("button", name="Agent 2: 4-Col Matrix").click()
        page.wait_for_timeout(350)
        page.screenshot(path=str(frames_dir / "10_demo_04_agent2_matrix.png"))

        page.get_by_role("button", name="Agent 3: IEEE CoT & Audit").click()
        page.wait_for_timeout(350)
        page.screenshot(path=str(frames_dir / "11_demo_05_agent3_cot.png"))

        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(300)
        page.screenshot(path=str(frames_dir / "12_demo_06_agent3_log.png"))

        page.evaluate("window.scrollTo(0, 400)")
        page.get_by_role("button", name="Zero-Shot vs. HexScholar").click()
        page.wait_for_timeout(350)
        page.screenshot(path=str(frames_dir / "13_demo_07_zeroshot.png"))

        page.evaluate("window.scrollTo(0, 0)")
        page.get_by_role("button", name="Prompt Library (5)").click()
        page.wait_for_timeout(350)
        page.get_by_text("Stage 4 — Agent 3").click()
        page.wait_for_timeout(300)
        page.screenshot(path=str(frames_dir / "14_demo_08_prompts.png"))

        page.get_by_role("button", name="CS-12 Evaluation").click()
        page.wait_for_timeout(450)
        page.screenshot(path=str(frames_dir / "15_demo_09_benchmark.png"))
        print("Captured all 9 live polished 1080p dashboard frames")

        # 3. Capture all 10 Reveal.js v6 Slides (with all fragments revealed & transitions settled)
        page.goto(SLIDES_HTML.as_uri(), wait_until="networkidle")
        page.wait_for_timeout(700)
        slide_scene_map = [
            (0, "01_slide_01_title"),
            (1, "02_slide_02_problem"),
            (2, "03_slide_03_architecture"),
            (3, "04_slide_04_prompts"),
            (4, "05_slide_05_code"),
            (5, "06_slide_06_stack"),
            (6, "16_slide_07_ui_preview"),
            (7, "17_slide_08_progression"),
            (8, "18_slide_09_stress"),
            (9, "19_slide_10_conclusion"),
        ]
        for idx, sid in slide_scene_map:
            page.evaluate(f"() => Reveal.slide({idx}, 0, 99)")
            page.wait_for_timeout(900)
            page.screenshot(path=str(frames_dir / f"{sid}.png"))
        print("Captured all 10 Reveal.js v6 1080p slide frames")

        browser.close()


def render_silent_mp4(frames_dir: Path, clips_dir: Path) -> float:
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    clips_dir.mkdir(parents=True, exist_ok=True)
    clip_lines: list[str] = []

    for scene in SCENES:
        img = frames_dir / f"{scene.scene_id}.png"
        clip = clips_dir / f"{scene.scene_id}.mp4"
        dur = float(scene.duration_sec)
        cmd = [
            ffmpeg_exe,
            "-y",
            "-loop", "1",
            "-framerate", "30",
            "-i", str(img),
            "-t", f"{dur:.2f}",
            "-an",  # Strictly silent (no audio track) so presenter can record own voice cleanly
            "-vf", (
                f"scale=1920:1080:force_original_aspect_ratio=decrease,"
                f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2,"
                f"fade=t=in:st=0:d=0.35,fade=t=out:st={max(0.5, dur - 0.35):.2f}:d=0.35,"
                f"format=yuv420p"
            ),
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "19",
            "-movflags", "+faststart",
            str(clip),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        clip_lines.append(f"file '{str(clip).replace(chr(92), '/')}'")

    concat_txt = clips_dir / "concat.txt"
    concat_txt.write_text("\n".join(clip_lines), encoding="utf-8")
    subprocess.run(
        [
            ffmpeg_exe,
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_txt),
            "-c", "copy",
            "-an",
            "-movflags", "+faststart",
            str(OUTPUT_MP4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    res = subprocess.run([ffmpeg_exe, "-i", str(OUTPUT_MP4)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    for line in res.stderr.splitlines():
        if "Duration:" in line:
            part = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = part.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return float(sum(s.duration_sec for s in SCENES))


def write_cue_sheet() -> None:
    def fmt(sec: int) -> str:
        return f"{sec // 60:02d}:{sec % 60:02d}"

    total = sum(s.duration_sec for s in SCENES)
    lines = [
        "# HexScholar — Sessiz Video Seslendirme Zaman Çizelgesi (Voiceover Cue Sheet)",
        "",
        f"- **Video Dosyası:** `docs/HexScholar_Presentation_Silent.mp4` (**{fmt(total)}** · 1080p Full HD · **Sessiz / Audio Track Yok**)",
        "- **Kullanım:** Videoyu CapCut, Clipchamp, Premiere veya OBS'e atıp mikrofonla aşağıdaki zaman aralıklarına göre kendi sesini doğrudan üstüne kaydedebilirsin.",
        "",
        "| Zaman Aralığı | Süre | Sahne | Ne Anlatmalısın? |",
        "| :--- | :---: | :--- | :--- |",
    ]
    cursor = 0
    for s in SCENES:
        end = cursor + s.duration_sec
        lines.append(f"| `{fmt(cursor)} – {fmt(end)}` | {s.duration_sec}s | **{s.title}** | {s.cue_notes} |")
        cursor = end

    CUE_SHEET_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote voiceover cue sheet -> {CUE_SHEET_MD}")


def main() -> None:
    if TMP_DIR.exists():
        shutil.rmtree(TMP_DIR)
    frames_dir = TMP_DIR / "frames"
    clips_dir = TMP_DIR / "clips"

    capture_all_frames(frames_dir)
    dur = render_silent_mp4(frames_dir, clips_dir)
    write_cue_sheet()
    shutil.rmtree(TMP_DIR, ignore_errors=True)

    size_mb = OUTPUT_MP4.stat().st_size / (1024 * 1024)
    print(f"SILENT_VIDEO_READY -> {OUTPUT_MP4}")
    print(f"Duration: {int(dur // 60)}m {int(dur % 60):02d}s ({dur:.1f}s) | Size: {size_mb:.2f} MB | Audio: NONE (Silent)")


if __name__ == "__main__":
    main()
