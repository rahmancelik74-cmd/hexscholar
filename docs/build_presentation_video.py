"""Generate a 1080p HD narrated 6-to-7 minute presentation + live demo video for HexScholar.

Uses:
  - Installed Google Chrome via Playwright (no extra browser download required)
  - Microsoft Edge Neural TTS (en-US-AndrewNeural) for crisp presenter narration
  - FFmpeg (via imageio-ffmpeg) to encode YouTube-ready H.264 MP4 (1920x1080, AAC 192k)

Output:
  docs/HexScholar_Presentation_Video.mp4
"""

from __future__ import annotations

import asyncio
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

import edge_tts
import imageio_ffmpeg
from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parents[1]
SLIDES_HTML = ROOT_DIR / "docs" / "HexScholar_Slides.html"
TMP_DIR = ROOT_DIR / "docs" / "video_tmp"
OUTPUT_MP4 = ROOT_DIR / "docs" / "HexScholar_Presentation_Video.mp4"
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
DASHBOARD_URL = "http://localhost:3000"
VOICE = "en-US-AndrewNeural"


@dataclass
class Scene:
    scene_id: str
    narration: str


SCENES: list[Scene] = [
    Scene(
        "01_slide_title",
        (
            "Hello Professor Rohani and welcome to my SE421 Prompt Engineering final project presentation. "
            "My name is Abdurrahman Celik, student ID 220201003, from the Faculty of Engineering and Natural Sciences "
            "at Uskudar University. Today I am presenting HexScholar: A Multi-Agent Academic Research and Methodology "
            "Synthesis System Using Structured Prompt Engineering."
        ),
    ),
    Scene(
        "02_slide_problem",
        (
            "Let us begin with the problem motivation. Conducting a systematic literature review requires engineering "
            "students and researchers to manually screen dozens of scientific paper abstracts in order to compare "
            "methodologies, dataset sizes, evaluation metrics, and limitations. While general-purpose Large Language "
            "Models are commonly used to speed up reading, naive single-prompt zero-shot queries fail in three critical ways. "
            "First, they generate unstructured, overly verbose paragraphs that are difficult to compare side-by-side. "
            "Second, they quietly omit crucial engineering parameters such as sample size, GPU hardware, or inference latency. "
            "And third, they suffer from metric hallucination, where the model fabricates plausible accuracy numbers or "
            "statistics drawn from pre-training memory rather than the supplied abstract. HexScholar directly addresses "
            "all three flaws through structured prompt engineering and programmatic verification."
        ),
    ),
    Scene(
        "03_slide_architecture",
        (
            "Here is the system architecture of HexScholar. Instead of relying on a single fragile prompt, HexScholar "
            "orchestrates a sequential three-agent task-chaining pipeline backed by a deterministic FastAPI and Pydantic "
            "verification layer. Raw scientific abstracts enter through our Next.js dashboard. Agent 1 extracts structured "
            "experimental records using the Five-Step Prompt Framework, an intermediary shorthand language, and few-shot "
            "templates. Before data moves downstream, our programmatic safety and grounding guardrail cross-checks every "
            "extracted number, dataset, and latency claim directly against the original source abstract, automatically "
            "sanitizing any ungrounded claim to Not Explicitly Stated. Agent 2 then converts the verified JSON into a "
            "standardized four-column Markdown comparison matrix, and Agent 3 performs a critical peer review and proposes "
            "feasible one-semester research gaps."
        ),
    ),
    Scene(
        "04_slide_prompts",
        (
            "Our prompt engineering methodology follows a validated five-stage progression taught in SE421. "
            "In Agent 1, we introduce an intermediary shorthand language formatted as Method, arrow, Dataset, arrow, Result. "
            "This forces the model to perform canonical structural compression prior to emitting strict JSON. We pair this "
            "with two contrasting few-shot examples: one paper containing complete hardware latency and sample size, and a "
            "second paper where both fields are absent, explicitly demonstrating the mandatory Not Explicitly Stated fallback. "
            "Agent 2 applies formatting constraints and audience adaptation tailored to senior undergraduate engineering students. "
            "Finally, Agent 3 uses dual role assignment—acting simultaneously as an IEEE Transactions Peer Reviewer and an "
            "Undergraduate Thesis Advisor—executing a four-step Chain-of-Thought process."
        ),
    ),
    Scene(
        "05_slide_demo_intro",
        (
            "Now let us walk through a live demonstration of the working HexScholar full-stack web application. "
            "The backend is implemented in Python 3.12 with FastAPI and Pydantic v2, supporting live Google Gemini API, "
            "OpenAI GPT-4o API, and an interactive deterministic demo engine so anyone can test the system immediately "
            "without exposing API keys. The frontend is built with Next.js 15, TypeScript, and Tailwind CSS."
        ),
    ),
    Scene(
        "06_demo_workbench",
        (
            "Here is the live HexScholar 3-Agent Workbench running on localhost port 3000. At the top, users can load "
            "curated presets from our 12-paper Computer Science benchmark across four subfields, or paste any custom paper "
            "abstracts. Currently loaded is the NLP and Retrieval-Augmented LLMs preset containing three papers: "
            "P1 CiteGuard-RAG, P2 SparseLoRA, and P3 SchemaPrompt. Notice that P1 and P3 omit hardware inference latency, "
            "while P2 omits exact sample size, making this an ideal live test of our anti-hallucination fallbacks."
        ),
    ),
    Scene(
        "07_demo_agent1_cards",
        (
            "After clicking Run HexScholar 3-Agent Synthesis, the telemetry strip immediately confirms three papers "
            "synthesized, 100 percent valid Agent 1 JSON schema, a 100 percent grounding score with zero hallucinations, "
            "and three verified capstone research gaps. Inside the Agent 1 view, each paper begins with its compact "
            "Method-to-Dataset-to-Result shorthand chain. Notice the amber Fallback Flagged badges: Agent 1 accurately "
            "extracted 14,500 queries and 84.6 percent F1-score for P1, while cleanly marking hardware latency as "
            "Not Explicitly Stated rather than inventing a number."
        ),
    ),
    Scene(
        "08_demo_agent1_json",
        (
            "Students and developers can also click Inspect Raw JSON to audit the exact Pydantic-validated payload "
            "passed from Agent 1 to Agent 2. Every field—methodology, dataset, sample size, evaluation metrics, hardware "
            "latency, limitations, and missing fields flagged—conforms strictly to our machine-readable schema, and the "
            "entire report can be exported with one click as Markdown or JSON."
        ),
    ),
    Scene(
        "09_demo_agent2_matrix",
        (
            "Switching to the Agent 2 Comparative Matrix tab, we see how HexScholar eliminates narrative bloat. "
            "All three papers are aligned into four standardized engineering columns: Paper and Core Methodology, "
            "Dataset and Scale, Key Metrics and Results, and Limitations and Algorithmic Trade-offs. Beneath the table, "
            "Agent 2 synthesizes cross-paper engineering insights—for example, highlighting that two out of three papers "
            "omit runtime latency, preventing direct deployment cost comparisons without custom profiling."
        ),
    ),
    Scene(
        "10_demo_agent3_cot",
        (
            "Next, in the Agent 3 tab, our dual-role IEEE Peer Reviewer and Thesis Advisor presents its four-step "
            "Chain-of-Thought verification trace alongside a green AUDIT PASS 100 percent badge. Based strictly on "
            "verified limitations and omitted evaluation axes, Agent 3 formulates concrete, feasible one-semester "
            "undergraduate research gaps—such as standardized accuracy-versus-latency Pareto benchmarking on consumer GPUs, "
            "each citing the exact input paper IDs, suggested methodology, target dataset, and expected metric."
        ),
    ),
    Scene(
        "11_demo_agent3_log",
        (
            "Scrolling down inside Agent 3 reveals the Programmatic Grounding Guardrail Log. Every extracted parameter "
            "across all papers is individually audited against the raw source abstract and tagged as VERIFIED, "
            "FALLBACK CORRECT, or HALLUCINATION FLAGGED, ensuring complete transparency and auditability."
        ),
    ),
    Scene(
        "12_demo_zeroshot_compare",
        (
            "To demonstrate the tangible value of structured prompt engineering, HexScholar includes a live Zero-Shot "
            "versus HexScholar side-by-side comparison tab. On the left, a naive zero-shot prompt produces vague narrative "
            "paragraphs that drop sample sizes and latency constraints and suggest generic future work. On the right, "
            "HexScholar delivers strict shorthand extraction, an aligned four-column matrix, and grounded capstone gaps."
        ),
    ),
    Scene(
        "13_demo_prompt_library",
        (
            "In the Prompt Library tab, users can inspect and copy all five documented prompt stages—progressing from "
            "Stage 0 Naive Zero-Shot and Stage 1 Five-Step Framework through Stage 2 Agent 1, Stage 3 Agent 2, and "
            "Stage 4 Agent 3—viewing the exact system prompt, user template, techniques applied, and measured impact."
        ),
    ),
    Scene(
        "14_demo_benchmark_ui",
        (
            "Finally, the CS-12 Evaluation tab visualizes our quantitative benchmark results directly inside the dashboard, "
            "displaying headline accuracy metrics, stage-by-stage progression bars, and a per-paper field extraction "
            "scorecard across all 12 Computer Science papers."
        ),
    ),
    Scene(
        "15_slide_eval_progression",
        (
            "Returning to our slides to summarize the quantitative evaluation: we built the CS-12 benchmark containing "
            "12 abstracts across four CS subfields with 14 deliberately absent parameters. As shown in Figure 2, moving "
            "from Tier 0 Zero-Shot to Tier 1 Five-Step increases JSON schema compliance from zero to 100 percent, while "
            "adding Agent 1's few-shot negative constraints raises missing-field fallback accuracy to 92.9 percent. "
            "Completing the pipeline with Agent 3 and the programmatic guardrail brings hallucination detection recall to 100 percent."
        ),
    ),
    Scene(
        "16_slide_domain_stress",
        (
            "Figure 3 presents two key findings. On the left, HexScholar achieved 100 percent field extraction accuracy "
            "on NLP, Computer Vision, and Graph ML subfields, and 86.7 percent on Edge AI and Systems—yielding 96.67 percent "
            "overall accuracy. Our error analysis on Paper P10 revealed an insightful edge case where the phrase 64k tokens "
            "denoted a context-window length rather than a dataset sample size, confirming why combining semantic LLM "
            "prompting with deterministic numeric guardrails outperforms either method alone. On the right, in our adversarial "
            "stress test injecting 24 fabricated metrics and GPU latencies across all 12 papers, the guardrail caught "
            "24 out of 24 hallucinations with 100 percent recall, 100 percent precision, and zero false positives."
        ),
    ),
    Scene(
        "17_slide_conclusion",
        (
            "In conclusion, HexScholar fulfills every objective of our midterm proposal: delivering a working full-stack "
            "multi-agent dashboard, a validated five-stage prompt library, and a reproducible CS-12 evaluation achieving "
            "96.7 percent extraction accuracy, 100 percent JSON compliance, 92.9 percent fallback discipline, and 24 out of 24 "
            "adversarial hallucinations caught. In future work, we plan to expand HexScholar to ingest full-text arXiv PDFs, "
            "run multi-model consensus audits across Gemini, GPT-4o, and open-weights models, and export directly to LaTeX "
            "and BibTeX. Thank you very much for watching!"
        ),
    ),
]


