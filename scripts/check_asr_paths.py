#!/usr/bin/env python3
"""
AVL-20 — Sanity-check ASR / corpus paths before S4 freeze.

Reports missing required archives and optional review exports.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED = [
    ROOT / "docs" / "s3" / "asr" / "primary_pass_summary.json",
    ROOT / "docs" / "s3" / "asr" / "whisper_large_v3_comparison_summary.json",
    ROOT / "docs" / "s3" / "asr" / "quebecois-asr-error-taxonomy.json",
    ROOT / "scripts" / "asr_srt_tools.py",
    ROOT / "scripts" / "export_asr_review.py",
    ROOT / "scripts" / "run_whisper_local_primary.py",
    ROOT / "corpus" / "manifest.json",
    ROOT / "corpus" / "v1_raw_asr" / "manifest.json",
    ROOT / "corpus" / "v2_language_correction" / "manifest.json",
    ROOT / "corpus" / "v3_speaker_split_correction" / "manifest.json",
    ROOT / "corpus" / "v4_timing_boundary_correction" / "manifest.json",
]

OPTIONAL = [
    ROOT / "assets" / "s3" / "asr" / "whisper_local_diarize" / "primary_pass_v1" / "segments.json",
    ROOT / "assets" / "s3" / "asr" / "whisper_local_diarize" / "primary_pass_v1" / "run_metadata.json",
    ROOT / "assets" / "s3" / "asr" / "review" / "primary_pass_v1.srt",
    ROOT / "docs" / "s3" / "asr" / "review_exports" / "drift_review_demo.csv",
    ROOT / "docs" / "s3" / "asr" / "review_exports" / "drift_review_demo.xlsx",
]


def main() -> int:
    missing_req = [p for p in REQUIRED if not p.exists()]
    missing_opt = [p for p in OPTIONAL if not p.exists()]
    print("REQUIRED missing:", "none" if not missing_req else "")
    for p in missing_req:
        print(" -", p.relative_to(ROOT))
    print("OPTIONAL missing (regenerate if needed):", "none" if not missing_opt else "")
    for p in missing_opt:
        print(" -", p.relative_to(ROOT))
    return 1 if missing_req else 0


if __name__ == "__main__":
    raise SystemExit(main())
