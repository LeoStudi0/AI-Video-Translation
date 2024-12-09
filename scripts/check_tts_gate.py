#!/usr/bin/env python3
"""
AVL-27 / AVL-29 — Enforce TTS corpus + linguistic gates before bulk TTS.

Exits non-zero if pack lock is missing/mismatched, placeholder speaker rows
would be used, or Linguistic Reviewer EN sign-off is missing/not approved.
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


def resolve_signoff_path(manifest: dict) -> Path:
    rel = manifest.get("selected_en_linguistic_signoff")
    if rel:
        return ROOT / rel
    latest = ROOT / "corpus" / "en" / "linguistic_signoff_latest.json"
    if latest.exists():
        return latest
    dated = ROOT / "corpus" / "en" / "linguistic_signoff_2024-11-20.json"
    return dated


def check_linguistic_signoff(manifest: dict, errors: list[str]) -> None:
    """AVL-29: block bulk TTS until Linguistic Reviewer approves EN."""
    if manifest.get("en_linguistic_signoff_required") is False:
        print("linguistic_signoff: skipped (en_linguistic_signoff_required=false)")
        return

    path = resolve_signoff_path(manifest)
    if not path.exists():
        errors.append(
            f"missing EN linguistic sign-off ({path.relative_to(ROOT).as_posix()}) — "
            "bulk TTS blocked until AVL-29 approval"
        )
        return

    signoff = load_json(path)
    status = (signoff.get("status") or "").lower()
    if status != "approved":
        errors.append(
            f"linguistic sign-off status is {status!r} (need 'approved') — bulk TTS blocked"
        )

    pack = manifest.get("approved_pack_id")
    if signoff.get("approved_pack_id") and pack and signoff["approved_pack_id"] != pack:
        errors.append(
            f"sign-off pack {signoff['approved_pack_id']!r} != manifest pack {pack!r}"
        )

    # Reviewed paths must match selected EN pointers (if present)
    for key, field in (
        ("selected_en_script", "reviewed_en_script"),
        ("selected_en_srt", "reviewed_en_srt"),
    ):
        selected = manifest.get(key)
        reviewed = signoff.get(field)
        if selected and reviewed and selected != reviewed:
            errors.append(
                f"sign-off {field} {reviewed!r} != manifest {key} {selected!r} "
                "(EN changed — re-review required)"
            )

    print(
        f"linguistic_signoff: status={status!r} "
        f"file={path.relative_to(ROOT).as_posix()} "
        f"reviewer={signoff.get('reviewer')!r}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Check TTS corpus + linguistic gate (AVL-26/27/29)")
    parser.add_argument(
        "--expect-pack",
        default=None,
        help="Expected approved_pack_id (default: read from corpus/manifest.json)",
    )
    parser.add_argument(
        "--skip-linguistic",
        action="store_true",
        help="Skip AVL-29 linguistic check (lab only; not for bulk TTS)",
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
            r
            for r in (table.get("rows") or [])
            if r.get("validation_status") == "placeholder_leo_master"
        ]
        if not validated:
            errors.append("no validated_proxy speaker rows")
        bad = [r for r in validated if r.get("speaker_id") is None]
        if bad:
            errors.append(f"{len(bad)} validated rows missing speaker_id")
        print(
            f"speaker_table: validated={len(validated)} placeholders={len(placeholders)} "
            f"(placeholders excluded from TTS)"
        )

    if not args.skip_linguistic:
        check_linguistic_signoff(manifest, errors)
    else:
        print("linguistic_signoff: SKIPPED (--skip-linguistic; not for bulk TTS)")

    if errors:
        print("FAIL - do not run bulk TTS")
        for e in errors:
            print(" -", e)
        return 1

    print(f"OK - bulk TTS allowed for pack {pack}")
    print(f"selected_fr_srt: {manifest.get('selected_fr_srt')}")
    print(f"selected_en_srt: {manifest.get('selected_en_srt')}")
    print(f"selected_timing_windows: {manifest.get('selected_timing_windows')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