def capture_all_frames(frames_dir: Path) -> None:
    frames_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME_PATH, headless=True)
        context = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        page = context.new_page()

        # 1. Capture Slides 1-5 & 6-8 from HexScholar_Slides.html
        page.goto(SLIDES_HTML.as_uri(), wait_until="networkidle")
        page.wait_for_timeout(400)

        slide_scene_map = {
            0: "01_slide_title",
            1: "02_slide_problem",
            2: "03_slide_architecture",
            3: "04_slide_prompts",
            4: "05_slide_demo_intro",
            5: "15_slide_eval_progression",
            6: "16_slide_domain_stress",
            7: "17_slide_conclusion",
        }
        for idx in range(8):
            if idx > 0:
                page.keyboard.press("ArrowRight")
                page.wait_for_timeout(250)
            out = frames_dir / f"{slide_scene_map[idx]}.png"
            page.screenshot(path=str(out))
            print(f"Captured slide {idx+1} -> {out.name}")

        # 2. Capture Live Interactive Dashboard at http://localhost:3000
        page.goto(DASHBOARD_URL, wait_until="networkidle")
        page.wait_for_timeout(700)
        page.screenshot(path=str(frames_dir / "06_demo_workbench.png"))
        print("Captured live workbench -> 06_demo_workbench.png")

        # Run 3-Agent Synthesis
        page.get_by_role("button", name="Run HexScholar 3-Agent Synthesis").click()
        page.get_by_text("Papers Synthesized").wait_for(timeout=15000)
        page.wait_for_timeout(500)
        page.evaluate("window.scrollTo(0, 420)")
        page.wait_for_timeout(300)
        page.screenshot(path=str(frames_dir / "07_demo_agent1_cards.png"))
        print("Captured Agent 1 cards -> 07_demo_agent1_cards.png")

        # Inspect Raw JSON
        page.get_by_role("button", name="Inspect Raw JSON").click()
        page.wait_for_timeout(350)
        page.screenshot(path=str(frames_dir / "08_demo_agent1_json.png"))
        print("Captured Agent 1 JSON -> 08_demo_agent1_json.png")
        page.get_by_role("button", name="Structured Cards").click()
        page.wait_for_timeout(200)

        # Agent 2: 4-Col Matrix
        page.get_by_role("button", name="Agent 2: 4-Col Matrix").click()
        page.wait_for_timeout(400)
        page.screenshot(path=str(frames_dir / "09_demo_agent2_matrix.png"))
        print("Captured Agent 2 matrix -> 09_demo_agent2_matrix.png")

        # Agent 3: IEEE CoT & Audit
        page.get_by_role("button", name="Agent 3: IEEE CoT & Audit").click()
        page.wait_for_timeout(400)
        page.screenshot(path=str(frames_dir / "10_demo_agent3_cot.png"))
        print("Captured Agent 3 CoT -> 10_demo_agent3_cot.png")

        # Scroll down to Programmatic Grounding Guardrail Log
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(350)
        page.screenshot(path=str(frames_dir / "11_demo_agent3_log.png"))
        print("Captured Agent 3 audit log -> 11_demo_agent3_log.png")

        # Zero-Shot vs HexScholar
        page.evaluate("window.scrollTo(0, 420)")
        page.get_by_role("button", name="Zero-Shot vs. HexScholar").click()
        page.wait_for_timeout(400)
        page.screenshot(path=str(frames_dir / "12_demo_zeroshot_compare.png"))
        print("Captured Zero-Shot compare -> 12_demo_zeroshot_compare.png")

        # Prompt Library Tab -> Stage 4 Agent 3
        page.evaluate("window.scrollTo(0, 0)")
        page.get_by_role("button", name="Prompt Library (5)").click()
        page.wait_for_timeout(400)
        page.get_by_text("Stage 4 — Agent 3").click()
        page.wait_for_timeout(350)
        page.screenshot(path=str(frames_dir / "13_demo_prompt_library.png"))
        print("Captured Prompt Library -> 13_demo_prompt_library.png")

        # CS-12 Evaluation Tab
        page.get_by_role("button", name="CS-12 Evaluation").click()
        page.wait_for_timeout(500)
        page.screenshot(path=str(frames_dir / "14_demo_benchmark_ui.png"))
        print("Captured CS-12 Evaluation -> 14_demo_benchmark_ui.png")

        browser.close()


