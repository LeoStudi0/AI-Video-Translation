#!/usr/bin/env python3
"""
AVL-27 — Enforce TTS corpus gate before translation/TTS work.

Exits non-zero if pack lock is missing/mismatched or if placeholder speaker rows
would be used.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def validated_speaker_rows(table: dict) -> list[dict]:
    rows = table.get("rows") or []
    return [r for r in rows if r.get("validation_status") == "validated_proxy"]


def main() -> int:
    parser = argparse.ArgumentParser(description="Check TTS corpus gate (AVL-26/27)")
    parser.add_argument(
        "--expect-pack",
        default=None,
        help="Expected approved_pack_id (default: read from corpus/manifest.json)",
    )
    args = parser.parse_args()

    manifest_path = ROOT / "corpus" / "manifest.json"
    lock_path = ROOT / "corpus" / "TTS_RULE_LOCK.md"
    table_path = ROOT / "corpus" / "speaker_table" / "speaker_table_270_latest.json"
    if not table_path.exists():
        table_path = ROOT / "corpus" / "speaker_table" / "speaker_table_270_2024-10-28.json"

    errors: list[str] = []
    if not manifest_path.exists():
        errors.append("missing corpus/manifest.json")
    if not lock_path.exists():
        errors.append("missing corpus/TTS_RULE_LOCK.md")

    if errors:
        print("FAIL")
        for e in errors:
            print(" -", e)
        return 1

    manifest = load_json(manifest_path)
    pack = manifest.get("approved_pack_id")
    expect = args.expect_pack or pack
    if not manifest.get("s4_gate_passed"):
        errors.append("s4_gate_passed is not true")
    if not manifest.get("tts_bulk_allowed"):
        errors.append("tts_bulk_allowed is not true")
    if not pack:
        errors.append("approved_pack_id missing")
    elif expect and pack != expect:
        errors.append(f"approved_pack_id {pack!r} != expected {expect!r}")
    if manifest.get("tts_bulk_requires_pack_id") not in (None, pack):
        errors.append("tts_bulk_requires_pack_id does not match approved_pack_id")

    if not table_path.exists():
        errors.append(f"missing speaker table {table_path}")
    else:
        table = load_json(table_path)
        validated = validated_speaker_rows(table)
        placeholders = [
            r for r in (table.get("rows") or []) if r.get("validation_status") == "placeholder_leo_master"
        ]
        if not validated:
            errors.append("no validated_proxy speaker rows")
        # Guard: never treat placeholders as ready
        bad = [r for r in validated if r.get("speaker_id") is None]
        if bad:
            errors.append(f"{len(bad)} validated rows missing speaker_id")
        print(
            f"speaker_table: validated={len(validated)} placeholders={len(placeholders)} "
            f"(placeholders excluded from TTS)"
        )

    if errors:
        print("FAIL — do not run bulk TTS")
        for e in errors:
            print(" -", e)
        return 1

    print(f"OK — bulk TTS allowed for pack {pack}")
    print(f"selected_fr_srt: {manifest.get('selected_fr_srt')}")
    print(f"selected_timing_windows: {manifest.get('selected_timing_windows')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
