#!/usr/bin/env python3
"""
AVL-15 — Optional paid OpenAI path: gpt-4o-transcribe-diarize.

Blocked without OPENAI_API_KEY / billing. Prefer the free local substitute:
  scripts/run_whisper_local_primary.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "assets" / "source" / "proxy_fr_youtube_short_story.mp4"
OUT_DIR = ROOT / "assets" / "s3" / "asr" / "gpt4o_transcribe_diarize"
RUN_ID = "primary_pass_v1"

MODEL = "gpt-4o-transcribe-diarize"
RESPONSE_FORMAT = "diarized_json"
CHUNKING_STRATEGY = "auto"
LANGUAGE = "fr"
TEMPERATURE = 0.0

# Archive target from Leo ~17 min documentary evidence; proxy will be far lower.
LEO_TARGET_SEGMENTS = 254


def load_dotenv() -> None:
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = val


def _winget_ffmpeg_bin() -> Path | None:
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
        raise SystemExit("ffmpeg/ffprobe not found (Winget: Gyan.FFmpeg).")
    return ffmpeg, ffprobe


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_duration_s(ffprobe: str, path: Path) -> float:
    out = subprocess.check_output(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def extract_audio(ffmpeg: str, source: Path, wav_out: Path) -> None:
    """Mono 16 kHz PCM WAV — matches Leo master rate; good for ASR upload size."""
    wav_out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(source),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-acodec",
        "pcm_s16le",
        str(wav_out),
    ]
    print("+", " ".join(cmd))
    subprocess.check_call(cmd)


def normalize_segments(raw: dict) -> list[dict]:
    segs = raw.get("segments") or []
    out: list[dict] = []
    for i, s in enumerate(segs, start=1):
        out.append(
            {
                "id": i,
                "start": s.get("start"),
                "end": s.get("end"),
                "speaker": s.get("speaker"),
                "text": (s.get("text") or "").strip(),
            }
        )
    return out


def run_transcription(audio_path: Path) -> dict:
    from openai import OpenAI

    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise SystemExit(
            "OPENAI_API_KEY missing. Set env var or add it to ai-video/.env "
            "(see .env.example)."
        )

    client = OpenAI(api_key=api_key)
    with audio_path.open("rb") as audio_file:
        result = client.audio.transcriptions.create(
            model=MODEL,
            file=audio_file,
            response_format=RESPONSE_FORMAT,
            chunking_strategy=CHUNKING_STRATEGY,
            language=LANGUAGE,
            temperature=TEMPERATURE,
        )

    if hasattr(result, "model_dump"):
        return result.model_dump()
    if isinstance(result, dict):
        return result
    # Fallback for unexpected SDK shapes
    return json.loads(result if isinstance(result, str) else str(result))


def main() -> int:
    parser = argparse.ArgumentParser(description="AVL-15 gpt-4o-transcribe-diarize primary pass")
    parser.add_argument(
        "--source",
        type=Path,
        default=DEFAULT_SOURCE,
        help="Source media (default: proxy MP4)",
    )
    parser.add_argument(
        "--skip-extract",
        action="store_true",
        help="Reuse existing prepared WAV if present",
    )
    args = parser.parse_args()
    load_dotenv()

    source = args.source.resolve()
    if not source.exists():
        print(f"Source not found: {source}", file=sys.stderr)
        return 1

    run_dir = OUT_DIR / RUN_ID
    run_dir.mkdir(parents=True, exist_ok=True)
    wav_path = run_dir / "source_mono_16k.wav"

    ffmpeg, ffprobe = which_ffmpeg()
    if not args.skip_extract or not wav_path.exists():
        extract_audio(ffmpeg, source, wav_path)

    duration_s = probe_duration_s(ffprobe, wav_path)
    source_sha = file_sha256(source)
    wav_sha = file_sha256(wav_path)

    print(f"Calling {MODEL} on {wav_path.name} ({duration_s:.1f}s)…")
    raw = run_transcription(wav_path)
    segments = normalize_segments(raw)

    raw_path = run_dir / "raw_diarized.json"
    segs_path = run_dir / "segments.json"
    meta_path = run_dir / "run_metadata.json"
    docs_copy = ROOT / "docs" / "s3" / "asr" / "primary_pass_summary.json"

    raw_path.write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")
    segs_path.write_text(json.dumps(segments, ensure_ascii=False, indent=2), encoding="utf-8")

    metadata = {
        "ticket": "AVL-15",
        "sprint": "S3",
        "date_recorded": "2024-09-24",
        "owner": "Emil Karachun",
        "run_id": RUN_ID,
        "model": MODEL,
        "settings": {
            "response_format": RESPONSE_FORMAT,
            "chunking_strategy": CHUNKING_STRATEGY,
            "language": LANGUAGE,
            "temperature": TEMPERATURE,
            "endpoint": "/v1/audio/transcriptions",
        },
        "source": {
            "path": str(source.relative_to(ROOT)).replace("\\", "/"),
            "role": "proxy_practice"
            if "proxy" in source.name.lower()
            else "leo_or_other",
            "sha256": source_sha,
            "duration_s_prepared": round(duration_s, 3),
            "prepared_wav": str(wav_path.relative_to(ROOT)).replace("\\", "/"),
            "prepared_wav_sha256": wav_sha,
            "prepared_format": "mono PCM s16le 16 kHz",
        },
        "results": {
            "segment_count": len(segments),
            "leo_target_segment_count": LEO_TARGET_SEGMENTS,
            "meets_leo_target": len(segments) == LEO_TARGET_SEGMENTS,
            "speakers": sorted(
                {s["speaker"] for s in segments if s.get("speaker") is not None}
            ),
            "full_text_chars": len((raw.get("text") or "")),
        },
        "archived_at_utc": datetime.now(timezone.utc).isoformat(),
        "notes": (
            "Proxy ~60s practice source will not reach ~254 segments "
            "(that figure is from the Leo ~17 min Québécois documentary). "
            "Re-run with Leo master when available; keep this archive immutable."
        ),
    }
    meta_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")

    docs_copy.parent.mkdir(parents=True, exist_ok=True)
    # Committable summary without full transcript dump if huge; include counts + paths.
    summary = {
        **metadata,
        "segment_preview": segments[:5],
        "archive_paths": {
            "raw_diarized": str(raw_path.relative_to(ROOT)).replace("\\", "/"),
            "segments": str(segs_path.relative_to(ROOT)).replace("\\", "/"),
            "metadata": str(meta_path.relative_to(ROOT)).replace("\\", "/"),
        },
    }
    docs_copy.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Segments: {len(segments)} (Leo target ~{LEO_TARGET_SEGMENTS})")
    print(f"Archived: {run_dir}")
    print(f"Summary:  {docs_copy}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
