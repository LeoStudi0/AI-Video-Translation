#!/usr/bin/env python3
"""
AVL-52 — Prepare / register higher-quality U1 continuity test masters.

Builds Leo-shaped mono 16 kHz baseline from the proxy, registers stereo mix,
and packages stem-available Demucs derivatives for comparison — without
rewriting the AVL-12 mono negative finding.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from evidence_io import write_dated_immutable  # noqa: E402
DATE = "2025-03-11"
OUT = ROOT / "assets" / "s9" / "u1_masters"
CORPUS = ROOT / "corpus" / "u1_continuity"
PROXY = ROOT / "assets" / "source" / "proxy_fr_youtube_short_story.mp4"
DEMUCS = ROOT / "assets" / "s1" / "demucs" / "htdemucs"
CLIPS = [
    "01_isolated_speech",
    "02_speech_over_music",
    "03_overlapping_dialogue",
    "04_high_sfx",
]


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, capture_output=True)


def ffprobe_audio(path: Path) -> dict:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_entries",
            "stream=codec_name,sample_rate,channels,channel_layout:format=duration",
            "-of",
            "json",
            str(path),
        ],
        text=True,
    )
    data = json.loads(out)
    stream = (data.get("streams") or [{}])[0]
    fmt = data.get("format") or {}
    return {
        "codec": stream.get("codec_name"),
        "sample_rate_hz": int(stream["sample_rate"]) if stream.get("sample_rate") else None,
        "channels": stream.get("channels"),
        "channel_layout": stream.get("channel_layout"),
        "duration_s": float(fmt["duration"]) if fmt.get("duration") else None,
    }


def main() -> int:
    if not PROXY.exists():
        print(f"FAIL: missing proxy {PROXY}")
        return 1
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("FAIL: ffmpeg/ffprobe required")
        return 1

    OUT.mkdir(parents=True, exist_ok=True)
    CORPUS.mkdir(parents=True, exist_ok=True)
    mono_dir = OUT / "TM_BASE_MONO16"
    stereo_dir = OUT / "TM_STEREO_MIX"
    stem_dir = OUT / "TM_STEM_AVAILABLE"
    for d in (mono_dir, stereo_dir, stem_dir):
        d.mkdir(parents=True, exist_ok=True)

    # --- TM-BASE-MONO16: Leo-shaped mono 16 kHz from proxy (comparison baseline shape) ---
    mono_wav = mono_dir / "proxy_leo_shaped_mono_16k.wav"
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(PROXY),
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            str(mono_wav),
        ]
    )

    # --- TM-STEREO-MIX: native stereo extract @ 44.1 kHz ---
    stereo_wav = stereo_dir / "proxy_stereo_44100.wav"
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(PROXY),
            "-vn",
            "-ac",
            "2",
            "-ar",
            "44100",
            str(stereo_wav),
        ]
    )
    # Copy pointer to source MP4 (no re-encode of picture)
    (stereo_dir / "SOURCE_POINTER.txt").write_text(
        "source_mp4=assets/source/proxy_fr_youtube_short_story.mp4\n",
        encoding="utf-8",
    )

    # --- TM-STEM-AVAILABLE: Demucs vocals + no_vocals per clip (estimated stems) ---
    stem_clips = []
    for clip in CLIPS:
        src = DEMUCS / clip
        vocals = src / "vocals.wav"
        bed = src / "no_vocals.wav"
        if not vocals.exists() or not bed.exists():
            raise SystemExit(
                f"missing Demucs stems for {clip} under {src} "
                "(fail closed — TM_STEM_AVAILABLE requires C1–C4)"
            )
        dest = stem_dir / clip
        dest.mkdir(parents=True, exist_ok=True)
        v_out = dest / "stem_vocals.wav"
        b_out = dest / "stem_instrumental_bed.wav"
        mix_out = dest / "remix_stereo_from_stems.wav"
        shutil.copyfile(vocals, v_out)
        shutil.copyfile(bed, b_out)
        # Remix stems to stereo for continuity listening (L=bed+vox, R=bed+vox) mono-safe
        run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(v_out),
                "-i",
                str(b_out),
                "-filter_complex",
                "[0:a][1:a]amix=inputs=2:duration=longest:normalize=0,aformat=channel_layouts=stereo[m]",
                "-map",
                "[m]",
                "-ar",
                "44100",
                str(mix_out),
            ]
        )
        stem_clips.append(
            {
                "clip_id": clip,
                "vocals": str(v_out.relative_to(ROOT)).replace("\\", "/"),
                "instrumental_bed": str(b_out.relative_to(ROOT)).replace("\\", "/"),
                "remix_stereo": str(mix_out.relative_to(ROOT)).replace("\\", "/"),
                "stem_origin": str(src.relative_to(ROOT)).replace("\\", "/"),
                "stem_type": "algorithmic_demucs_htdemucs_estimate",
            }
        )

    masters = [
        {
            "master_id": "TM_BASE_MONO16",
            "class": "leo_shaped_baseline",
            "channels": 1,
            "sample_rate_hz": 16000,
            "stems_available": False,
            "path": str(mono_wav.relative_to(ROOT)).replace("\\", "/"),
            "probe": ffprobe_audio(mono_wav),
            "purpose": "Match Leo documentary shape (mono 16 kHz) for fair A/B vs higher-quality classes",
            "rights": {
                "status": "project_proxy_derivative",
                "note": (
                    "Derived from proxy_fr_youtube_short_story.mp4 for internal R&D only. "
                    "Not Leo documentary master. Not for external redistribution."
                ),
            },
        },
        {
            "master_id": "TM_STEREO_MIX",
            "class": "stereo_mixed_no_stems",
            "channels": 2,
            "sample_rate_hz": 44100,
            "stems_available": False,
            "path": str(stereo_wav.relative_to(ROOT)).replace("\\", "/"),
            "source_mp4": "assets/source/proxy_fr_youtube_short_story.mp4",
            "probe": ffprobe_audio(stereo_wav),
            "purpose": "Stereo mixed master vs mono baseline (H-U1-S9-01 material class)",
            "rights": {
                "status": "project_proxy_practice",
                "note": (
                    "YouTube French learner short used as S0–S8 proxy. "
                    "Rights limited to internal project vault / R&D comparison. "
                    "Not a claim of production license for commercial release."
                ),
            },
        },
        {
            "master_id": "TM_STEM_AVAILABLE",
            "class": "stem_available_estimated",
            "channels": "per_stem",
            "sample_rate_hz": 44100,
            "stems_available": True,
            "path": str(stem_dir.relative_to(ROOT)).replace("\\", "/"),
            "clips": stem_clips,
            "purpose": (
                "Stem-available class for U1 continuity: vocals + instrumental bed "
                "from Demucs htdemucs (estimated). Compare bed preservation when stems exist."
            ),
            "rights": {
                "status": "project_proxy_algorithmic_derivative",
                "note": (
                    "Stems are Demucs estimates from the same proxy — not production stems "
                    "from Leo documentary. Internal R&D comparison only."
                ),
            },
            "honesty": "Estimated stems ≠ clean production stems; still a different material class than mono-only.",
        },
        {
            "master_id": "TM_LEO_DOC_DEFERRED",
            "class": "leo_documentary_master",
            "channels": 1,
            "sample_rate_hz": 16000,
            "stems_available": False,
            "path": None,
            "status": "not_selected_this_card",
            "purpose": "True Leo ~17:17 mono 16 kHz documentary — Track A baseline context only",
            "rights": {
                "status": "leo_studio_owned_deferred",
                "note": (
                    "Leo documentary master remains the Track A negative-finding context. "
                    "Not re-exported here; S9 uses proxy-derived higher-quality classes only."
                ),
            },
        },
    ]

    differences = [
        {
            "vs": "TM_BASE_MONO16",
            "field": "channels",
            "baseline": 1,
            "TM_STEREO_MIX": 2,
            "TM_STEM_AVAILABLE": "stems + remix stereo",
            "TM_LEO_DOC_DEFERRED": 1,
        },
        {
            "vs": "TM_BASE_MONO16",
            "field": "sample_rate_hz",
            "baseline": 16000,
            "TM_STEREO_MIX": 44100,
            "TM_STEM_AVAILABLE": 44100,
            "TM_LEO_DOC_DEFERRED": 16000,
        },
        {
            "vs": "TM_BASE_MONO16",
            "field": "stems_available",
            "baseline": False,
            "TM_STEREO_MIX": False,
            "TM_STEM_AVAILABLE": True,
            "TM_LEO_DOC_DEFERRED": False,
        },
        {
            "vs": "TM_BASE_MONO16",
            "field": "centre_channel_cues",
            "baseline": "none (mono)",
            "TM_STEREO_MIX": "possible L/R / mid-side cues",
            "TM_STEM_AVAILABLE": "explicit vocals vs bed stems",
            "TM_LEO_DOC_DEFERRED": "none (mono combined)",
        },
    ]

    report = {
        "ticket": "AVL-52",
        "sprint": "S9",
        "date_recorded": DATE,
        "owner": "Olivier Gingras-Audet",
        "gitea_user": "olivier-leo-studio",
        "document": "docs/s9/u1-higher-quality-test-masters.md",
        "hypothesis_ids": ["H-U1-S9-01", "H-U1-S9-02", "H-U1-S9-03"],
        "mono_gate_preserved": True,
        "avl12_rewrite_forbidden": True,
        "masters": masters,
        "source_differences": differences,
        "selected_for_s9_tests": [
            "TM_BASE_MONO16",
            "TM_STEREO_MIX",
            "TM_STEM_AVAILABLE",
        ],
        "not_selected": ["TM_LEO_DOC_DEFERRED"],
        "note": (
            "Higher-quality = stereo and/or stem-available relative to mono 16 kHz baseline. "
            "Does not reverse Track A mono separation failure."
        ),
    }

    if len(stem_clips) < len(CLIPS):
        raise SystemExit(
            f"stem pack incomplete: got {len(stem_clips)} / {len(CLIPS)} clips"
        )

    out_json = CORPUS / f"u1_test_masters_{DATE}.json"
    latest = CORPUS / "u1_test_masters_latest.json"
    payload = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    meta = write_dated_immutable(out_json, latest, payload)

    man = ROOT / "corpus" / "manifest.json"
    if man.exists():
        m = json.loads(man.read_text(encoding="utf-8"))
        m["selected_u1_test_masters"] = str(out_json.relative_to(ROOT)).replace("\\", "/")
        m["selected_u1_test_masters_id"] = f"u1_test_masters_{DATE}"
        man.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Masters registered: {len(report['selected_for_s9_tests'])} selected")
    print(f"Mono baseline: {mono_wav.relative_to(ROOT)}")
    print(f"Stereo mix: {stereo_wav.relative_to(ROOT)}")
    print(f"Stem clips: {len(stem_clips)}")
    print(f"Wrote {out_json.relative_to(ROOT)} (dated_kept={meta['dated_kept_immutable']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
