#!/usr/bin/env python3
"""
AVL-27 — Sanity-check corpus pack / SRT / speaker-table paths before TTS (S5).
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED = [
    ROOT / "corpus" / "manifest.json",
    ROOT / "corpus" / "TTS_RULE_LOCK.md",
    ROOT / "corpus" / "v1_raw_asr" / "segments.json",
    ROOT / "corpus" / "v2_language_correction" / "segments.json",
    ROOT / "corpus" / "v3_speaker_split_correction" / "segments.json",
    ROOT / "corpus" / "v4_timing_boundary_correction" / "segments.json",
    ROOT / "corpus" / "v4_timing_boundary_correction" / "timing_windows.json",
    ROOT / "corpus" / "srt" / "fr_v1_2024-10-25.srt",
    ROOT / "corpus" / "srt" / "fr_v2_2024-10-25.srt",
    ROOT / "corpus" / "srt" / "index.json",
    ROOT / "corpus" / "speaker_table" / "speaker_table_270_2024-10-28.json",
    ROOT / "corpus" / "speaker_table" / "correction_notes.json",
    ROOT / "docs" / "s4" / "corpus-pack-index.json",
    ROOT / "docs" / "s4" / "corpus-pack-evidence-gate.md",
    ROOT / "scripts" / "asr_srt_tools.py",
    ROOT / "scripts" / "export_asr_review.py",
    ROOT / "scripts" / "build_fr_srt_v1_v2.py",
    ROOT / "scripts" / "build_speaker_table_270.py",
]

OPTIONAL = [
    ROOT / "corpus" / "srt" / "fr_v1_latest.srt",
    ROOT / "corpus" / "srt" / "fr_v2_latest.srt",
    ROOT / "corpus" / "speaker_table" / "speaker_table_270_latest.json",
]


def main() -> int:
    missing_req = [p for p in REQUIRED if not p.exists()]
    missing_opt = [p for p in OPTIONAL if not p.exists()]
    print("REQUIRED missing:", "none" if not missing_req else "")
    for p in missing_req:
        print(" -", p.relative_to(ROOT))
    print("OPTIONAL missing:", "none" if not missing_opt else "")
    for p in missing_opt:
        print(" -", p.relative_to(ROOT))
    return 1 if missing_req else 0


if __name__ == "__main__":
    raise SystemExit(main())
