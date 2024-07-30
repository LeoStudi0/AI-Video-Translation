#!/usr/bin/env python3
"""AVL-5: run Demucs v4 htdemucs two-stem vocals on S1 clip set."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CLIPS = ROOT / "assets" / "s1" / "clips"
OUT = ROOT / "assets" / "s1" / "demucs"
NAMES = [
    "01_isolated_speech.wav",
    "02_speech_over_music.wav",
    "03_overlapping_dialogue.wav",
    "04_high_sfx.wav",
]


def main() -> int:
    inputs = [str(CLIPS / n) for n in NAMES if (CLIPS / n).exists()]
    if len(inputs) != 4:
        print("Missing clips under assets/s1/clips — run AVL-4 first.", file=sys.stderr)
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-m", "demucs", "-n", "htdemucs", "-o", str(OUT), "--two-stems", "vocals", *inputs]
    print(" ".join(cmd))
    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())
