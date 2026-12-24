"""Master Abdurrahman's 19 voice recordings (Çeltik Sk. 12–30) and assemble final 1080p MP4.

Exact 1:1 Mapping (zero slide mix-up):
  12 -> Slide 1  (Title & Introduction)
  13 -> Slide 2  (Problem & 3 Flaws)
  14 -> Slide 3  (3-Agent Architecture + Guardrail)
  15 -> Slide 4  (SE421 Prompt Engineering Methods)
  16 -> Slide 5  (Inside Agent 1 & Guardrail Code)
  17 -> Slide 6  (Tech Stack & Live Demo Transition)
  18 -> Demo 1   (Workbench & CS-12 Presets)
  19 -> Demo 2   (Agent 1 [M -> D -> R] & Fallback Badges)
  20 -> Demo 3   (Agent 1 Raw JSON View)
  21 -> Demo 4   (Agent 2 4-Column Comparative Matrix)
  22 -> Demo 5   (Agent 3 IEEE CoT & 1-Semester Research Gaps)
  23 -> Demo 6   (Programmatic Grounding Guardrail Log)
  24 -> Demo 7   (Zero-Shot vs. HexScholar Comparison)
  25 -> Demo 8   (Validated Prompt Engineering Library)
  26 -> Demo 9   (CS-12 Benchmark Dashboard)
  27 -> Slide 7  (Dashboard Showcase Summary)
  28 -> Slide 8  (CS-12 Quantitative Prompt Progression)
  29 -> Slide 9  (Subfield Accuracy, Stress Test & P10 Error Analysis)
  30 -> Slide 10 (Conclusion & Future Work)
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parents[1]
DOWNLOADS_DIR = Path(r"C:\Users\rahma\Downloads")
SLIDES_HTML = ROOT_DIR / "docs" / "HexScholar_Slides.html"
TMP_DIR = ROOT_DIR / "docs" / "video_tmp_final"
OUTPUT_MP4 = ROOT_DIR / "docs" / "HexScholar_Final_Presentation_With_My_Voice.mp4"
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
DASHBOARD_URL = "http://localhost:3000"

SCENE_MAP: list[tuple[int, str, str]] = [
    (12, "01_slide_01_title", "Slide 1: Title & Introduction"),
    (13, "02_slide_02_problem", "Slide 2: Problem & 3 Flaws"),
    (14, "03_slide_03_architecture", "Slide 3: 3-Agent Architecture"),
    (15, "04_slide_04_prompts", "Slide 4: SE421 Prompt Methods"),
    (16, "05_slide_05_code", "Slide 5: Agent 1 JSON & Guardrail Code"),
    (17, "06_slide_06_stack", "Slide 6: Tech Stack & Demo Intro"),
    (18, "07_demo_01_workbench", "Live Demo 1: Workbench & Presets"),
    (19, "08_demo_02_agent1_cards", "Live Demo 2: Agent 1 [M->D->R] Cards"),
    (20, "09_demo_03_agent1_json", "Live Demo 3: Agent 1 Raw JSON"),
    (21, "10_demo_04_agent2_matrix", "Live Demo 4: Agent 2 4-Col Matrix"),
    (22, "11_demo_05_agent3_cot", "Live Demo 5: Agent 3 CoT & Gaps"),
    (23, "12_demo_06_agent3_log", "Live Demo 6: Grounding Guardrail Log"),
    (24, "13_demo_07_zeroshot", "Live Demo 7: Zero-Shot vs HexScholar"),
    (25, "14_demo_08_prompts", "Live Demo 8: Prompt Library"),
    (26, "15_demo_09_benchmark", "Live Demo 9: CS-12 Evaluation UI"),
    (27, "16_slide_07_ui_preview", "Slide 7: Dashboard Showcase Summary"),
    (28, "17_slide_08_progression", "Slide 8: CS-12 Prompt Progression"),
    (29, "18_slide_09_stress", "Slide 9: Subfield, Stress Test & P10"),
    (30, "19_slide_10_conclusion", "Slide 10: Conclusion & Future Work"),
]


def find_voice_files() -> dict[int, Path]:
    found: dict[int, Path] = {}
    for f in DOWNLOADS_DIR.iterdir():
        m = re.search(r"eltik.*?(\d+)\.m4a", f.name, re.IGNORECASE)
        if m:
            num = int(m.group(1))
            if 12 <= num <= 30:
                found[num] = f
    missing = [n for n in range(12, 31) if n not in found]
    if missing:
        raise FileNotFoundError(f"Missing voice recordings in Downloads: {missing}")
    return found


def probe_duration(ffmpeg_exe: str, media_path: Path) -> float:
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
    raise RuntimeError(f"Could not probe duration for {media_path}")


def master_audio_clips(ffmpeg_exe: str, voice_files: dict[int, Path], audio_dir: Path) -> dict[int, tuple[Path, float]]:
    audio_dir.mkdir(parents=True, exist_ok=True)
    mastered: dict[int, tuple[Path, float]] = {}

    for num, scene_id, label in SCENE_MAP:
        src = voice_files[num]
        out_wav = audio_dir / f"{scene_id}_clean.wav"

        # Studio voice cleanup:
        #  1. highpass 80Hz (remove rumble)
        #  2. gentle afftdn noise reduction (-25dB floor)
        #  3. trim dead air at start & end ONLY (threshold -42dB)
        #  4. YouTube broadcast loudness norm (-16 LUFS)
        #  5. crisp 1000ms (1.0s) lead-in silence before speaking + 350ms breath tail
        af_chain = (
            "highpass=f=80,"
            "afftdn=nf=-25,"
            "silenceremove=start_periods=1:start_duration=0.04:start_threshold=-42dB,"
            "areverse,silenceremove=start_periods=1:start_duration=0.04:start_threshold=-42dB,areverse,"
            "loudnorm=I=-16:TP=-1.5:LRA=11,"
            "adelay=1000|1000,"
            "apad=pad_dur=0.35"
        )
        subprocess.run(
            [
                ffmpeg_exe,
                "-y",
                "-i", str(src),
                "-vn",
                "-af", af_chain,
                "-ar", "44100",
                "-ac", "2",
                str(out_wav),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        dur = probe_duration(ffmpeg_exe, out_wav)
        # Safety fallback if silence trim somehow trimmed too much (e.g. very quiet recording)
        raw_dur = probe_duration(ffmpeg_exe, src)
        if dur < raw_dur * 0.5:
            safe_af = "highpass=f=80,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11,adelay=1000|1000,apad=pad_dur=0.35"
            subprocess.run(
                [ffmpeg_exe, "-y", "-i", str(src), "-vn", "-af", safe_af, "-ar", "44100", "-ac", "2", str(out_wav)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            dur = probe_duration(ffmpeg_exe, out_wav)

        mastered[num] = (out_wav, dur)
        print(f"Mastered audio #{num:02d} -> {scene_id} ({raw_dur:.2f}s -> {dur:.2f}s) | {label}")

    return mastered


def capture_19_frames(frames_dir: Path) -> None:
    frames_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME_PATH, headless=True)
        ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        page = ctx.new_page()

        # 1. Capture 9 Live Polished shadcn/ui Dashboard Frames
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
        print("Captured 9 live polished 1080p UI frames")

        # 2. Capture 10 Reveal.js v6 Slide Frames (hide nav arrows in video + all fragments settled)
        page.goto(SLIDES_HTML.as_uri(), wait_until="networkidle")
        page.wait_for_timeout(700)
        page.evaluate("() => Reveal.configure({ controls: false })")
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
            page.wait_for_timeout(950)
            page.screenshot(path=str(frames_dir / f"{sid}.png"))
        print("Captured 10 Reveal.js v6 1080p slide frames")

        browser.close()


def assemble_final_mp4(
    ffmpeg_exe: str,
    frames_dir: Path,
    mastered_audio: dict[int, tuple[Path, float]],
    clips_dir: Path,
) -> tuple[float, list[tuple[str, str, float, float]]]:
    clips_dir.mkdir(parents=True, exist_ok=True)
    clip_lines: list[str] = []
    timeline: list[tuple[str, str, float, float]] = []
    cursor = 0.0

    for num, scene_id, label in SCENE_MAP:
        img = frames_dir / f"{scene_id}.png"
        aud_wav, dur = mastered_audio[num]
        clip = clips_dir / f"{scene_id}.mp4"

        vf = (
            f"scale=1920:1080:force_original_aspect_ratio=decrease,"
            f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2,"
            f"fade=t=in:st=0:d=0.30,fade=t=out:st={max(0.4, dur - 0.30):.2f}:d=0.30,"
            f"format=yuv420p"
        )
        subprocess.run(
            [
                ffmpeg_exe,
                "-y",
                "-loop", "1",
                "-framerate", "30",
                "-i", str(img),
                "-i", str(aud_wav),
                "-t", f"{dur:.3f}",
                "-vf", vf,
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-crf", "19",
                "-c:a", "aac",
                "-b:a", "192k",
                "-ar", "44100",
                "-ac", "2",
                "-movflags", "+faststart",
                str(clip),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        clip_lines.append(f"file '{str(clip).replace(chr(92), '/')}'")
        timeline.append((f"Çeltik Sk. {num}", label, cursor, cursor + dur))
        cursor += dur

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
            "-movflags", "+faststart",
            str(OUTPUT_MP4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    final_dur = probe_duration(ffmpeg_exe, OUTPUT_MP4)
    return final_dur, timeline


def main() -> None:
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    if TMP_DIR.exists():
        shutil.rmtree(TMP_DIR)

    voice_files = find_voice_files()
    mastered = master_audio_clips(ffmpeg_exe, voice_files, TMP_DIR / "audio")
    capture_19_frames(TMP_DIR / "frames")
    final_dur, timeline = assemble_final_mp4(ffmpeg_exe, TMP_DIR / "frames", mastered, TMP_DIR / "clips")
    shutil.rmtree(TMP_DIR, ignore_errors=True)

    size_mb = OUTPUT_MP4.stat().st_size / (1024 * 1024)
    print("\n=== FINAL SYNCED TIMELINE ===")
    for clip_name, label, s, e in timeline:
        print(f"  {int(s//60):02d}:{int(s%60):02d} - {int(e//60):02d}:{int(e%60):02d} | {clip_name:14s} -> {label}")
    print(f"\nFINAL_USER_VOICE_MP4 -> {OUTPUT_MP4}")
    print(f"Duration: {int(final_dur // 60)}m {int(final_dur % 60):02d}s ({final_dur:.2f}s) | Size: {size_mb:.2f} MB")
    assert 300.0 <= final_dur <= 600.0, f"Duration {final_dur:.1f}s outside 5-10 min requirement!"
    print("DURATION_WITHIN_5_TO_10_MIN_PASSED")


if __name__ == "__main__":
    main()
