#!/usr/bin/env python3
"""
AVL-40 — Assemble English alternate track over French mix.

Places rate-adapted EN dialogue blocks on the picture timeline against the
original French mix (U1 alternate-track path). Exports:
  - dual-audio deliverable (FR bed + EN alt track)
  - EN-only track @ 44.1 kHz
  - optional monitor mix (FR+EN) @ 44.1 kHz for QC

Proxy practice: ~60s source. Leo target duration ~17:17 remains deferred.
French bed exported source-limited at 16 kHz (Leo baseline); EN TTS at 44.1 kHz.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE = "2025-01-14"
EN_SR = 44100
FR_SR = 16000  # Leo source-limited bed
LEO_TARGET_DURATION_S = 17 * 60 + 17  # ~17:17 evidence target

SOURCE_VIDEO = ROOT / "assets" / "source" / "proxy_fr_youtube_short_story.mp4"
ADAPTIVE = ROOT / "corpus" / "tts" / "adaptive_rates_latest.json"
WINDOWS = ROOT / "corpus" / "v4_timing_boundary_correction" / "timing_windows.json"
RATE_LOG = ROOT / "corpus" / "tts" / "block_rate_log_264_latest.json"
OUT_DIR = ROOT / "assets" / "s7" / "assembly" / f"alternate_track_{DATE}"
OUT_CORPUS = ROOT / "corpus" / "assembly"
MANIFEST = ROOT / "corpus" / "manifest.json"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, capture_output=True)


def apply_rate(src: Path, dst: Path, rate: float) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if abs(rate - 1.0) < 1e-6:
        # Resample to EN_SR even at 1.0x
        run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(src),
                "-af",
                f"aresample={EN_SR}",
                "-ar",
                str(EN_SR),
                "-ac",
                "1",
                str(dst),
            ]
        )
        return
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(src),
            "-af",
            f"atempo={rate:.6f},aresample={EN_SR}",
            "-ar",
            str(EN_SR),
            "-ac",
            "1",
            str(dst),
        ]
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="AVL-40 assemble EN alternate track")
    parser.add_argument("--skip-ready-check", action="store_true")
    parser.add_argument(
        "--en-gain-db",
        type=float,
        default=0.0,
        help="Gain applied to EN track in monitor mix (dB)",
    )
    args = parser.parse_args()

    if not args.skip_ready_check:
        r = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "check_assembly_ready.py")],
            cwd=str(ROOT),
        )
        if r.returncode != 0:
            return r.returncode

    if not SOURCE_VIDEO.exists():
        print(f"FAIL: missing source video {SOURCE_VIDEO}", file=sys.stderr)
        return 1
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("FAIL: ffmpeg/ffprobe required", file=sys.stderr)
        return 1

    adaptive = load_json(ADAPTIVE)
    windows = {w["block_id"]: w for w in load_json(WINDOWS).get("windows") or []}
    blocks = adaptive.get("blocks") or []
    if not blocks:
        print("FAIL: no adaptive rate blocks", file=sys.stderr)
        return 1

    picture_duration_s = ffprobe_duration(SOURCE_VIDEO)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_CORPUS.mkdir(parents=True, exist_ok=True)
    work = OUT_DIR / "_work"
    work.mkdir(parents=True, exist_ok=True)

    placed: list[dict] = []
    filter_parts: list[str] = []
    amix_inputs: list[str] = []
    input_args: list[str] = []

    # Pre-scan fitted ends so EN canvas covers overflow spill past picture end
    # (AVL-45: avoid program-end silent truncation via anullsrc/-shortest).
    max_fitted_end_s = picture_duration_s
    for b in blocks:
        win = windows.get(b["block_id"])
        if not win:
            continue
        gen_ms = float(b.get("generated_duration_ms") or 0.0)
        rate = float(b.get("rate_applied") or 1.0)
        if gen_ms > 0:
            fitted_end = float(win["start_s"]) + (gen_ms / max(rate, 1e-6)) / 1000.0
            max_fitted_end_s = max(max_fitted_end_s, fitted_end)
    en_canvas_s = max(picture_duration_s, max_fitted_end_s) + 0.05

    # Input 0 = silence base for full EN canvas
    input_args += [
        "-f",
        "lavfi",
        "-t",
        f"{en_canvas_s:.6f}",
        "-i",
        f"anullsrc=channel_layout=mono:sample_rate={EN_SR}",
    ]
    # Build EN: start from silence, then overlay each delayed clip via amix
    # Simpler: each clip is an input with adelay, then amix all + silence

    clip_inputs_start = 1
    for i, b in enumerate(blocks):
        bid = b["block_id"]
        win = windows.get(bid)
        if not win:
            print(f"FAIL: no timing window for {bid}", file=sys.stderr)
            return 1
        src = ROOT / b["clip_path"]
        if not src.exists():
            print(f"FAIL: missing clip {b['clip_path']}", file=sys.stderr)
            return 1

        rate = float(b["rate_applied"])
        adapted = work / f"{bid}_adapted.wav"
        apply_rate(src, adapted, rate)
        delay_ms = int(round(float(win["start_s"]) * 1000))
        overflow_flag = bool(
            b.get("overflow_after_cap")
            or b.get("path") == "overflow_fallback"
            or b.get("overflow_flag")
        )
        gen_ms = float(b.get("generated_duration_ms") or 0.0)
        fitted_duration_ms = float(
            b.get("fitted_duration_ms")
            or (gen_ms / max(rate, 1e-6) if gen_ms else 0.0)
        )
        fitted_end_s = float(win["start_s"]) + fitted_duration_ms / 1000.0
        # No silent truncation: do not atrim to window; allow residual spill
        input_args += ["-i", str(adapted)]
        idx = clip_inputs_start + i
        label = f"e{i}"
        # adelay needs channel count pipes for mono: delay|
        filter_parts.append(
            f"[{idx}:a]adelay={delay_ms}|{delay_ms},volume=1.0[{label}]"
        )
        amix_inputs.append(f"[{label}]")
        placed.append(
            {
                "block_id": bid,
                "speaker_id": b.get("speaker_id"),
                "start_s": win["start_s"],
                "end_s": win["end_s"],
                "rate_applied": rate,
                "rate_path": b.get("path"),
                "overflow_flag": overflow_flag,
                "overflow_after_cap": bool(b.get("overflow_after_cap")),
                "silent_truncation": False,
                "generated_duration_ms": gen_ms or None,
                "fitted_duration_ms": round(fitted_duration_ms, 3) if fitted_duration_ms else None,
                "fitted_end_s": round(fitted_end_s, 3),
                "residual_vs_available_ms": b.get("residual_vs_available_ms"),
                "residual_vs_full_window_ms": b.get("residual_vs_full_window_ms"),
                "required_compression": b.get("required_compression"),
                "compression_unreliable": bool(b.get("compression_unreliable")),
                "source_clip": b["clip_path"],
                "adapted_work": str(adapted.relative_to(ROOT)).replace("\\", "/"),
                "delay_ms": delay_ms,
            }
        )
        print(
            f"{bid}: t={win['start_s']:.2f}s rate={rate:.3f} path={b.get('path')} "
            f"overflow={placed[-1]['overflow_flag']}"
        )

    n = len(blocks)
    # amix silence [0:a] + all delayed clips
    mix_labels = "[0:a]" + "".join(amix_inputs)
    filter_parts.append(
        f"{mix_labels}amix=inputs={n + 1}:duration=first:dropout_transition=0:normalize=0[en]"
    )
    filter_complex = ";".join(filter_parts)

    en_wav = OUT_DIR / "en_alternate_44100.wav"
    en_mp3 = OUT_DIR / "en_alternate_44100.mp3"
    cmd_en = [
        "ffmpeg",
        "-y",
        *input_args,
        "-filter_complex",
        filter_complex,
        "-map",
        "[en]",
        "-ar",
        str(EN_SR),
        "-ac",
        "1",
        str(en_wav),
    ]
    try:
        run(cmd_en)
    except subprocess.CalledProcessError as e:
        err = (e.stderr or b"").decode("utf-8", errors="replace") if isinstance(e.stderr, bytes) else (e.stderr or "")
        print(err[-2000:], file=sys.stderr)
        raise
    run(["ffmpeg", "-y", "-i", str(en_wav), "-ar", str(EN_SR), str(en_mp3)])

    # French bed @ 16 kHz (source-limited)
    fr_wav = OUT_DIR / "fr_bed_16000.wav"
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(SOURCE_VIDEO),
            "-vn",
            "-ac",
            "1",
            "-ar",
            str(FR_SR),
            str(fr_wav),
        ]
    )

    # Dual-audio MP4: video + FR (16k) + EN (44.1k)
    # AVL-45: do not use -shortest (could clip EN overflow spill / longer canvas).
    # Hold picture duration; EN may be longer on disk — mux pads/cuts to video length
    # only after EN canvas already absorbed fitted spill within picture+tail policy.
    deliverable = OUT_DIR / f"proxy_en_alternate_over_fr_{DATE}.mp4"
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(SOURCE_VIDEO),
            "-i",
            str(fr_wav),
            "-i",
            str(en_wav),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-map",
            "2:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-metadata:s:a:0",
            "language=fra",
            "-metadata:s:a:0",
            "title=French bed (source-limited 16 kHz)",
            "-metadata:s:a:1",
            "language=eng",
            "-metadata:s:a:1",
            "title=English alternate (44.1 kHz)",
            "-t",
            f"{picture_duration_s:.6f}",
            str(deliverable),
        ]
    )

    # Monitor mix @ 44.1 for QC (FR upsampled + EN)
    monitor = OUT_DIR / f"proxy_monitor_fr_en_mix_44100_{DATE}.mp3"
    gain = args.en_gain_db
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(fr_wav),
            "-i",
            str(en_wav),
            "-filter_complex",
            f"[0:a]aresample={EN_SR},volume=0.7[fr];"
            f"[1:a]volume={10 ** (gain / 20):.6f}[en];"
            f"[fr][en]amix=inputs=2:duration=longest:normalize=0[m]",
            "-map",
            "[m]",
            "-ar",
            str(EN_SR),
            str(monitor),
        ]
    )

    report = {
        "ticket": "AVL-40",
        "date_recorded": DATE,
        "owner": "Emmanuel Campeau",
        "delivery_architecture": "english_alternate_track_over_french_mix",
        "u1_decision": "docs/s2/u1-decision-alternate-track.md",
        "source_video": str(SOURCE_VIDEO.relative_to(ROOT)).replace("\\", "/"),
        "proxy_duration_s": round(picture_duration_s, 3),
        "en_canvas_duration_s": round(en_canvas_s, 3),
        "leo_target_duration_s": LEO_TARGET_DURATION_S,
        "leo_target_timecode": "00:17:17",
        "sample_rates": {
            "english_tts_and_en_track_hz": EN_SR,
            "french_bed_hz": FR_SR,
            "note": (
                "EN alternate exported at 44.1 kHz. French bed resampled to 16 kHz "
                "to match Leo source-limited bed. Proxy source file is natively 44.1 kHz AAC."
            ),
        },
        "blocks_placed": len(placed),
        "overflow_blocks_placed": sum(1 for p in placed if p["overflow_flag"]),
        "silent_truncation": False,
        "mux_policy": {
            "shortest_flag": False,
            "deliverable_t_s": round(picture_duration_s, 3),
            "en_canvas_extends_for_fitted_spill": True,
            "note": "AVL-45: EN canvas >= max fitted end; MP4 uses -t picture duration (not -shortest).",
        },
        "placed": placed,
        "exports": {
            "deliverable_dual_audio_mp4": str(deliverable.relative_to(ROOT)).replace("\\", "/"),
            "en_alternate_wav_44100": str(en_wav.relative_to(ROOT)).replace("\\", "/"),
            "en_alternate_mp3_44100": str(en_mp3.relative_to(ROOT)).replace("\\", "/"),
            "fr_bed_wav_16000": str(fr_wav.relative_to(ROOT)).replace("\\", "/"),
            "monitor_mix_mp3_44100": str(monitor.relative_to(ROOT)).replace("\\", "/"),
        },
        "source_adaptive_rates": str(ADAPTIVE.relative_to(ROOT)).replace("\\", "/"),
        "source_block_rate_log": str(RATE_LOG.relative_to(ROOT)).replace("\\", "/"),
        "note": (
            f"Proxy assembly duration ~{picture_duration_s:.1f}s (not Leo ~17:17). "
            "Overflow blocks placed at 1.25x without silent truncation; residual may spill. "
            "AVL-45 enriched placed lineage + EN canvas / mux policy."
        ),
    }

    report_path = OUT_CORPUS / f"alternate_track_assembly_{DATE}.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT_CORPUS / "alternate_track_assembly_latest.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    if MANIFEST.exists():
        man = load_json(MANIFEST)
        man["selected_alternate_track_assembly"] = str(report_path.relative_to(ROOT)).replace(
            "\\", "/"
        )
        man["selected_alternate_track_mp4"] = str(deliverable.relative_to(ROOT)).replace("\\", "/")
        man["assembly_en_sample_rate_hz"] = EN_SR
        man["assembly_fr_bed_sample_rate_hz"] = FR_SR
        MANIFEST.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print()
    print(f"Deliverable: {deliverable.relative_to(ROOT)}")
    print(f"EN track: {en_wav.relative_to(ROOT)} @ {EN_SR} Hz")
    print(f"FR bed: {fr_wav.relative_to(ROOT)} @ {FR_SR} Hz")
    print(f"Monitor mix: {monitor.relative_to(ROOT)}")
    print(f"Report: {report_path.relative_to(ROOT)}")
    print(
        f"Duration proxy={picture_duration_s:.2f}s; EN canvas={en_canvas_s:.2f}s; "
        f"Leo target={LEO_TARGET_DURATION_S}s (17:17) deferred"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
