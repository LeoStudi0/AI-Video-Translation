#!/usr/bin/env python3
"""
AVL-7 — Separation orchestration (Python / FFmpeg)

Standardizes:
  - clip prep from source (naming + mono 44.1 kHz WAV)
  - loudness normalization for review
  - A/B exports: original vs separated bed (and vocals)

Usage examples:
  python scripts/separation_orchestrate.py prep
  python scripts/separation_orchestrate.py ab
  python scripts/separation_orchestrate.py all
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets" / "source" / "proxy_fr_youtube_short_story.mp4"
CLIPS = ROOT / "assets" / "s1" / "clips"
AB_DIR = ROOT / "assets" / "s1" / "ab_exports"
MANIFEST = ROOT / "assets" / "s1" / "orchestration_manifest.json"

# Standard clip plan (seconds) — same categories as AVL-4
CLIP_PLAN = [
    {"id": "C1", "slug": "01_isolated_speech", "label": "isolated_speech", "start": 0, "dur": 12},
    {"id": "C2", "slug": "02_speech_over_music", "label": "speech_over_music", "start": 12, "dur": 15},
    {"id": "C3", "slug": "03_overlapping_dialogue", "label": "overlapping_dialogue", "start": 27, "dur": 15},
    {"id": "C4", "slug": "04_high_sfx", "label": "high_sfx", "start": 42, "dur": 18},
]

# Target review loudness (LUFS). EBU R128-ish review level for A/B.
TARGET_I = -23.0
TARGET_TP = -1.5
TARGET_LRA = 11.0

SAMPLE_RATE = 44100
CHANNELS = 1


def _winget_ffmpeg_bin() -> Path | None:
    """Fallback for Windows Winget Gyan.FFmpeg installs when PATH is stale."""
    base = Path.home() / "AppData/Local/Microsoft/WinGet/Packages"
    if not base.exists():
        return None
    matches = sorted(base.glob("Gyan.FFmpeg*/**/bin/ffmpeg.exe"))
    return matches[-1].parent if matches else None


def which_ffmpeg() -> tuple[str, str]:
    ffmpeg = shutil.which("ffmpeg") or ""
    ffprobe = shutil.which("ffprobe") or ""
    if not ffmpeg or not ffprobe:
        winget_bin = _winget_ffmpeg_bin()
        if winget_bin:
            cand_ff = winget_bin / "ffmpeg.exe"
            cand_probe = winget_bin / "ffprobe.exe"
            if cand_ff.exists() and cand_probe.exists():
                return str(cand_ff), str(cand_probe)
        raise SystemExit(
            "ffmpeg/ffprobe not found. Install FFmpeg or add it to PATH "
            "(Winget: Gyan.FFmpeg)."
        )
    return ffmpeg, ffprobe


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd))
    subprocess.check_call(cmd)


def prep_clips(source: Path = SOURCE) -> list[dict]:
    """Cut standardized mono 44.1 kHz WAV (+ MP4 picture copy) from source."""
    ffmpeg, _ = which_ffmpeg()
    if not source.exists():
        raise SystemExit(f"Missing source: {source}")

    CLIPS.mkdir(parents=True, exist_ok=True)
    rows = []
    for c in CLIP_PLAN:
        wav = CLIPS / f"{c['slug']}.wav"
        mp4 = CLIPS / f"{c['slug']}.mp4"
        run(
            [
                ffmpeg,
                "-y",
                "-ss",
                str(c["start"]),
                "-t",
                str(c["dur"]),
                "-i",
                str(source),
                "-vn",
                "-ac",
                str(CHANNELS),
                "-ar",
                str(SAMPLE_RATE),
                "-acodec",
                "pcm_s16le",
                str(wav),
            ]
        )
        run(
            [
                ffmpeg,
                "-y",
                "-ss",
                str(c["start"]),
                "-t",
                str(c["dur"]),
                "-i",
                str(source),
                "-c",
                "copy",
                str(mp4),
            ]
        )
        rows.append(
            {
                "id": c["id"],
                "slug": c["slug"],
                "label": c["label"],
                "start_s": c["start"],
                "dur_s": c["dur"],
                "wav": str(wav.relative_to(ROOT)).replace("\\", "/"),
                "mp4": str(mp4.relative_to(ROOT)).replace("\\", "/"),
                "sample_rate": SAMPLE_RATE,
                "channels": CHANNELS,
            }
        )
    return rows


def loudnorm_filter() -> str:
    return (
        f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}:"
        f"print_format=summary"
    )


def normalize_wav(ffmpeg: str, src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    run(
        [
            ffmpeg,
            "-y",
            "-i",
            str(src),
            "-af",
            loudnorm_filter(),
            "-ar",
            str(SAMPLE_RATE),
            "-ac",
            str(CHANNELS),
            "-acodec",
            "pcm_s16le",
            str(dst),
        ]
    )


def concat_ab(ffmpeg: str, a: Path, b: Path, out: Path, gap_ms: int = 400) -> None:
    """Sequential A/B: original then bed, with short silence gap, loudness-matched.

    Uses filter_complex concat (Windows-safe; avoids concat demuxer path quoting bugs).
    """
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.parent / "_tmp"
    tmp.mkdir(exist_ok=True)
    a_n = tmp / f"{out.stem}__a.wav"
    b_n = tmp / f"{out.stem}__b.wav"
    normalize_wav(ffmpeg, a, a_n)
    normalize_wav(ffmpeg, b, b_n)
    gap_s = gap_ms / 1000.0
    # Normalize each input, insert silence, concat — no demuxer list file.
    run(
        [
            ffmpeg,
            "-y",
            "-i",
            str(a_n),
            "-i",
            str(b_n),
            "-filter_complex",
            (
                f"aevalsrc=0:d={gap_s}:s={SAMPLE_RATE}:c=mono[gap];"
                f"[0:a][gap][1:a]concat=n=3:v=0:a=1[out]"
            ),
            "-map",
            "[out]",
            "-acodec",
            "pcm_s16le",
            str(out),
        ]
    )


def find_separation_pairs() -> list[dict]:
    """Discover Demucs / UVR beds to A/B against originals."""
    pairs = []
    demucs_root = ROOT / "assets" / "s1" / "demucs" / "htdemucs"
    for c in CLIP_PLAN:
        orig = CLIPS / f"{c['slug']}.wav"
        nov = demucs_root / c["slug"] / "no_vocals.wav"
        voc = demucs_root / c["slug"] / "vocals.wav"
        if orig.exists() and nov.exists():
            pairs.append(
                {
                    "method": "demucs_htdemucs",
                    "clip_id": c["id"],
                    "slug": c["slug"],
                    "original": orig,
                    "bed": nov,
                    "vocals": voc if voc.exists() else None,
                }
            )

    uvr_root = ROOT / "assets" / "s1" / "uvr_mdx"
    for model_dir in sorted(uvr_root.glob("*")):
        if not model_dir.is_dir() or model_dir.name.startswith("_"):
            continue
        for c in CLIP_PLAN:
            orig = CLIPS / f"{c['slug']}.wav"
            clip_dir = model_dir / c["slug"]
            if not clip_dir.exists():
                continue
            inst = next(clip_dir.glob("*Instrumental*.wav"), None)
            vocals = next(clip_dir.glob("*Vocals*.wav"), None)
            if orig.exists() and inst is not None:
                pairs.append(
                    {
                        "method": f"uvr_{model_dir.name}",
                        "clip_id": c["id"],
                        "slug": c["slug"],
                        "original": orig,
                        "bed": inst,
                        "vocals": vocals,
                    }
                )
    return pairs


def export_ab() -> list[dict]:
    ffmpeg, _ = which_ffmpeg()
    AB_DIR.mkdir(parents=True, exist_ok=True)
    exports = []
    for p in find_separation_pairs():
        # Naming: {clip_id}_{label}__ab_{method}__orig_vs_bed.wav
        label = next(x["label"] for x in CLIP_PLAN if x["id"] == p["clip_id"])
        method = p["method"].replace("-", "_").replace(" ", "_")
        out_name = f"{p['clip_id']}_{label}__ab_{method}__orig_vs_bed.wav"
        out = AB_DIR / out_name
        concat_ab(ffmpeg, p["original"], p["bed"], out)
        row = {
            "clip_id": p["clip_id"],
            "method": p["method"],
            "ab_file": str(out.relative_to(ROOT)).replace("\\", "/"),
            "loudness_target_I": TARGET_I,
            "order": "A=original, gap, B=separated_bed",
        }
        if p.get("vocals") and Path(p["vocals"]).exists():
            voc_out = AB_DIR / f"{p['clip_id']}_{label}__ab_{method}__orig_vs_vocals.wav"
            concat_ab(ffmpeg, p["original"], Path(p["vocals"]), voc_out)
            row["ab_vocals_file"] = str(voc_out.relative_to(ROOT)).replace("\\", "/")
        exports.append(row)
        print("A/B:", out.name)
    return exports


def write_manifest(prep_rows: list[dict] | None, ab_rows: list[dict] | None) -> None:
    data = {
        "ticket": "AVL-7",
        "naming": {
            "clips": "{nn}_{category}.wav|mp4",
            "ab": "{clip_id}_{category}__ab_{method}__orig_vs_bed.wav",
        },
        "audio_standard": {
            "sample_rate": SAMPLE_RATE,
            "channels": CHANNELS,
            "codec": "pcm_s16le",
            "review_loudness_I_LUFS": TARGET_I,
            "review_true_peak_dBTP": TARGET_TP,
        },
        "clips": prep_rows or [],
        "ab_exports": ab_rows or [],
    }
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print("Wrote", MANIFEST)


def main() -> int:
    parser = argparse.ArgumentParser(description="AVL-7 separation orchestration")
    parser.add_argument("command", choices=["prep", "ab", "all", "manifest"])
    parser.add_argument("--source", type=Path, default=SOURCE)
    args = parser.parse_args()

    prep_rows = None
    ab_rows = None
    if args.command in ("prep", "all"):
        prep_rows = prep_clips(args.source)
    if args.command in ("ab", "all"):
        ab_rows = export_ab()
    if args.command == "manifest" and MANIFEST.exists():
        print(MANIFEST.read_text(encoding="utf-8"))
        return 0
    write_manifest(prep_rows, ab_rows)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as e:
        print("Command failed:", e, file=sys.stderr)
        raise SystemExit(e.returncode)
