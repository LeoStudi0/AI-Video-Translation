#!/usr/bin/env python3
"""
AVL-36 — Overflow fallback methods for blocks needing >1.25x.

For each overflow block, test in order:
  1) shorter_translation
  2) split_combine
  3) silence_trim
  4) alternate_voice_settings
  5) overflow_flag (accept residual)

Record pass/fail per method vs available window @ max automatic rate 1.25x.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from adaptive_rate import RATE_MAX, SAFETY_MARGIN, compute_block_rate  # noqa: E402
from env_loader import load_dotenv  # noqa: E402

DATE = "2024-12-12"
ADAPTIVE = ROOT / "corpus" / "tts" / "adaptive_rates_latest.json"
EN_SCRIPT = ROOT / "corpus" / "en" / "en_script_v1_latest.json"
OUT_AUDIO = ROOT / "assets" / "s6" / "tts" / f"overflow_fallbacks_{DATE}"
OUT_CORPUS = ROOT / "corpus" / "tts"
MANIFEST = ROOT / "corpus" / "manifest.json"

# Linguistic shorter EN (Marie-Philippe) — meaning-preserving compressions
SHORTER_TRANSLATION = {
    "BLK_0007": "No sir, all correct. A 1,000-euro transfer.",
    "BLK_0008": "Transfer? Who?",
}

# Split into sub-cues (same block window; measure sum of parts)
SPLIT_TRANSLATION = {
    "BLK_0007": [
        "No sir, all correct.",
        "A 1,000-euro transfer.",
    ],
    "BLK_0008": [
        "Transfer?",
        "Who?",
    ],
}

# Alternate edge-tts voices / settings
ALT_VOICES = {
    "BLK_0007": "en-US-EricNeural",
    "BLK_0008": "en-US-RogerNeural",
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def ffprobe_duration_ms(path: Path) -> float:
    ffprobe = shutil.which("ffprobe")
    out = subprocess.check_output(
        [
            ffprobe,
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
    return round(float(out) * 1000.0, 3)


def synthesize_edge(text: str, voice: str, out_path: Path, rate: str = "+0%") -> None:
    import edge_tts

    async def _run() -> None:
        communicate = edge_tts.Communicate(text, voice, rate=rate)
        await communicate.save(str(out_path))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    asyncio.run(_run())


def silence_trim(src: Path, dst: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("ffmpeg not found")
    dst.parent.mkdir(parents=True, exist_ok=True)
    # Conservative trim: only very quiet edges (avoid eating TTS speech)
    filt = (
        "silenceremove=start_periods=1:start_silence=0.08:start_threshold=-55dB:"
        "stop_periods=1:stop_silence=0.08:stop_threshold=-55dB"
    )
    subprocess.run(
        [ffmpeg, "-y", "-i", str(src), "-af", filt, "-vn", str(dst)],
        check=True,
        capture_output=True,
    )


def evaluate(duration_ms: float, window_ms: float) -> dict:
    rate_info = compute_block_rate(duration_ms, window_ms, safety_margin=SAFETY_MARGIN)
    fits = rate_info["path"] != "overflow_fallback"
    return {
        **rate_info,
        "fits_within_1_25_cap": fits,
        "status": "pass" if fits else "fail",
    }


def evaluate_trim(duration_ms: float, window_ms: float, baseline_ms: float) -> dict:
    """Silence trim must not destroy speech (keep >= 85% of baseline duration)."""
    ev = evaluate(duration_ms, window_ms)
    kept_ratio = duration_ms / baseline_ms if baseline_ms > 0 else 0.0
    if kept_ratio < 0.85:
        ev["status"] = "fail"
        ev["fits_within_1_25_cap"] = False
        ev["unsafe_trim"] = True
        ev["kept_ratio"] = round(kept_ratio, 3)
        ev["notes_extra"] = (
            f"Trim removed too much audio (kept {kept_ratio:.0%}); treat as fail."
        )
    else:
        ev["unsafe_trim"] = False
        ev["kept_ratio"] = round(kept_ratio, 3)
    return ev


def concat_mp3(parts: list[Path], dst: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    lst = dst.with_suffix(".txt")
    lines = [f"file '{p.resolve().as_posix()}'" for p in parts]
    lst.write_text("\n".join(lines) + "\n", encoding="utf-8")
    subprocess.run(
        [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(dst)],
        check=True,
        capture_output=True,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="AVL-36 overflow fallback tests")
    args = parser.parse_args()
    _ = args
    load_dotenv()

    adaptive = load_json(ADAPTIVE)
    script = load_json(EN_SCRIPT)
    en_by_id = {b["block_id"]: b for b in script.get("blocks") or []}
    overflow_blocks = [
        b for b in (adaptive.get("blocks") or []) if b.get("path") == "overflow_fallback"
    ]
    if not overflow_blocks:
        print("FAIL: no overflow_fallback blocks in adaptive plan", file=sys.stderr)
        return 1

    # Adjacent windows for combine test
    all_blocks = {b["block_id"]: b for b in adaptive.get("blocks") or []}

    OUT_AUDIO.mkdir(parents=True, exist_ok=True)
    OUT_CORPUS.mkdir(parents=True, exist_ok=True)

    results: list[dict] = []

    for ob in overflow_blocks:
        bid = ob["block_id"]
        window_ms = float(ob["tts_window_ms"])
        src_clip = ROOT / ob["clip_path"]
        baseline_en = en_by_id[bid]["en_text"]
        speaker = en_by_id[bid]["speaker"]
        print(f"\n=== {bid} window={window_ms}ms baseline_raw={ob['rate_raw']:.3f} ===")

        block_methods: list[dict] = []

        # --- 1) shorter_translation ---
        short = SHORTER_TRANSLATION[bid]
        short_path = OUT_AUDIO / f"{bid}_m1_shorter_translation.mp3"
        synthesize_edge(short, "en-US-GuyNeural", short_path)
        dur = ffprobe_duration_ms(short_path)
        ev = evaluate(dur, window_ms)
        m1 = {
            "method": "shorter_translation",
            "order": 1,
            "input_text": short,
            "baseline_text": baseline_en,
            "audio_path": str(short_path.relative_to(ROOT)).replace("\\", "/"),
            "duration_ms": dur,
            **ev,
            "notes": "Compressed EN retaining bank meaning (linguistic).",
        }
        block_methods.append(m1)
        print(f"  m1 shorter_translation: {ev['status']} raw={ev['rate_raw']:.3f} dur={dur:.0f}ms")

        # --- 2) split_combine ---
        # 2a split: synthesize parts, concat, measure vs original window
        parts_text = SPLIT_TRANSLATION[bid]
        part_paths = []
        for i, t in enumerate(parts_text, start=1):
            pp = OUT_AUDIO / f"{bid}_m2_split_part{i}.mp3"
            synthesize_edge(t, "en-US-GuyNeural", pp)
            part_paths.append(pp)
        split_concat = OUT_AUDIO / f"{bid}_m2_split_concat.mp3"
        concat_mp3(part_paths, split_concat)
        dur_split = ffprobe_duration_ms(split_concat)
        ev_split = evaluate(dur_split, window_ms)

        # 2b combine: borrow adjacent underfill window if neighbor exists
        # Prefer previous block for 0007 (0006), for 0008 previous is 0007 (also overflow)
        # Try combining speech of this block's shorter text into combined windows
        # with a prior underfill block's leftover (BLK_0005 for chain) — practical test:
        # use sum of this window + previous window vs this shorter + previous original clip.
        prev_id = f"BLK_{int(bid.split('_')[1]) - 1:04d}"
        combine_notes = ""
        combine_status = "skipped"
        combine_eval = None
        combine_path = None
        if prev_id in all_blocks and prev_id in en_by_id:
            prev = all_blocks[prev_id]
            prev_clip = ROOT / prev["clip_path"]
            if prev_clip.exists():
                # Combine: prev original audio + this shorter translation
                short_for_combine = OUT_AUDIO / f"{bid}_m2_combine_tail.mp3"
                synthesize_edge(short, "en-US-GuyNeural", short_for_combine)
                combine_path = OUT_AUDIO / f"{bid}_m2_combine_with_{prev_id}.mp3"
                concat_mp3([prev_clip, short_for_combine], combine_path)
                combined_window = float(prev["tts_window_ms"]) + window_ms
                dur_c = ffprobe_duration_ms(combine_path)
                combine_eval = evaluate(dur_c, combined_window)
                combine_status = combine_eval["status"]
                combine_notes = (
                    f"Concat {prev_id} source + {bid} shorter EN vs summed windows "
                    f"({combined_window}ms)."
                )
                print(
                    f"  m2b combine+{prev_id}: {combine_status} "
                    f"raw={combine_eval['rate_raw']:.3f} dur={dur_c:.0f}ms"
                )

        m2 = {
            "method": "split_combine",
            "order": 2,
            "split": {
                "parts_text": parts_text,
                "audio_path": str(split_concat.relative_to(ROOT)).replace("\\", "/"),
                "duration_ms": dur_split,
                **ev_split,
                "notes": "Split into sub-phrases, concat, still measured vs original block window.",
            },
            "combine": {
                "with_block": prev_id if prev_id in all_blocks else None,
                "status": combine_status,
                "audio_path": str(combine_path.relative_to(ROOT)).replace("\\", "/")
                if combine_path
                else None,
                "notes": combine_notes,
                **(combine_eval or {}),
            },
            # Overall method pass if either split OR combine passes
            "status": "pass"
            if (ev_split["status"] == "pass" or combine_status == "pass")
            else "fail",
            "fits_within_1_25_cap": ev_split["fits_within_1_25_cap"]
            or (combine_eval or {}).get("fits_within_1_25_cap", False),
        }
        block_methods.append(m2)
        print(f"  m2 split: {ev_split['status']} raw={ev_split['rate_raw']:.3f} dur={dur_split:.0f}ms")

        # --- 3) silence_trim ---
        trim_path = OUT_AUDIO / f"{bid}_m3_silence_trim.mp3"
        silence_trim(src_clip, trim_path)
        dur_trim = ffprobe_duration_ms(trim_path)
        baseline_dur = float(ob["generated_duration_ms"])
        ev_trim = evaluate_trim(dur_trim, window_ms, baseline_dur)
        m3 = {
            "method": "silence_trim",
            "order": 3,
            "source_path": ob["clip_path"],
            "audio_path": str(trim_path.relative_to(ROOT)).replace("\\", "/"),
            "duration_ms": dur_trim,
            "baseline_duration_ms": baseline_dur,
            "trimmed_ms": round(baseline_dur - dur_trim, 3),
            **ev_trim,
            "notes": "Conservative silenceremove on original overflow clip."
            + ((" " + ev_trim["notes_extra"]) if ev_trim.get("notes_extra") else ""),
        }
        block_methods.append(m3)
        print(
            f"  m3 silence_trim: {ev_trim['status']} raw={ev_trim['rate_raw']:.3f} "
            f"dur={dur_trim:.0f}ms trimmed={m3['trimmed_ms']:.0f}ms "
            f"kept={ev_trim.get('kept_ratio')}"
        )

        # --- 4) alternate_voice_settings ---
        alt_voice = ALT_VOICES[bid]
        alt_path = OUT_AUDIO / f"{bid}_m4_alt_voice.mp3"
        try:
            synthesize_edge(baseline_en, alt_voice, alt_path, rate="+15%")
        except Exception as exc:  # noqa: BLE001
            # Fallback: known-good GuyNeural with faster rate only
            alt_voice = "en-US-GuyNeural"
            synthesize_edge(baseline_en, alt_voice, alt_path, rate="+20%")
            alt_note_extra = f" Primary alt voice failed ({exc}); used GuyNeural +20%."
        else:
            alt_note_extra = ""
        dur_alt = ffprobe_duration_ms(alt_path)
        ev_alt = evaluate(dur_alt, window_ms)
        m4 = {
            "method": "alternate_voice_settings",
            "order": 4,
            "input_text": baseline_en,
            "voice": alt_voice,
            "edge_rate": "+15%_or_fallback",
            "audio_path": str(alt_path.relative_to(ROOT)).replace("\\", "/"),
            "duration_ms": dur_alt,
            **ev_alt,
            "notes": "Alternate neural voice and/or faster edge rate on baseline EN."
            + alt_note_extra,
        }
        block_methods.append(m4)
        print(f"  m4 alt_voice: {ev_alt['status']} raw={ev_alt['rate_raw']:.3f} dur={dur_alt:.0f}ms")

        # --- 5) overflow_flag (always last; always "applied") ---
        m5 = {
            "method": "overflow_flag",
            "order": 5,
            "status": "applied",
            "fits_within_1_25_cap": False,
            "rate_applied_cap": RATE_MAX,
            "residual_vs_available_ms": ob.get("residual_vs_available_ms"),
            "rate_raw_baseline": ob.get("rate_raw"),
            "notes": (
                "Accept residual after 1.25x cap; keep overflow_flag for S7 assembly / U3. "
                "Used when prior methods do not clear the cap."
            ),
            "recommended_when": "all prior methods fail OR linguistic quality regresses",
        }
        block_methods.append(m5)
        print("  m5 overflow_flag: applied (terminal fallback)")

        # Choose recommended method: first pass among 1-4, else overflow_flag
        recommended = "overflow_flag"
        for m in block_methods:
            if m["method"] == "overflow_flag":
                continue
            if m.get("status") == "pass" or m.get("fits_within_1_25_cap") is True:
                recommended = m["method"]
                break

        results.append(
            {
                "block_id": bid,
                "speaker_id": speaker,
                "tts_window_ms": window_ms,
                "baseline_en": baseline_en,
                "baseline_rate_raw": ob.get("rate_raw"),
                "baseline_path": ob.get("clip_path"),
                "methods": block_methods,
                "recommended_method": recommended,
                "overflow_flag_retained": recommended == "overflow_flag",
            }
        )

    report = {
        "ticket": "AVL-36",
        "date_recorded": DATE,
        "owner": "Marie-Philippe Poulin Samson",
        "max_automatic_rate": RATE_MAX,
        "safety_margin": SAFETY_MARGIN,
        "source_adaptive_plan": str(ADAPTIVE.relative_to(ROOT)).replace("\\", "/"),
        "blocks_tested": [r["block_id"] for r in results],
        "method_order": [
            "shorter_translation",
            "split_combine",
            "silence_trim",
            "alternate_voice_settings",
            "overflow_flag",
        ],
        "results": results,
        "audio_dir": str(OUT_AUDIO.relative_to(ROOT)).replace("\\", "/"),
        "summary": {
            "blocks": len(results),
            "resolved_without_overflow_flag": sum(
                1 for r in results if not r["overflow_flag_retained"]
            ),
            "still_need_overflow_flag": sum(1 for r in results if r["overflow_flag_retained"]),
            "per_block_recommended": {
                r["block_id"]: r["recommended_method"] for r in results
            },
        },
        "note": (
            "Proxy overflow blocks only (BLK_0007/0008). "
            "Shorter translations are linguistic compressions for fit testing; "
            "AVL-29 sign-off still covers baseline EN — adopt shorter text only after re-review."
        ),
    }

    report_path = OUT_CORPUS / f"overflow_fallback_tests_{DATE}.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT_CORPUS / "overflow_fallback_tests_latest.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Flat CSV
    csv_path = OUT_CORPUS / f"overflow_fallback_tests_{DATE}.csv"
    lines = [
        "block_id,method,status,rate_raw,rate_applied,duration_ms,fits_within_1_25_cap,recommended"
    ]
    for r in results:
        for m in r["methods"]:
            if m["method"] == "split_combine":
                # emit split row + combine row
                sp = m["split"]
                lines.append(
                    f"{r['block_id']},split,{sp.get('status')},{sp.get('rate_raw')},"
                    f"{sp.get('rate_applied')},{sp.get('duration_ms')},"
                    f"{str(sp.get('fits_within_1_25_cap')).lower()},{r['recommended_method']}"
                )
                cb = m["combine"]
                lines.append(
                    f"{r['block_id']},combine,{cb.get('status')},{cb.get('rate_raw','')},"
                    f"{cb.get('rate_applied','')},{cb.get('duration_ms','')},"
                    f"{str(cb.get('fits_within_1_25_cap', False)).lower()},{r['recommended_method']}"
                )
            else:
                lines.append(
                    f"{r['block_id']},{m['method']},{m.get('status')},{m.get('rate_raw','')},"
                    f"{m.get('rate_applied', m.get('rate_applied_cap',''))},"
                    f"{m.get('duration_ms','')},"
                    f"{str(m.get('fits_within_1_25_cap')).lower()},{r['recommended_method']}"
                )
    csv_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if MANIFEST.exists():
        man = load_json(MANIFEST)
        man["selected_overflow_fallback_tests"] = str(report_path.relative_to(ROOT)).replace(
            "\\", "/"
        )
        MANIFEST.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print()
    print("Summary recommendations:")
    for r in results:
        print(f"  {r['block_id']}: {r['recommended_method']}")
    print(f"Wrote {report_path.relative_to(ROOT)}")
    print(f"Wrote {csv_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
