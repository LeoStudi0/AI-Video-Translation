# S1 — Python/FFmpeg separation orchestration and A/B exports

**YouTrack:** AVL-7  
**Sprint:** S1 - Separation A (29 Jul–9 Aug 2024)  
**Date recorded:** 2024-08-01  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — orchestration scripts + A/B exports (proxy)

## Purpose

Standardize clip prep, naming, loudness, and A/B review exports via Python/FFmpeg for WS1 separation experiments (feeds AVL-4/5/6 review).

## Script

`scripts/separation_orchestrate.py`

```powershell
# regenerate standardized C1–C4 clips from proxy source
python scripts/separation_orchestrate.py prep

# build loudness-matched A/B review WAVs from Demucs + UVR/MDX outputs
python scripts/separation_orchestrate.py ab

# both
python scripts/separation_orchestrate.py all
```

Requires `ffmpeg` / `ffprobe` on PATH.

## Standards

| Item | Standard |
|------|----------|
| Clip audio | Mono, 44.1 kHz, PCM WAV |
| Clip names | `{nn}_{category}.wav` / `.mp4` (e.g. `01_isolated_speech.wav`) |
| Clip IDs | C1–C4 (isolated / speech+music / overlap / high-SFX) |
| Review loudness | FFmpeg `loudnorm` target **I = -23 LUFS**, TP = -1.5 dBTP |
| A/B order | **A = original**, short silence, **B = separated bed** (or vocals) |
| A/B names | `{clip_id}_{category}__ab_{method}__orig_vs_bed.wav` |

## Outputs

| Path | Role |
|------|------|
| `assets/s1/clips/` | Standardized clip prep |
| `assets/s1/ab_exports/` | A/B review WAVs (Demucs + UVR models) |
| `assets/s1/orchestration_manifest.json` | Naming + loudness + file index |

## Methods wired into A/B

- `demucs_htdemucs` — original vs `no_vocals` (+ vs `vocals`)
- `uvr_Kim_Vocal_2` — original vs Instrumental (+ vs Vocals)
- `uvr_UVR-MDX-NET-Inst_HQ_3` — original vs Instrumental (+ vs Vocals)

## How to review

Play any `assets/s1/ab_exports/*__orig_vs_bed.wav`: first segment is original, after the gap is the separated bed. Loudness is normalized for fair listening.

## Record location

| Artifact | Path |
|----------|------|
| This note | `docs/s1/separation-orchestration-ab.md` |
| Orchestrator | `scripts/separation_orchestrate.py` |
| Experiment log | `docs/experiment-log.md` |
