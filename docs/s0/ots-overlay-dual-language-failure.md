# S0 — OTS overlay dual-language failure (proxy practice)

**YouTrack:** AVL-2  
**Sprint:** S0 - OTS Baseline (1–12 Jul 2024)  
**Date recorded:** 2024-07-05  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — proxy practice (same 1 min file as AVL-1)

## Purpose

Test all-in-one / off-the-shelf dubbing overlay on the mixed French source. Record that English is overlaid while French remains audible. Note why ElevenLabs/HeyGen/Synthesia-class tools are insufficient (no clean stems, no adequate isolation). Keep samples/notes for S0 evidence.

## Proxy source

| Item | Value |
|------|--------|
| File | `assets/source/proxy_fr_youtube_short_story.mp4` |
| Scope | 1 min proxy (not Leo ~17 min master) |

## Test method (OTS overlay simulation)

OTS dubbing tools typically overlay English on the full mixed bed without removing original dialogue. Reproduced that failure mode:

1. Extract French bed → `assets/s0/ots/proxy_fr_bed.wav`
2. Generate English TTS overlay → `assets/s0/ots/proxy_en_overlay_tts.mp3`
3. Mix both at equal level (no stem replace) → `assets/s0/ots/proxy_ots_dual_language_failure.wav`

## Observed result

| Check | Result |
|-------|--------|
| English audible after overlay | Yes |
| French still audible | Yes |
| Clean English-only bed | No |
| Acceptable without stems | No |

**Conclusion:** Overlay-style OTS dubbing on a mixed master produces dual-language audio. Without dialogue isolation or clean stems, French remains under English.

## Why ElevenLabs / HeyGen / Synthesia-class tools are insufficient

| Tool expectation | This source reality |
|------------------|---------------------|
| Clean vocal stem or replaceable dialogue | Single mixed program bed; no stems |
| Overlay English on full mix | French stays audible under English |
| Adequate isolation on mixed master | Not achieved; feeds U1 separation work |

## Samples (local / gitignored)

| File | Role |
|------|------|
| `assets/s0/ots/proxy_fr_bed.wav` | Extracted French bed |
| `assets/s0/ots/proxy_en_overlay_tts.mp3` | English overlay stand-in |
| `assets/s0/ots/proxy_ots_dual_language_failure.wav` | Dual-language failure mix |

Listen to the failure mix: French and English are both audible.

## Record location

| Artifact | Path |
|----------|------|
| This note | `docs/s0/ots-overlay-dual-language-failure.md` |
| Samples | `assets/s0/ots/` |
| Experiment log | `docs/experiment-log.md` |
