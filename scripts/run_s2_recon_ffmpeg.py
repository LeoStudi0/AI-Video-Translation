#!/usr/bin/env python3
"""
AVL-9 — FFmpeg centre-channel subtraction, dynamic EQ, gating, recombination (S2).

Uses stereo audio from clip MP4s (WAV clips are mono and unsuitable for centre cancel).

Outputs under assets/s2/recon/<clip_slug>/:
  stereo_source.wav
  mid.wav / side.wav
  centre_sub_side_only.wav      (L-R / side emphasis — classic centre cancel)
  mid_eq_cut.wav                (speech-band cut on mid)
  mid_gated.wav                 (gate on mid)
  recombined_eq.wav             (processed mid EQ + side)
  recombined_gate.wav           (processed mid gate + side)
  recombined_eq_gate.wav        (EQ then gate on mid + side)
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLIPS = ROOT / "assets" / "s1" / "clips"
OUT = ROOT / "assets" / "s2" / "recon"
MANIFEST = ROOT / "assets" / "s2" / "recon_manifest.json"

SLUGS = [
    "01_isolated_speech",
    "02_speech_over_music",
    "03_overlapping_dialogue",
    "04_high_sfx",
]


def ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    base = Path.home() / "AppData/Local/Microsoft/WinGet/Packages"
    matches = sorted(base.glob("Gyan.FFmpeg*/**/bin/ffmpeg.exe")) if base.exists() else []
    if matches:
        return str(matches[-1])
    raise SystemExit("ffmpeg not on PATH (and no Winget Gyan.FFmpeg found)")


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd))
    try:
        subprocess.check_call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as e:
        err = (e.stderr or b"").decode("utf-8", errors="replace")
        print(err[-2000:] if err else "(no stderr)", file=sys.stderr)
        raise


def extract_stereo(mp4: Path, wav: Path) -> None:
    run(
        [
            ffmpeg(),
            "-y",
            "-i",
            str(mp4),
            "-vn",
            "-ac",
            "2",
            "-ar",
            "44100",
            "-acodec",
            "pcm_s16le",
            str(wav),
        ]
    )


def process_clip(slug: str) -> dict:
    mp4 = CLIPS / f"{slug}.mp4"
    if not mp4.exists():
        raise SystemExit(f"Missing {mp4}")

    dest = OUT / slug
    dest.mkdir(parents=True, exist_ok=True)
    stereo = dest / "stereo_source.wav"
    extract_stereo(mp4, stereo)

    mid = dest / "mid.wav"
    side = dest / "side.wav"
    # Mid = (L+R)/2, Side = (L-R)/2 as mono stems
    run(
        [
            ffmpeg(),
            "-y",
            "-i",
            str(stereo),
            "-af",
            "pan=mono|c0=0.5*c0+0.5*c1",
            str(mid),
        ]
    )
    run(
        [
            ffmpeg(),
            "-y",
            "-i",
            str(stereo),
            "-af",
            "pan=mono|c0=0.5*c0+-0.5*c1",
            str(side),
        ]
    )

    # Method A: centre-channel subtraction → keep side only (karaoke-style)
    centre_sub = dest / "centre_sub_side_only.wav"
    shutil.copy2(side, centre_sub)

    # Method B: dynamic-ish EQ on mid — cut speech band 300–3500 Hz (two peaking cuts)
    mid_eq = dest / "mid_eq_cut.wav"
    run(
        [
            ffmpeg(),
            "-y",
            "-i",
            str(mid),
            "-af",
            "equalizer=f=800:t=q:w=1.0:g=-12,equalizer=f=2000:t=q:w=1.0:g=-10,equalizer=f=3000:t=q:w=0.8:g=-8",
            str(mid_eq),
        ]
    )

    # Method C: gate on mid (attenuate when mid is “speechy” / loud)
    mid_gate = dest / "mid_gated.wav"
    run(
        [
            ffmpeg(),
            "-y",
            "-i",
            str(mid),
            "-af",
            "agate=threshold=0.12:ratio=4:attack=5:release=80:makeup=1",
            str(mid_gate),
        ]
    )

    # Method D: EQ then gate on mid
    mid_eq_gate = dest / "mid_eq_gated.wav"
    run(
        [
            ffmpeg(),
            "-y",
            "-i",
            str(mid),
            "-af",
            "equalizer=f=800:t=q:w=1.0:g=-12,equalizer=f=2000:t=q:w=1.0:g=-10,agate=threshold=0.12:ratio=4:attack=5:release=80",
            str(mid_eq_gate),
        ]
    )

    def recombine(mid_path: Path, out_name: str) -> Path:
        out = dest / out_name
        # mid + side → stereo-ish mono sum for review bed
        run(
            [
                ffmpeg(),
                "-y",
                "-i",
                str(mid_path),
                "-i",
                str(side),
                "-filter_complex",
                "[0:a][1:a]amix=inputs=2:duration=first:dropout_transition=0,volume=2",
                str(out),
            ]
        )
        return out

    recombine(mid_eq, "recombined_eq.wav")
    recombine(mid_gate, "recombined_gate.wav")
    recombine(mid_eq_gate, "recombined_eq_gate.wav")

    return {
        "slug": slug,
        "dir": str(dest.relative_to(ROOT)).replace("\\", "/"),
        "methods": [
            "centre_sub_side_only",
            "recombined_eq",
            "recombined_gate",
            "recombined_eq_gate",
        ],
    }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for slug in SLUGS:
        print("CLIP", slug)
        rows.append(process_clip(slug))
    MANIFEST.write_text(
        json.dumps(
            {
                "ticket": "AVL-9",
                "sprint": "S2",
                "methods": {
                    "centre_sub_side_only": "Keep L-R side; cancel correlated centre",
                    "recombined_eq": "Speech-band EQ cut on mid + side",
                    "recombined_gate": "Gate on mid + side",
                    "recombined_eq_gate": "EQ then gate on mid + side",
                },
                "clips": rows,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print("Wrote", MANIFEST)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
