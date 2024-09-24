# S3 — Primary ASR / diarization pass (free local substitute)

**YouTrack:** AVL-15  
**Sprint:** S3 - ASR Diarization (23 Sep–4 Oct 2024)  
**Date recorded:** 2024-09-24  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — **free local substitute** (OpenAI `gpt-4o-transcribe-diarize` blocked — no paid API)

## Purpose

Execute primary automated transcription/diarization on the source. Archive raw output with model/settings metadata. Card text targets OpenAI `gpt-4o-transcribe-diarize` (~254 segments on Leo ~17 min documentary). This run uses a **free local stack** on the **proxy** practice file.

## What ran

| Item | Value |
|------|--------|
| ASR | `faster-whisper` / `small` (CPU, int8) |
| Language | `fr` |
| Diarization | librosa MFCC mean+std + cosine agglomerative clustering |
| Source | `assets/source/proxy_fr_youtube_short_story.mp4` (~60 s) |
| Prepared audio | mono PCM s16le 16 kHz |

## Results (this archive)

| Metric | Value |
|--------|--------|
| Segment count | **7** |
| Leo target (card) | ~254 |
| Speakers | `SPEAKER_00` (1) — expected for single-narrator proxy |
| Unsafe for direct TTS | Yes — needs human review / corpus gate (S4) |

Full JSON: `docs/s3/asr/primary_pass_summary.json`  
Local archive (gitignored media tree): `assets/s3/asr/whisper_local_diarize/primary_pass_v1/`

## OpenAI path (not executed)

| Item | Status |
|------|--------|
| Model | `gpt-4o-transcribe-diarize` |
| Script kept | `scripts/run_gpt4o_transcribe_diarize.py` |
| Blocker | No paid `OPENAI_API_KEY` |

## How to re-run

```bash
pip install -r requirements-asr.txt
python scripts/run_whisper_local_primary.py
# optional larger model:
python scripts/run_whisper_local_primary.py --model medium
```

## Notes

- Proxy will not produce ~254 segments; re-run on Leo master when available.
- MFCC clustering is a lightweight free diarizer — not pyannote / not OpenAI diarize quality.
- Raw automation remains **unsafe for direct TTS** (U2 / S4 corpus work).
