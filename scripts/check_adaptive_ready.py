#!/usr/bin/env python3
"""
AVL-33 — Pre-adaptive readiness check (S6 entry).

Fail closed if voice map, generated clips, overflow set, or synced
timing-window overflow flags are missing/inconsistent.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    errors: list[str] = []
    manifest_path = ROOT / "corpus" / "manifest.json"
    if not manifest_path.exists():
        print("FAIL - missing corpus/manifest.json")
        return 1
    manifest = load_json(manifest_path)

    voice_lookup = ROOT / "corpus" / "tts" / "voice_lookup_latest.json"
    lineage = ROOT / "corpus" / "tts" / "clips_lineage_264_latest.json"
    overflow = ROOT / "corpus" / "tts" / "initial_overflow_set_latest.json"
    windows = ROOT / "corpus" / "v4_timing_boundary_correction" / "timing_windows.json"

    for label, path in (
        ("voice_lookup", voice_lookup),
        ("clips_lineage", lineage),
        ("overflow_set", overflow),
        ("timing_windows", windows),
    ):
        if not path.exists():
            errors.append(f"missing {label}: {path.relative_to(ROOT).as_posix()}")

    if errors:
        print("FAIL - not ready for adaptive timing")
        for e in errors:
            print(" -", e)
        return 1

    lin = load_json(lineage)
    generated = [
        r for r in (lin.get("rows") or []) if r.get("validation_status") == "generated_proxy"
    ]
    placeholders = [
        r
        for r in (lin.get("rows") or [])
        if r.get("validation_status") == "placeholder_leo_master"
    ]
    if not generated:
        errors.append("no generated_proxy clips in lineage")

    missing_audio = []
    for r in generated:
        rel = r.get("path")
        if not rel or not (ROOT / rel).exists():
            missing_audio.append(r.get("block_id"))
    if missing_audio:
        errors.append(f"missing audio for blocks: {', '.join(missing_audio)}")

    # Placeholders must not enter adaptive input
    bad_ph = [r for r in placeholders if r.get("path")]
    if bad_ph:
        errors.append(f"{len(bad_ph)} placeholder rows unexpectedly have audio paths")

    ov = load_json(overflow)
    ov_ids = {x["block_id"] for x in (ov.get("overflow_set") or [])}

    win_doc = load_json(windows)
    if not win_doc.get("overflow_measured"):
        errors.append(
            "timing_windows.json overflow_measured is not true "
            "(re-run scripts/measure_timing_overflow.py)"
        )
    flagged = {
        w["block_id"]
        for w in (win_doc.get("windows") or [])
        if w.get("overflow_flag") is True
    }
    if flagged != ov_ids:
        errors.append(
            f"overflow_flag mismatch: windows={sorted(flagged)} overflow_set={sorted(ov_ids)}"
        )

    lookup = load_json(voice_lookup)
    for sid in {r.get("speaker_id") for r in generated}:
        if not sid:
            continue
        row = lookup.get("by_speaker_id", {}).get(sid)
        if not row or not row.get("profile_id"):
            errors.append(f"generated clip speaker {sid} has no voice assignment")

    print(
        f"clips: generated={len(generated)} placeholders={len(placeholders)} "
        f"(placeholders excluded from adaptive)"
    )
    print(f"overflow_set: {sorted(ov_ids)} (count={len(ov_ids)})")
    print(f"voice_lookup: OK ({voice_lookup.relative_to(ROOT).as_posix()})")

    if errors:
        print("FAIL - not ready for adaptive timing")
        for e in errors:
            print(" -", e)
        return 1

    print("OK - ready for adaptive timing / assembly upstream")
    print(f"pack: {manifest.get('approved_pack_id')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
