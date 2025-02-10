#!/usr/bin/env python3
"""
AVL-44 — Verify assembly lineage QC package pointers exist (fail closed).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LATEST = ROOT / "corpus" / "assembly" / "assembly_lineage_qc_package_latest.json"


def main() -> int:
    errors: list[str] = []
    if not LATEST.exists():
        print("FAIL: missing assembly_lineage_qc_package_latest.json", file=sys.stderr)
        return 1

    pkg = json.loads(LATEST.read_text(encoding="utf-8"))
    required = [
        pkg.get("assembly_report"),
        pkg.get("system_qc_report"),
        pkg.get("system_qc_findings_csv"),
        pkg.get("block_lineage_csv"),
        pkg.get("document"),
        pkg.get("mix_notes"),
        pkg.get("qc_checklist"),
        (pkg.get("timeline_project") or {}).get("source_video"),
    ]
    exports = pkg.get("exports") or {}
    for key in (
        "deliverable_dual_audio_mp4",
        "en_alternate_wav_44100",
        "fr_bed_wav_16000",
        "monitor_mix_mp3_44100",
    ):
        required.append(exports.get(key))

    upstream = pkg.get("upstream_inputs") or {}
    for key in (
        "adaptive_rates",
        "block_rate_log",
        "rate_cap_lock",
        "compression_rule",
        "voice_map",
        "voice_lookup",
    ):
        rel = upstream.get(key)
        if not rel:
            errors.append(f"missing upstream_inputs.{key}")
        else:
            path = ROOT / rel
            if not path.exists():
                errors.append(f"missing upstream {key}: {rel}")
            if key == "voice_map" and Path(rel).name == "voice_map_latest.json":
                errors.append(
                    "upstream voice_map must be speaker_voice_map_latest.json (AVL-45)"
                )

    for rel in required:
        if not rel:
            errors.append(f"missing pointer in package: {rel!r}")
            continue
        path = ROOT / rel
        # Media may be gitignored; warn but do not fail if missing on this workstation
        if rel.startswith("assets/") and not path.exists():
            print(f"WARN: media path not present locally (may be gitignored): {rel}")
            continue
        if not path.exists():
            errors.append(f"missing artifact: {rel}")

    if not pkg.get("block_lineage"):
        errors.append("block_lineage empty")
    if pkg.get("reproducible_from_stored_artifacts") is not True:
        errors.append("reproducible_from_stored_artifacts must be true")
    if pkg.get("leo_master_claim") is True:
        errors.append("leo_master_claim must be false for this proxy package")

    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1

    print(f"PASS: assembly package {pkg.get('package_id')} pointers OK")
    print(f"  blocks={len(pkg.get('block_lineage') or [])}")
    print(f"  deliverable={exports.get('deliverable_dual_audio_mp4')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
