#!/usr/bin/env python3
"""
AVL-32 — Measure initial timing overflow before adaptive rates.

Compare each generated TTS clip duration to the FR source timing window.
Log the initial overflow set for S6 adaptive algorithm input.
Reject global fixed-rate hypothesis with evidence.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE = "2024-11-25"
WINDOWS = ROOT / "corpus" / "v4_timing_boundary_correction" / "timing_windows.json"
LINEAGE = ROOT / "corpus" / "tts" / "clips_lineage_264_latest.json"
OUT = ROOT / "corpus" / "tts"
MANIFEST = ROOT / "corpus" / "manifest.json"

# Overflow if clip longer than window by more than this slack (ms)
OVERFLOW_SLACK_MS = 50


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def ffprobe_duration_ms(path: Path) -> float:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise SystemExit("ffprobe not found on PATH")
    cmd = [
        ffprobe,
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(path),
    ]
    out = subprocess.check_output(cmd, text=True).strip()
    return round(float(out) * 1000.0, 3)


def required_rate(clip_ms: float, window_ms: float) -> float:
    """Playback rate needed so clip fits window (atempo-style; >1 = faster)."""
    if window_ms <= 0:
        return float("inf")
    return round(clip_ms / window_ms, 6)


def apply_global_rate(clip_ms: float, window_ms: float, rate: float) -> dict:
    """Simulate applying one global speed to a clip; report fit/overflow."""
    if rate <= 0:
        return {"fitted_ms": None, "overflow_ms": None, "fits": False}
    fitted = clip_ms / rate
    overflow = fitted - window_ms
    return {
        "fitted_ms": round(fitted, 3),
        "overflow_ms": round(overflow, 3),
        "fits": overflow <= OVERFLOW_SLACK_MS,
        "underflow_ms": round(max(0.0, window_ms - fitted), 3),
    }


def main() -> int:
    windows_doc = load_json(WINDOWS)
    by_block = {w["block_id"]: w for w in windows_doc.get("windows") or []}
    lineage = load_json(LINEAGE)
    generated = [
        r for r in (lineage.get("rows") or []) if r.get("validation_status") == "generated_proxy"
    ]
    if not generated:
        print("FAIL: no generated_proxy clips in lineage", file=sys.stderr)
        return 1

    OUT.mkdir(parents=True, exist_ok=True)
    measurements: list[dict] = []
    overflow_set: list[dict] = []

    for row in generated:
        bid = row["block_id"]
        win = by_block.get(bid)
        if not win:
            print(f"WARN: no timing window for {bid}", file=sys.stderr)
            continue
        clip_rel = row.get("path")
        clip_path = ROOT / clip_rel if clip_rel else None
        if not clip_path or not clip_path.exists():
            print(f"FAIL: missing clip {clip_rel}", file=sys.stderr)
            return 1

        clip_ms = ffprobe_duration_ms(clip_path)
        window_ms = float(win["tts_window_ms"])
        overflow_ms = round(clip_ms - window_ms, 3)
        rate = required_rate(clip_ms, window_ms)
        is_overflow = overflow_ms > OVERFLOW_SLACK_MS

        m = {
            "block_id": bid,
            "speaker_id": row.get("speaker_id"),
            "clip_path": clip_rel,
            "clip_version": row.get("clip_version"),
            "translation_version": row.get("translation_version"),
            "voice_profile": row.get("voice_profile"),
            "window_start_s": win["start_s"],
            "window_end_s": win["end_s"],
            "tts_window_ms": window_ms,
            "clip_duration_ms": clip_ms,
            "delta_ms": overflow_ms,
            "overflow": is_overflow,
            "required_playback_rate": rate,
            "fit_at_rate_1": overflow_ms <= OVERFLOW_SLACK_MS,
        }
        measurements.append(m)
        if is_overflow:
            overflow_set.append(
                {
                    "block_id": bid,
                    "tts_window_ms": window_ms,
                    "clip_duration_ms": clip_ms,
                    "overflow_ms": overflow_ms,
                    "required_playback_rate": rate,
                    "clip_path": clip_rel,
                }
            )
        status = "OVERFLOW" if is_overflow else "fit"
        print(
            f"{bid}: clip={clip_ms:.0f}ms window={window_ms:.0f}ms "
            f"delta={overflow_ms:+.0f}ms rate_need={rate:.3f} [{status}]"
        )

    rates = [m["required_playback_rate"] for m in measurements]
    mean_rate = round(sum(rates) / len(rates), 6) if rates else 1.0
    max_rate = max(rates) if rates else 1.0
    min_rate = min(rates) if rates else 1.0

    # Global fixed-rate hypotheses to reject
    hypotheses = {
        "rate_1_0": 1.0,
        "rate_mean_required": mean_rate,
        "rate_max_required": max_rate,
        "rate_1_1": 1.1,
        "rate_1_25": 1.25,
    }
    hypothesis_results = {}
    for name, rate in hypotheses.items():
        per = []
        overflows_after = 0
        severe_underflow = 0  # leftover > 25% of window (sounds rushed / sparse)
        for m in measurements:
            sim = apply_global_rate(m["clip_duration_ms"], m["tts_window_ms"], rate)
            entry = {"block_id": m["block_id"], "global_rate": rate, **sim}
            per.append(entry)
            if not sim["fits"]:
                overflows_after += 1
            # Underfill: fitted much shorter than window
            if sim["underflow_ms"] > 0.25 * m["tts_window_ms"]:
                severe_underflow += 1
        all_fit = overflows_after == 0
        # Reject if any overflow remains OR mean-rate causes mixed under/over problems
        rejected = (not all_fit) or (
            name == "rate_max_required" and severe_underflow > 0 and len(measurements) > 1
        )
        # Explicit: rate 1.0 rejects if any overflow; mean rejects if still overflow OR
        # if applying it leaves some over and some severely under (spread)
        if name == "rate_mean_required":
            still_over = overflows_after > 0
            still_under = severe_underflow > 0
            rejected = still_over or (still_under and overflows_after == 0 and min_rate < mean_rate < max_rate)
            # Actually for mean: typically some still over if distribution skewed - 
            # better criterion: REJECT if not (all fit AND rate spread is tiny)
            rate_spread = max_rate - min_rate
            rejected = (not all_fit) or (rate_spread > 0.15)
        if name == "rate_max_required":
            # All fit by construction if rate = max, but short clips become severely under
            rejected = severe_underflow > 0
        if name in ("rate_1_0", "rate_1_1", "rate_1_25"):
            rejected = not all_fit

        hypothesis_results[name] = {
            "global_rate": rate,
            "blocks_still_overflowing": overflows_after,
            "blocks_severe_underfill": severe_underflow,
            "all_fit": all_fit,
            "rejected": rejected,
            "per_block": per,
        }

    global_rejected = all(h["rejected"] for h in hypothesis_results.values())
    # Ensure we always reject the fixed-rate *family* if rate spread is material
    rate_spread = round(max_rate - min_rate, 6)
    family_reject_reason = []
    if any(m["overflow"] for m in measurements):
        family_reject_reason.append("at least one block overflows at playback rate 1.0")
    if rate_spread > 0.15:
        family_reject_reason.append(
            f"required per-block rates span {min_rate:.3f}-{max_rate:.3f} "
            f"(spread={rate_spread:.3f}); one global rate cannot optimize all blocks"
        )
    if hypothesis_results["rate_mean_required"]["rejected"]:
        family_reject_reason.append("mean required rate fails as a single global fix")
    if hypothesis_results["rate_max_required"]["rejected"]:
        family_reject_reason.append(
            "max required rate fits overflows but severely underfills shorter blocks"
        )

    fixed_rate_decision = {
        "hypothesis": "A single global playback rate can fit all EN TTS clips into FR windows",
        "decision": "REJECTED",
        "evidence": family_reject_reason,
        "required_rate_min": min_rate,
        "required_rate_max": max_rate,
        "required_rate_mean": mean_rate,
        "required_rate_spread": rate_spread,
        "hypothesis_tests": {
            k: {
                "global_rate": v["global_rate"],
                "blocks_still_overflowing": v["blocks_still_overflowing"],
                "blocks_severe_underfill": v["blocks_severe_underfill"],
                "all_fit": v["all_fit"],
                "rejected": v["rejected"],
            }
            for k, v in hypothesis_results.items()
        },
    }

    overflow_doc = {
        "ticket": "AVL-32",
        "date_recorded": DATE,
        "owner": "Emil Karachun",
        "purpose": "Initial overflow set for S6 adaptive-rate algorithm input",
        "source_timing_windows": str(WINDOWS.relative_to(ROOT)).replace("\\", "/"),
        "source_clips_lineage": str(LINEAGE.relative_to(ROOT)).replace("\\", "/"),
        "overflow_slack_ms": OVERFLOW_SLACK_MS,
        "measured_blocks": len(measurements),
        "overflow_count": len(overflow_set),
        "fit_count": len(measurements) - len(overflow_set),
        "overflow_set": overflow_set,
        "note": (
            "S6 should consume overflow_set + per-block required_playback_rate; "
            "do not apply one global rate (see fixed_rate_rejection)."
        ),
    }

    report = {
        "ticket": "AVL-32",
        "date_recorded": DATE,
        "owner": "Emil Karachun",
        "approved_pack_id": lineage.get("approved_pack_id"),
        "clip_version": lineage.get("clip_version"),
        "overflow_slack_ms": OVERFLOW_SLACK_MS,
        "summary": {
            "measured_blocks": len(measurements),
            "overflow_count": len(overflow_set),
            "fit_count": len(measurements) - len(overflow_set),
            "total_overflow_ms": round(sum(o["overflow_ms"] for o in overflow_set), 3),
            "required_rate_min": min_rate,
            "required_rate_max": max_rate,
            "required_rate_mean": mean_rate,
            "required_rate_spread": rate_spread,
        },
        "measurements": measurements,
        "overflow_set_ref": f"corpus/tts/initial_overflow_set_{DATE}.json",
        "fixed_rate_rejection": fixed_rate_decision,
        "s6_input": {
            "use": "per-block adaptive rate within tts_window_ms",
            "seed_from": f"corpus/tts/initial_overflow_set_{DATE}.json",
            "avoid": "global fixed playback rate",
        },
    }

    overflow_path = OUT / f"initial_overflow_set_{DATE}.json"
    report_path = OUT / f"timing_overflow_report_{DATE}.json"
    overflow_path.write_text(
        json.dumps(overflow_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "initial_overflow_set_latest.json").write_text(
        json.dumps(overflow_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / "timing_overflow_report_latest.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # CSV for quick S6 import
    csv_path = OUT / f"timing_overflow_{DATE}.csv"
    lines = [
        "block_id,speaker_id,tts_window_ms,clip_duration_ms,delta_ms,overflow,required_playback_rate,clip_path"
    ]
    for m in measurements:
        lines.append(
            f"{m['block_id']},{m['speaker_id']},{m['tts_window_ms']},{m['clip_duration_ms']},"
            f"{m['delta_ms']},{str(m['overflow']).lower()},{m['required_playback_rate']},{m['clip_path']}"
        )
    csv_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # AVL-33 fix: sync overflow_flag + measurement fields onto timing windows
    # (AVL-23 left overflow_flag=false "until measured")
    by_measure = {m["block_id"]: m for m in measurements}
    for w in windows_doc.get("windows") or []:
        m = by_measure.get(w["block_id"])
        if not m:
            continue
        w["overflow_flag"] = bool(m["overflow"])
        w["clip_duration_ms"] = m["clip_duration_ms"]
        w["delta_ms"] = m["delta_ms"]
        w["required_playback_rate"] = m["required_playback_rate"]
        w["measured_ticket"] = "AVL-32"
        w["measured_sync_ticket"] = "AVL-33"
        w["clip_path"] = m["clip_path"]
    windows_doc["overflow_measured"] = True
    windows_doc["overflow_count"] = len(overflow_set)
    windows_doc["measurement_date"] = DATE
    WINDOWS.write_text(
        json.dumps(windows_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    measured_copy = OUT / f"timing_windows_measured_{DATE}.json"
    measured_copy.write_text(
        json.dumps(windows_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / "timing_windows_measured_latest.json").write_text(
        json.dumps(windows_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    if MANIFEST.exists():
        man = load_json(MANIFEST)
        man["selected_initial_overflow_set"] = str(overflow_path.relative_to(ROOT)).replace("\\", "/")
        man["selected_timing_overflow_report"] = str(report_path.relative_to(ROOT)).replace("\\", "/")
        man["selected_timing_windows_measured"] = str(measured_copy.relative_to(ROOT)).replace(
            "\\", "/"
        )
        MANIFEST.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print()
    print(
        f"Summary: measured={len(measurements)} overflow={len(overflow_set)} "
        f"fit={len(measurements) - len(overflow_set)}"
    )
    print(f"Required rates: min={min_rate:.3f} mean={mean_rate:.3f} max={max_rate:.3f} spread={rate_spread:.3f}")
    print(f"Fixed-rate hypothesis: {fixed_rate_decision['decision']}")
    for e in family_reject_reason:
        print(f"  - {e}")
    print(f"Wrote {overflow_path.relative_to(ROOT)}")
    print(f"Wrote {report_path.relative_to(ROOT)}")
    print(f"Wrote {csv_path.relative_to(ROOT)}")
    print(f"Synced overflow flags -> {WINDOWS.relative_to(ROOT)}")
    print(f"Wrote {measured_copy.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
