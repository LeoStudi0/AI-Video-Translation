#!/usr/bin/env python3
"""
AVL-34 — Block-level adaptive rate algorithm (clamp 1.0x-1.25x).

rate = generated_duration_ms / available_window_ms
where available_window_ms = tts_window_ms * (1 - safety_margin)

Clamped to [RATE_MIN, RATE_MAX]. Raw rate above RATE_MAX triggers
fallback/overflow path (apply cap; record residual overflow).

Does not git-commit (operator commits). Writes rate plan + optional adapted audio.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE = "2024-12-10"
ALGO_VERSION = "adaptive_rate_v1"
RATE_MIN = 1.0
RATE_MAX = 1.25  # AVL-35 listening grid: do not raise automatic cap above 1.25x
# Safety margin: shrink usable window so assembly has headroom
SAFETY_MARGIN = 0.02  # 2%
# AVL-38: required compression above this makes rate adaptation unreliable
COMPRESSION_UNRELIABLE_THRESHOLD = 0.25
RATE_CAP_LOCK = ROOT / "corpus" / "tts" / "rate_cap_lock_latest.json"
COMPRESSION_RULE = ROOT / "corpus" / "tts" / "TIMING_COMPRESSION_RULE.md"

WINDOWS = ROOT / "corpus" / "v4_timing_boundary_correction" / "timing_windows.json"
OVERFLOW_REPORT = ROOT / "corpus" / "tts" / "timing_overflow_report_latest.json"
LINEAGE = ROOT / "corpus" / "tts" / "clips_lineage_264_latest.json"
OUT_CORPUS = ROOT / "corpus" / "tts"
OUT_AUDIO = ROOT / "assets" / "s6" / "tts" / f"adapted_{ALGO_VERSION}_{DATE}"
MANIFEST = ROOT / "corpus" / "manifest.json"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def assert_rate_cap_lock(*, require: bool = True) -> None:
    """AVL-35/39: refuse to run if RATE_MAX disagrees with locked listening-grid cap."""
    if not RATE_CAP_LOCK.exists():
        if require:
            raise SystemExit(
                f"missing rate cap lock ({RATE_CAP_LOCK.relative_to(ROOT).as_posix()}) "
                "- run AVL-35 listening grid / restore rate_cap_lock_latest.json"
            )
        return
    lock = load_json(RATE_CAP_LOCK)
    locked = float(lock.get("max_automatic_rate", RATE_MAX))
    if abs(locked - RATE_MAX) > 1e-9:
        raise SystemExit(
            f"RATE_MAX={RATE_MAX} disagrees with rate cap lock {locked} "
            f"({RATE_CAP_LOCK.relative_to(ROOT)})"
        )
    if lock.get("status") != "LOCKED":
        raise SystemExit(f"rate cap lock status is {lock.get('status')!r} (need LOCKED)")


def required_compression(generated_duration_ms: float, available_window_ms: float) -> float:
    """AVL-38: (clip - available) / clip; 0 if clip fits available window."""
    if generated_duration_ms <= 0:
        return 0.0
    if generated_duration_ms <= available_window_ms:
        return 0.0
    return round((generated_duration_ms - available_window_ms) / generated_duration_ms, 6)


def compute_block_rate(
    generated_duration_ms: float,
    tts_window_ms: float,
    *,
    safety_margin: float = SAFETY_MARGIN,
    rate_min: float = RATE_MIN,
    rate_max: float = RATE_MAX,
) -> dict:
    """
    Per-block adaptive rate.

    rate_raw = generated_duration / (window after safety margin)
    applied = clamp(rate_raw, rate_min, rate_max)
    If rate_raw > rate_max -> overflow_fallback (still apply rate_max).
    If rate_raw < rate_min -> underfill (apply rate_min; leave slack in window).
    """
    if tts_window_ms <= 0:
        raise ValueError("tts_window_ms must be > 0")
    if not (0.0 <= safety_margin < 1.0):
        raise ValueError("safety_margin must be in [0, 1)")

    available_window_ms = round(tts_window_ms * (1.0 - safety_margin), 3)
    if available_window_ms <= 0:
        raise ValueError("available_window_ms must be > 0")

    rate_raw = round(generated_duration_ms / available_window_ms, 6)
    compression = required_compression(generated_duration_ms, available_window_ms)
    compression_unreliable = compression > COMPRESSION_UNRELIABLE_THRESHOLD

    if rate_raw > rate_max:
        path = "overflow_fallback"
        applied = rate_max
    elif rate_raw < rate_min:
        path = "underfill_hold_1x"
        applied = rate_min
    else:
        path = "adaptive_in_band"
        applied = rate_raw

    # AVL-38: >25% compression => adaptation unreliable even if somehow in-band
    if compression_unreliable and path != "overflow_fallback":
        path = "overflow_fallback"
        applied = rate_max

    fitted_ms = round(generated_duration_ms / applied, 3)
    residual_vs_available_ms = round(fitted_ms - available_window_ms, 3)
    residual_vs_full_window_ms = round(fitted_ms - tts_window_ms, 3)

    return {
        "tts_window_ms": tts_window_ms,
        "safety_margin": safety_margin,
        "available_window_ms": available_window_ms,
        "generated_duration_ms": generated_duration_ms,
        "rate_raw": rate_raw,
        "rate_min": rate_min,
        "rate_max": rate_max,
        "rate_applied": round(applied, 6),
        "path": path,
        "fitted_duration_ms": fitted_ms,
        "residual_vs_available_ms": residual_vs_available_ms,
        "residual_vs_full_window_ms": residual_vs_full_window_ms,
        "overflow_after_cap": path == "overflow_fallback"
        and residual_vs_available_ms > 0,
        "required_compression": compression,
        "compression_unreliable": compression_unreliable,
        "compression_threshold": COMPRESSION_UNRELIABLE_THRESHOLD,
        "silent_truncation": False,
    }


def ffmpeg_atempo(src: Path, dst: Path, rate: float) -> None:
    """Apply playback rate via atempo (supports 0.5-2.0; our band is 1.0-1.25)."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("ffmpeg not found on PATH")
    if rate < 0.5 or rate > 2.0:
        raise ValueError(f"atempo rate {rate} out of ffmpeg single-filter range")
    dst.parent.mkdir(parents=True, exist_ok=True)
    if abs(rate - 1.0) < 1e-6:
        # Copy unchanged
        shutil.copy2(src, dst)
        return
    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(src),
        "-filter:a",
        f"atempo={rate:.6f}",
        "-vn",
        str(dst),
    ]
    subprocess.run(cmd, check=True, capture_output=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="AVL-34 adaptive rate 1.0-1.25")
    parser.add_argument(
        "--safety-margin",
        type=float,
        default=SAFETY_MARGIN,
        help="Fraction of window reserved (default 0.02)",
    )
    parser.add_argument(
        "--apply-audio",
        action="store_true",
        help="Write rate-adapted mp3 clips under assets/s6/tts/",
    )
    parser.add_argument(
        "--skip-ready-check",
        action="store_true",
        help="Skip check_adaptive_ready.py",
    )
    parser.add_argument(
        "--allow-missing-cap-lock",
        action="store_true",
        help="Lab only: allow missing rate_cap_lock (not for assembly)",
    )
    args = parser.parse_args()

    if not args.skip_ready_check:
        r = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "check_adaptive_ready.py")],
            cwd=str(ROOT),
        )
        if r.returncode != 0:
            return r.returncode

    assert_rate_cap_lock(require=not args.allow_missing_cap_lock)
    if not COMPRESSION_RULE.exists():
        print(
            f"WARN: missing {COMPRESSION_RULE.relative_to(ROOT)} "
            "(AVL-38 compression rule); continuing with built-in 0.25 threshold"
        )

    report = load_json(OVERFLOW_REPORT)
    measurements = report.get("measurements") or []
    if not measurements:
        print("FAIL: no measurements in overflow report", file=sys.stderr)
        return 1

    OUT_CORPUS.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []
    overflow_fallback: list[str] = []
    in_band: list[str] = []
    underfill: list[str] = []

    for m in measurements:
        bid = m["block_id"]
        result = compute_block_rate(
            float(m["clip_duration_ms"]),
            float(m["tts_window_ms"]),
            safety_margin=args.safety_margin,
        )
        row = {
            "block_id": bid,
            "speaker_id": m.get("speaker_id"),
            "clip_path": m.get("clip_path"),
            "algo_version": ALGO_VERSION,
            **result,
        }

        adapted_rel = None
        if args.apply_audio and m.get("clip_path"):
            src = ROOT / m["clip_path"]
            if not src.exists():
                print(f"FAIL: missing clip {m['clip_path']}", file=sys.stderr)
                return 1
            fname = f"{bid}_rate_{result['rate_applied']:.3f}_{result['path']}.mp3"
            dst = OUT_AUDIO / fname
            ffmpeg_atempo(src, dst, result["rate_applied"])
            adapted_rel = str(dst.relative_to(ROOT)).replace("\\", "/")
            row["adapted_path"] = adapted_rel
            row["adapted_bytes"] = dst.stat().st_size

        rows.append(row)
        if result["path"] == "overflow_fallback":
            overflow_fallback.append(bid)
        elif result["path"] == "adaptive_in_band":
            in_band.append(bid)
        else:
            underfill.append(bid)

        print(
            f"{bid}: raw={result['rate_raw']:.3f} applied={result['rate_applied']:.3f} "
            f"path={result['path']} residual_avail={result['residual_vs_available_ms']:+.0f}ms"
            + (f" -> {adapted_rel}" if adapted_rel else "")
        )

    plan = {
        "ticket": "AVL-34",
        "date_recorded": DATE,
        "owner": "Emil Karachun",
        "algo_version": ALGO_VERSION,
        "formula": "rate = generated_duration_ms / (tts_window_ms * (1 - safety_margin))",
        "clamp": {"min": RATE_MIN, "max": RATE_MAX},
        "safety_margin": args.safety_margin,
        "source_overflow_report": str(OVERFLOW_REPORT.relative_to(ROOT)).replace("\\", "/"),
        "source_timing_windows": str(WINDOWS.relative_to(ROOT)).replace("\\", "/"),
        "summary": {
            "blocks": len(rows),
            "adaptive_in_band": len(in_band),
            "underfill_hold_1x": len(underfill),
            "overflow_fallback": len(overflow_fallback),
            "compression_unreliable": sum(1 for r in rows if r.get("compression_unreliable")),
            "in_band_ids": in_band,
            "underfill_ids": underfill,
            "overflow_fallback_ids": overflow_fallback,
        },
        "compression_rule_threshold": COMPRESSION_UNRELIABLE_THRESHOLD,
        "silent_truncation_policy": "forbidden",
        "blocks": rows,
        "fallback_policy": (
            "If rate_raw > 1.25: apply 1.25x, flag overflow_fallback, "
            "retain residual_vs_available_ms for S7 assembly / U3 continuity."
        ),
        "note": (
            "Proxy practice only. Operator commits to Gitea (card asks commit; "
            "local policy: human commits)."
        ),
    }

    plan_path = OUT_CORPUS / f"adaptive_rates_{ALGO_VERSION}_{DATE}.json"
    plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT_CORPUS / "adaptive_rates_latest.json").write_text(
        json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # CSV for S6 tooling
    csv_path = OUT_CORPUS / f"adaptive_rates_{DATE}.csv"
    lines = [
        "block_id,generated_duration_ms,tts_window_ms,available_window_ms,rate_raw,rate_applied,path,residual_vs_available_ms"
    ]
    for r in rows:
        lines.append(
            f"{r['block_id']},{r['generated_duration_ms']},{r['tts_window_ms']},"
            f"{r['available_window_ms']},{r['rate_raw']},{r['rate_applied']},{r['path']},"
            f"{r['residual_vs_available_ms']}"
        )
    csv_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if MANIFEST.exists():
        man = load_json(MANIFEST)
        man["selected_adaptive_rates"] = str(plan_path.relative_to(ROOT)).replace("\\", "/")
        man["adaptive_rate_algo_version"] = ALGO_VERSION
        man["adaptive_rate_clamp"] = {"min": RATE_MIN, "max": RATE_MAX}
        MANIFEST.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print()
    print(
        f"Summary: in_band={len(in_band)} underfill_1x={len(underfill)} "
        f"overflow_fallback={len(overflow_fallback)}"
    )
    print(f"Wrote {plan_path.relative_to(ROOT)}")
    print(f"Wrote {csv_path.relative_to(ROOT)}")
    if args.apply_audio:
        print(f"Adapted audio: {OUT_AUDIO.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