async def synthesize_all_audio(audio_dir: Path) -> None:
    audio_dir.mkdir(parents=True, exist_ok=True)
    fallback_voices = [VOICE, "en-US-ChristopherNeural", "en-US-GuyNeural"]
    for scene in SCENES:
        out_mp3 = audio_dir / f"{scene.scene_id}.mp3"
        if out_mp3.exists() and out_mp3.stat().st_size > 2000:
            print(f"Reusing cached audio -> {out_mp3.name}")
            continue
        last_err = None
        for attempt in range(5):
            voice_to_use = fallback_voices[attempt % len(fallback_voices)]
            try:
                comm = edge_tts.Communicate(scene.narration, voice=voice_to_use, rate="-3%")
                await comm.save(str(out_mp3))
                if out_mp3.exists() and out_mp3.stat().st_size > 2000:
                    print(f"Synthesized audio ({voice_to_use}) -> {out_mp3.name}")
                    break
            except Exception as exc:
                last_err = exc
                wait_s = 2.0 * (attempt + 1)
                print(f"Retry {attempt + 1}/5 for {scene.scene_id} after error ({exc}); waiting {wait_s:.0f}s...")
                await asyncio.sleep(wait_s)
        else:
            raise RuntimeError(f"Failed TTS for {scene.scene_id}: {last_err}")
        await asyncio.sleep(1.2)


