# S1 — Demucs v4 (htdemucs) vocal attenuation (proxy practice)

**YouTrack:** AVL-5  
**Sprint:** S1 - Separation A (29 Jul–9 Aug 2024)  
**Date recorded:** 2024-07-30  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — proxy practice on C1–C4

## Purpose

Test Demucs v4 **htdemucs** vocal attenuation on representative clips. Log residual French, metallic/phase artifacts, music loss, and SFX damage. Keep before/after samples and settings.

## Settings

| Setting | Value |
|---------|--------|
| Tool | Demucs (Python) |
| Model | `htdemucs` |
| Mode | `--two-stems vocals` → `vocals.wav` + `no_vocals.wav` |
| Device | CPU |
| Inputs | AVL-4 clips C1–C4 |
| Output | `assets/s1/demucs/htdemucs/<clip_id>/` |
| Command | `python -m demucs -n htdemucs -o assets/s1/demucs --two-stems vocals <clips...>` |
| Helper | `scripts/run_demucs_htdemucs.py` |

## Before / after

| Clip | Before | Vocals | No vocals (candidate bed) |
|------|--------|--------|---------------------------|
| C1 | `assets/s1/clips/01_isolated_speech.wav` | `…/01_isolated_speech/vocals.wav` | `…/no_vocals.wav` |
| C2 | `…/02_speech_over_music.wav` | `…/02_speech_over_music/vocals.wav` | `…/no_vocals.wav` |
| C3 | `…/03_overlapping_dialogue.wav` | `…/03_overlapping_dialogue/vocals.wav` | `…/no_vocals.wav` |
| C4 | `…/04_high_sfx.wav` | `…/04_high_sfx/vocals.wav` | `…/no_vocals.wav` |

## RMS energy (proxy)

| Clip | vocals / orig | no_vocals / orig |
|------|---------------|------------------|
| C1 | 0.994 | 0.023 |
| C2 | 0.995 | 0.020 |
| C3 | 0.987 | 0.024 |
| C4 | 0.984 | 0.023 |

## Failure-mode log

| Mode | Observation |
|------|-------------|
| Residual French / speech in bed | **Low** in `no_vocals` (~2% RMS) |
| Metallic / phase artifacts | Possible at split edges — listen vocals vs original |
| Music loss | **Severe** — bed nearly empty on speech-heavy proxy |
| SFX damage | **High risk** — non-speech energy pulled into vocals; bed unusable |

**Verdict:** Vocal attenuation removes speech but does **not** leave a usable music/SFX bed on this proxy. U1 hypothesis not accepted for deliverable path; continue UVR/MDX tests.

## Record location

| Artifact | Path |
|----------|------|
| This note | `docs/s1/demucs-htdemucs-vocal-attenuation.md` |
| Samples | `assets/s1/demucs/htdemucs/` (gitignored) |
| Experiment log | `docs/experiment-log.md` |
