#!/usr/bin/env python3
"""AVL-14 helper: verify S1/S2 separation export paths exist (blocker triage)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED = [
    "assets/source/proxy_fr_youtube_short_story.mp4",
    "assets/s1/clips/01_isolated_speech.wav",
    "assets/s1/clips/04_high_sfx.wav",
    "scripts/separation_orchestrate.py",
    "scripts/run_demucs_htdemucs.py",
    "scripts/run_uvr_mdx.py",
    "scripts/run_s2_recon_ffmpeg.py",
    "docs/s2/separation-pack-evidence-gate.md",
    "docs/s2/u1-decision-alternate-track.md",
]

OPTIONAL_EXPORTS = [
    "assets/s1/demucs/htdemucs/01_isolated_speech/no_vocals.wav",
    "assets/s1/uvr_mdx/Kim_Vocal_2/01_isolated_speech",
    "assets/s1/ab_exports",
    "assets/s2/recon/01_isolated_speech/mid.wav",
    "assets/s2/avl10_ab",
]


def main() -> int:
    missing_req = [p for p in REQUIRED if not (ROOT / p).exists()]
    missing_opt = [p for p in OPTIONAL_EXPORTS if not (ROOT / p).exists()]
    print("REQUIRED missing:", missing_req or "none")
    print("OPTIONAL missing (regenerate if needed):", missing_opt or "none")
    return 1 if missing_req else 0


if __name__ == "__main__":
    raise SystemExit(main())
