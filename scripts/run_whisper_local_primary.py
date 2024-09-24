#!/usr/bin/env python3
"""
AVL-15 — Free local primary ASR + diarization (OpenAI substitute).

Uses faster-whisper for transcription and MFCC + clustering for speaker labels.
No paid API. Not gpt-4o-transcribe-diarize — labeled as such in metadata.

Archives under assets/s3/asr/whisper_local_diarize/.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import wave
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "assets" / "source" / "proxy_fr_youtube_short_story.mp4"
OUT_DIR = ROOT / "assets" / "s3" / "asr" / "whisper_local_diarize"
RUN_ID = "primary_pass_v1"

WHISPER_MODEL = "small"  # CPU-friendly; bump to medium/large-v3 if GPU available
LANGUAGE = "fr"
BEAM_SIZE = 5
VAD_FILTER = True
LEO_TARGET_SEGMENTS = 254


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


def load_wav_mono16k(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        assert wf.getnchannels() == 1
        assert wf.getsampwidth() == 2
        assert wf.getframerate() == 16000
        pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16)
    return pcm.astype(np.float32) / 32768.0


def transcribe(wav_path: Path, model_name: str = WHISPER_MODEL) -> tuple[list[dict], dict]:
    from faster_whisper import WhisperModel

    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segments_iter, info = model.transcribe(
        str(wav_path),
        language=LANGUAGE,
        beam_size=BEAM_SIZE,
        vad_filter=VAD_FILTER,
        word_timestamps=True,
    )
    segments: list[dict] = []
    for i, seg in enumerate(segments_iter, start=1):
        words = []
        if seg.words:
            for w in seg.words:
                words.append(
                    {
                        "start": round(float(w.start), 3),
                        "end": round(float(w.end), 3),
                        "word": w.word,
                        "probability": None
                        if w.probability is None
                        else round(float(w.probability), 4),
                    }
                )
        segments.append(
            {
                "id": i,
                "start": round(float(seg.start), 3),
                "end": round(float(seg.end), 3),
                "text": (seg.text or "").strip(),
                "avg_logprob": None
                if seg.avg_logprob is None
                else round(float(seg.avg_logprob), 4),
                "no_speech_prob": None
                if seg.no_speech_prob is None
                else round(float(seg.no_speech_prob), 4),
                "words": words,
            }
        )
    info_dict = {
        "language": info.language,
        "language_probability": round(float(info.language_probability), 4),
        "duration": round(float(info.duration), 3),
    }
    return segments, info_dict


def _mfcc_embed(chunk: np.ndarray, sr: int = 16000) -> np.ndarray:
    import librosa

    if chunk.size < int(sr * 0.2):
        return np.zeros(40, dtype=np.float32)
    mfcc = librosa.feature.mfcc(y=chunk, sr=sr, n_mfcc=20)
    # mean + std → 40-d embedding (no paid / no MSVC webrtcvad dependency)
    return np.concatenate([mfcc.mean(axis=1), mfcc.std(axis=1)]).astype(np.float32)


def diarize_segments(wav_path: Path, segments: list[dict]) -> list[dict]:
    """
    Local speaker labels via MFCC embeddings + agglomerative clustering.
    Single-narrator proxies often collapse to one speaker — expected.
    """
    from sklearn.cluster import AgglomerativeClustering

    if not segments:
        return []

    audio = load_wav_mono16k(wav_path)
    embeds = []
    for seg in segments:
        start = int(max(0.0, float(seg["start"])) * 16000)
        end = int(min(len(audio) / 16000.0, float(seg["end"])) * 16000)
        embeds.append(_mfcc_embed(audio[start:end]))

    X = np.stack(embeds, axis=0)
    n = len(segments)
    if n == 1:
        labels = [0]
    else:
        norms = np.linalg.norm(X, axis=1, keepdims=True) + 1e-8
        Xn = X / norms
        best_labels = [0] * n
        best_score = -1.0
        for k in range(1, min(4, n) + 1):
            if k == 1:
                labels_k = np.zeros(n, dtype=int)
                score = 0.0
            else:
                labels_k = AgglomerativeClustering(
                    n_clusters=k, metric="cosine", linkage="average"
                ).fit_predict(Xn)
                score = 0.0
                pairs = 0
                for a in range(n):
                    for b in range(a + 1, n):
                        if labels_k[a] != labels_k[b]:
                            score += 1.0 - float(np.dot(Xn[a], Xn[b]))
                            pairs += 1
                score = score / pairs if pairs else 0.0
            # Require clear separation before accepting multi-speaker split
            if k == 1 or (score > 0.12 and score >= best_score):
                best_score = score
                best_labels = labels_k.tolist()
        labels = best_labels

    out = []
    for seg, lab in zip(segments, labels):
        item = dict(seg)
        item["speaker"] = f"SPEAKER_{int(lab):02d}"
        out.append(item)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(
        description="AVL-15 free local Whisper ASR + MFCC diarize"
    )
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--skip-extract", action="store_true")
    parser.add_argument(
        "--model",
        default=WHISPER_MODEL,
        help="faster-whisper model size (default: small)",
    )
    args = parser.parse_args()
    model_name = args.model

    source = args.source.resolve()
    if not source.exists():
        print(f"Source not found: {source}", file=sys.stderr)
        return 1

    run_dir = OUT_DIR / RUN_ID
    run_dir.mkdir(parents=True, exist_ok=True)
    # Prefer already-prepared WAV from the gpt-4o prep path if present
    prepared_alt = (
        ROOT
        / "assets"
        / "s3"
        / "asr"
        / "gpt4o_transcribe_diarize"
        / "primary_pass_v1"
        / "source_mono_16k.wav"
    )
    wav_path = run_dir / "source_mono_16k.wav"

    ffmpeg, ffprobe = which_ffmpeg()
    if args.skip_extract and wav_path.exists():
        pass
    elif args.skip_extract and prepared_alt.exists():
        shutil.copy2(prepared_alt, wav_path)
    elif not args.skip_extract or not wav_path.exists():
        extract_audio(ffmpeg, source, wav_path)

    duration_s = probe_duration_s(ffprobe, wav_path)
    print(f"Transcribing with faster-whisper/{model_name} ({duration_s:.1f}s)…")
    asr_segments, asr_info = transcribe(wav_path, model_name=model_name)
    print(f"ASR segments: {len(asr_segments)}; diarizing…")
    diarized = diarize_segments(wav_path, asr_segments)

    raw = {
        "text": " ".join(s["text"] for s in diarized).strip(),
        "segments": diarized,
        "asr_info": asr_info,
    }

    raw_path = run_dir / "raw_diarized.json"
    segs_path = run_dir / "segments.json"
    meta_path = run_dir / "run_metadata.json"
    docs_copy = ROOT / "docs" / "s3" / "asr" / "primary_pass_summary.json"

    raw_path.write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")
    segs_path.write_text(json.dumps(diarized, ensure_ascii=False, indent=2), encoding="utf-8")

    speakers = sorted({s["speaker"] for s in diarized})
    metadata = {
        "ticket": "AVL-15",
        "sprint": "S3",
        "date_recorded": "2024-09-24",
        "owner": "Emil Karachun",
        "run_id": RUN_ID,
        "status": "complete_free_local_substitute",
        "openai_primary": {
            "model": "gpt-4o-transcribe-diarize",
            "status": "blocked_no_paid_api_key",
            "note": "Card text names OpenAI; this archive is the free practice substitute.",
        },
        "model": f"faster-whisper/{model_name}",
        "diarization": "librosa_mfcc_mean_std + AgglomerativeClustering(cosine)",
        "settings": {
            "language": LANGUAGE,
            "beam_size": BEAM_SIZE,
            "vad_filter": VAD_FILTER,
            "device": "cpu",
            "compute_type": "int8",
            "prepared_format": "mono PCM s16le 16 kHz",
        },
        "source": {
            "path": str(source.relative_to(ROOT)).replace("\\", "/"),
            "role": "proxy_practice"
            if "proxy" in source.name.lower()
            else "leo_or_other",
            "sha256": file_sha256(source),
            "duration_s_prepared": round(duration_s, 3),
            "prepared_wav": str(wav_path.relative_to(ROOT)).replace("\\", "/"),
            "prepared_wav_sha256": file_sha256(wav_path),
        },
        "results": {
            "segment_count": len(diarized),
            "leo_target_segment_count": LEO_TARGET_SEGMENTS,
            "meets_leo_target": len(diarized) == LEO_TARGET_SEGMENTS,
            "speakers": speakers,
            "speaker_count": len(speakers),
            "full_text_chars": len(raw["text"]),
            "asr_info": asr_info,
        },
        "archived_at_utc": datetime.now(timezone.utc).isoformat(),
        "notes": (
            "Proxy ~60s will not reach ~254 segments (Leo ~17 min documentary figure). "
            "Re-run on Leo master when available. Unsafe for direct TTS without human review."
        ),
    }
    meta_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")

    docs_copy.parent.mkdir(parents=True, exist_ok=True)
    summary = {
        **metadata,
        "segment_preview": diarized[:8],
        "archive_paths": {
            "raw_diarized": str(raw_path.relative_to(ROOT)).replace("\\", "/"),
            "segments": str(segs_path.relative_to(ROOT)).replace("\\", "/"),
            "metadata": str(meta_path.relative_to(ROOT)).replace("\\", "/"),
        },
    }
    docs_copy.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Segments: {len(diarized)} (Leo target ~{LEO_TARGET_SEGMENTS})")
    print(f"Speakers: {speakers}")
    print(f"Archived: {run_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
