#!/usr/bin/env python3
"""
AVL-16 — Whisper large-v3 comparison on representative clips (C1–C4).

Compares faster-whisper/large-v3 vs the AVL-15 primary model (small) on the
same clip set. Archives outputs + a diff report for error analysis.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLIPS = ROOT / "assets" / "s1" / "clips"
OUT = ROOT / "assets" / "s3" / "asr" / "whisper_large_v3_comparison"
RUN_ID = "comparison_v1"
PRIMARY_MODEL = "small"
COMPARE_MODEL = "large-v3"
LANGUAGE = "fr"
BEAM_SIZE = 5

CLIP_DEFS = [
    {
        "id": "C1",
        "slug": "01_isolated_speech",
        "category": "isolated_speech",
        "proxy_start_s": 0.0,
        "proxy_end_s": 12.0,
    },
    {
        "id": "C2",
        "slug": "02_speech_over_music",
        "category": "speech_over_music",
        "proxy_start_s": 12.0,
        "proxy_end_s": 27.0,
    },
    {
        "id": "C3",
        "slug": "03_overlapping_dialogue",
        "category": "overlapping_dialogue",
        "proxy_start_s": 27.0,
        "proxy_end_s": 42.0,
    },
    {
        "id": "C4",
        "slug": "04_high_sfx",
        "category": "high_sfx",
        "proxy_start_s": 42.0,
        "proxy_end_s": 60.1,
    },
]


def _winget_ffmpeg_bin() -> Path | None:
    base = Path.home() / "AppData/Local/Microsoft/WinGet/Packages"
    if not base.exists():
        return None
    matches = sorted(base.glob("Gyan.FFmpeg*/**/bin/ffmpeg.exe"))
    return matches[-1].parent if matches else None


def which_ffmpeg() -> str:
    ffmpeg = shutil.which("ffmpeg") or ""
    if ffmpeg:
        return ffmpeg
    winget_bin = _winget_ffmpeg_bin()
    if winget_bin and (winget_bin / "ffmpeg.exe").exists():
        return str(winget_bin / "ffmpeg.exe")
    raise SystemExit("ffmpeg not found")


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_16k_mono(ffmpeg: str, src: Path, dst: Path) -> None:
    if dst.exists() and dst.stat().st_size > 0:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(src),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-acodec",
        "pcm_s16le",
        str(dst),
    ]
    print("+", " ".join(cmd))
    subprocess.check_call(cmd)


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text or "")
    text = text.lower().strip()
    text = re.sub(r"[^\w\sàâäæçéèêëïîôùûüÿœ'-]", " ", text, flags=re.UNICODE)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def token_set(text: str) -> set[str]:
    return {t for t in normalize_text(text).split() if t}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def seq_ratio(a: str, b: str) -> float:
    from difflib import SequenceMatcher

    return SequenceMatcher(None, normalize_text(a), normalize_text(b)).ratio()


def transcribe(wav_path: Path, model_name: str, model_cache: dict) -> dict:
    from faster_whisper import WhisperModel

    if model_name not in model_cache:
        print(f"Loading faster-whisper/{model_name} (CPU int8)…")
        model_cache[model_name] = WhisperModel(
            model_name, device="cpu", compute_type="int8"
        )
    model = model_cache[model_name]
    segments_iter, info = model.transcribe(
        str(wav_path),
        language=LANGUAGE,
        beam_size=BEAM_SIZE,
        vad_filter=True,
        word_timestamps=False,
    )
    segments = []
    for i, seg in enumerate(segments_iter, start=1):
        segments.append(
            {
                "id": i,
                "start": round(float(seg.start), 3),
                "end": round(float(seg.end), 3),
                "text": (seg.text or "").strip(),
                "avg_logprob": None
                if seg.avg_logprob is None
                else round(float(seg.avg_logprob), 4),
            }
        )
    full_text = " ".join(s["text"] for s in segments).strip()
    return {
        "model": f"faster-whisper/{model_name}",
        "language": info.language,
        "language_probability": round(float(info.language_probability), 4),
        "duration": round(float(info.duration), 3),
        "segment_count": len(segments),
        "text": full_text,
        "segments": segments,
    }


def primary_pass_slice(primary_segments: list[dict], start: float, end: float) -> dict:
    """Map AVL-15 full-proxy segments into a clip time window (proxy timeline)."""
    texts = []
    kept = []
    for s in primary_segments:
        s0, s1 = float(s["start"]), float(s["end"])
        if s1 <= start or s0 >= end:
            continue
        # Clip-relative times
        kept.append(
            {
                "id": len(kept) + 1,
                "start": round(max(0.0, s0 - start), 3),
                "end": round(min(end - start, s1 - start), 3),
                "text": s.get("text", ""),
                "speaker": s.get("speaker"),
                "source": "primary_pass_window",
            }
        )
        texts.append(s.get("text", ""))
    text = " ".join(texts).strip()
    return {
        "model": "avl15_primary_window",
        "segment_count": len(kept),
        "text": text,
        "segments": kept,
    }


def compare_pair(label_a: str, a: dict, label_b: str, b: dict) -> dict:
    ta, tb = a.get("text", ""), b.get("text", "")
    sa, sb = token_set(ta), token_set(tb)
    only_a = sorted(sa - sb)
    only_b = sorted(sb - sa)
    return {
        "a": label_a,
        "b": label_b,
        "segment_count_a": a.get("segment_count"),
        "segment_count_b": b.get("segment_count"),
        "segment_count_delta": (b.get("segment_count") or 0)
        - (a.get("segment_count") or 0),
        "char_len_a": len(ta),
        "char_len_b": len(tb),
        "token_jaccard": round(jaccard(sa, sb), 4),
        "sequence_ratio": round(seq_ratio(ta, tb), 4),
        "tokens_only_in_a": only_a[:40],
        "tokens_only_in_b": only_b[:40],
        "text_a": ta,
        "text_b": tb,
    }


def load_primary_segments() -> list[dict]:
    path = (
        ROOT
        / "assets"
        / "s3"
        / "asr"
        / "whisper_local_diarize"
        / "primary_pass_v1"
        / "segments.json"
    )
    if not path.exists():
        # Fall back to docs summary preview only if archive missing
        summary = ROOT / "docs" / "s3" / "asr" / "primary_pass_summary.json"
        if summary.exists():
            data = json.loads(summary.read_text(encoding="utf-8"))
            return data.get("segment_preview") or []
        raise SystemExit("AVL-15 primary segments missing — run primary pass first.")
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    ffmpeg = which_ffmpeg()
    run_dir = OUT / RUN_ID
    prep_dir = run_dir / "clips_16k"
    run_dir.mkdir(parents=True, exist_ok=True)

    primary_segments = load_primary_segments()
    model_cache: dict = {}
    per_clip: list[dict] = []

    for clip in CLIP_DEFS:
        src = CLIPS / f"{clip['slug']}.wav"
        if not src.exists():
            print(f"Missing clip: {src}", file=sys.stderr)
            return 1
        wav16 = prep_dir / f"{clip['slug']}_16k.wav"
        ensure_16k_mono(ffmpeg, src, wav16)

        print(f"=== {clip['id']} {clip['slug']} ===")
        primary_model_run = transcribe(wav16, PRIMARY_MODEL, model_cache)
        large_run = transcribe(wav16, COMPARE_MODEL, model_cache)
        primary_window = primary_pass_slice(
            primary_segments, clip["proxy_start_s"], clip["proxy_end_s"]
        )

        entry = {
            **clip,
            "wav_sha256": file_sha256(wav16),
            "primary_model_on_clip": primary_model_run,
            "large_v3_on_clip": large_run,
            "primary_pass_window": primary_window,
            "diffs": {
                "small_vs_large_v3": compare_pair(
                    f"faster-whisper/{PRIMARY_MODEL}",
                    primary_model_run,
                    f"faster-whisper/{COMPARE_MODEL}",
                    large_run,
                ),
                "primary_pass_window_vs_large_v3": compare_pair(
                    "avl15_primary_window",
                    primary_window,
                    f"faster-whisper/{COMPARE_MODEL}",
                    large_run,
                ),
            },
        }
        per_clip.append(entry)
        (run_dir / f"{clip['id']}_{clip['slug']}.json").write_text(
            json.dumps(entry, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    # Aggregate metrics
    j_small_large = [c["diffs"]["small_vs_large_v3"]["sequence_ratio"] for c in per_clip]
    j_win_large = [
        c["diffs"]["primary_pass_window_vs_large_v3"]["sequence_ratio"] for c in per_clip
    ]

    report = {
        "ticket": "AVL-16",
        "sprint": "S3",
        "date_recorded": "2024-09-26",
        "owner": "Emil Karachun",
        "run_id": RUN_ID,
        "settings": {
            "primary_model": f"faster-whisper/{PRIMARY_MODEL}",
            "comparison_model": f"faster-whisper/{COMPARE_MODEL}",
            "language": LANGUAGE,
            "beam_size": BEAM_SIZE,
            "device": "cpu",
            "compute_type": "int8",
            "vad_filter": True,
            "clips": "S1 C1–C4 representative set",
        },
        "summary": {
            "clip_count": len(per_clip),
            "mean_sequence_ratio_small_vs_large_v3": round(
                sum(j_small_large) / len(j_small_large), 4
            ),
            "mean_sequence_ratio_primary_window_vs_large_v3": round(
                sum(j_win_large) / len(j_win_large), 4
            ),
            "per_clip_sequence_ratio_small_vs_large_v3": {
                c["id"]: c["diffs"]["small_vs_large_v3"]["sequence_ratio"]
                for c in per_clip
            },
            "per_clip_segment_counts": {
                c["id"]: {
                    "small": c["primary_model_on_clip"]["segment_count"],
                    "large_v3": c["large_v3_on_clip"]["segment_count"],
                    "primary_window": c["primary_pass_window"]["segment_count"],
                }
                for c in per_clip
            },
        },
        "clips": [
            {
                "id": c["id"],
                "slug": c["slug"],
                "category": c["category"],
                "diffs": c["diffs"],
                "texts": {
                    "small": c["primary_model_on_clip"]["text"],
                    "large_v3": c["large_v3_on_clip"]["text"],
                    "primary_window": c["primary_pass_window"]["text"],
                },
            }
            for c in per_clip
        ],
        "working_assumptions_need_validation": [
            {
                "id": "WA-01",
                "assumption": "faster-whisper/large-v3 is a fair stand-in for card text 'Whisper large-v3' on this CPU host.",
                "status": "working",
                "validate_how": "Spot-check vs openai-whisper large-v3 or GPU float16 run on one clip.",
            },
            {
                "id": "WA-02",
                "assumption": "Proxy French learner narration approximates Québécois documentary ASR error classes.",
                "status": "needs_validation",
                "validate_how": "Re-run C1–C4 cut from Leo master; compare error taxonomy.",
            },
            {
                "id": "WA-03",
                "assumption": "Clip category labels (overlap / SFX / music) remain meaningful for ASR stress.",
                "status": "needs_validation",
                "validate_how": "Confirm categories against real documentary stems when available.",
            },
            {
                "id": "WA-04",
                "assumption": "Token Jaccard / sequence ratio are sufficient interim difference metrics before WER vs human ref.",
                "status": "needs_validation",
                "validate_how": "Build validated FR reference (S4) and compute WER/CER.",
            },
            {
                "id": "WA-05",
                "assumption": "Primary AVL-15 full-file segmentation windowed into clips is comparable to clip-native ASR.",
                "status": "working_with_caveat",
                "validate_how": "Prefer small-vs-large_v3 on identical clip WAVs as the primary A/B; treat window map as secondary.",
            },
            {
                "id": "WA-06",
                "assumption": "Neither small nor large-v3 output is safe for direct TTS without human corpus review.",
                "status": "working",
                "validate_how": "S4 corpus gate / linguistic review before TTS.",
            },
        ],
        "archived_at_utc": datetime.now(timezone.utc).isoformat(),
    }

    report_path = run_dir / "comparison_report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    docs_dir = ROOT / "docs" / "s3" / "asr"
    docs_dir.mkdir(parents=True, exist_ok=True)
    docs_report = docs_dir / "whisper_large_v3_comparison_summary.json"
    # Committable summary without huge per-segment dumps
    docs_payload = {
        k: report[k]
        for k in (
            "ticket",
            "sprint",
            "date_recorded",
            "owner",
            "run_id",
            "settings",
            "summary",
            "working_assumptions_need_validation",
            "archived_at_utc",
        )
    }
    docs_payload["clips"] = [
        {
            "id": c["id"],
            "slug": c["slug"],
            "category": c["category"],
            "sequence_ratio_small_vs_large_v3": c["diffs"]["small_vs_large_v3"][
                "sequence_ratio"
            ],
            "token_jaccard_small_vs_large_v3": c["diffs"]["small_vs_large_v3"][
                "token_jaccard"
            ],
            "segment_counts": report["summary"]["per_clip_segment_counts"][c["id"]],
            "tokens_only_in_small": c["diffs"]["small_vs_large_v3"]["tokens_only_in_a"][
                :20
            ],
            "tokens_only_in_large_v3": c["diffs"]["small_vs_large_v3"][
                "tokens_only_in_b"
            ][:20],
            "text_small": c["texts"]["small"],
            "text_large_v3": c["texts"]["large_v3"],
        }
        for c in report["clips"]
    ]
    docs_payload["archive_path"] = str(report_path.relative_to(ROOT)).replace("\\", "/")
    docs_report.write_text(
        json.dumps(docs_payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print("Mean seq ratio small vs large-v3:", report["summary"]["mean_sequence_ratio_small_vs_large_v3"])
    print("Wrote", report_path)
    print("Wrote", docs_report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