def probe_duration_seconds(ffmpeg_exe: str, media_path: Path) -> float:
    res = subprocess.run(
        [ffmpeg_exe, "-i", str(media_path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    for line in res.stderr.splitlines():
        if "Duration:" in line:
            part = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = part.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 10.0


def render_final_video(frames_dir: Path, audio_dir: Path, clips_dir: Path) -> float:
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    clips_dir.mkdir(parents=True, exist_ok=True)
    concat_file = clips_dir / "concat.txt"
    clip_lines: list[str] = []
    total_seconds = 0.0

    for scene in SCENES:
        img = frames_dir / f"{scene.scene_id}.png"
        aud = audio_dir / f"{scene.scene_id}.mp3"
        clip = clips_dir / f"{scene.scene_id}.mp4"
        dur = probe_duration_seconds(ffmpeg_exe, aud) + 0.85
        total_seconds += dur

        cmd = [
            ffmpeg_exe,
            "-y",
            "-loop", "1",
            "-framerate", "30",
            "-i", str(img),
            "-i", str(aud),
            "-t", f"{dur:.2f}",
            "-vf", f"scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fade=t=in:st=0:d=0.35,fade=t=out:st={max(0.5, dur - 0.35):.2f}:d=0.35,format=yuv420p",
            "-af", "apad",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "20",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "44100",
            "-ac", "2",
            "-movflags", "+faststart",
            str(clip),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        safe_path = str(clip).replace("\\", "/")
        clip_lines.append(f"file '{safe_path}'")
        print(f"Encoded clip {scene.scene_id}.mp4 ({dur:.1f}s)")

    concat_file.write_text("\n".join(clip_lines), encoding="utf-8")
    subprocess.run(
        [
            ffmpeg_exe,
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_file),
            "-c", "copy",
            "-movflags", "+faststart",
            str(OUTPUT_MP4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    final_dur = probe_duration_seconds(ffmpeg_exe, OUTPUT_MP4)
    return final_dur


def main() -> None:
    frames_dir = TMP_DIR / "frames"
    audio_dir = TMP_DIR / "audio"
    clips_dir = TMP_DIR / "clips"

    expected_frames = [frames_dir / f"{s.scene_id}.png" for s in SCENES]
    if all(f.exists() and f.stat().st_size > 5000 for f in expected_frames):
        print("=== Step 1: Reusing all 17 cached 1080p frames ===")
    else:
        print("=== Step 1: Capturing 1080p slides & live dashboard screenshots ===")
        capture_all_frames(frames_dir)

    print("=== Step 2: Generating Neural TTS presenter narration ===")
    asyncio.run(synthesize_all_audio(audio_dir))

    print("=== Step 3: Encoding & concatenating 1080p MP4 video ===")
    final_dur = render_final_video(frames_dir, audio_dir, clips_dir)
    size_mb = OUTPUT_MP4.stat().st_size / (1024 * 1024)
    mins = int(final_dur // 60)
    secs = int(final_dur % 60)
    print(f"SUCCESS -> {OUTPUT_MP4}")
    print(f"Duration: {mins}m {secs:02d}s ({final_dur:.1f}s) | Size: {size_mb:.2f} MB")


if __name__ == "__main__":
    main()
