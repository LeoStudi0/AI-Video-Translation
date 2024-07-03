# S0 — Source audio characterization (proxy practice)

**YouTrack:** AVL-1  
**Sprint:** S0 - OTS Baseline (1–12 Jul 2024)  
**Date recorded:** 2024-07-01  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — proxy practice (1 min French learner MP4; not Leo ~17 min master)

## Purpose

Confirm and record source format notes for S0 evidence before OTS / separation work.  
**This run uses the proxy file** instead of the Leo documentary master.

## Source file

| Item | Value |
|------|--------|
| Original name | French Short Story for Beginners (with English Translation).mp4 |
| Stored as | `assets/source/proxy_fr_youtube_short_story.mp4` (gitignored) |
| Role | Proxy practice source for S0 |

## Card target vs measured (ffprobe 2024-07-01)

| Property | Card / Leo baseline target | Measured on proxy |
|----------|----------------------------|-------------------|
| Container | MP3 | MP4 (isom) |
| Audio codec | MP3 | AAC (LC) |
| Channels | Mono (1) | Stereo (2) |
| Sample rate | 16 kHz | 44100 Hz |
| Duration | ~17 min | ~60 s |
| Content | Combined dialogue/music/SFX | French narration (+ possible light bed); single mixed stream |
| Stems | None | None provided |

## What was checked

1. **Format** — Probed with ffprobe; audio is AAC stereo 44.1 kHz inside MP4 (not MP3 mono 16 kHz).
2. **Mix type** — Single combined audio stream; no alternate stem package.
3. **Stem availability** — Confirmed absent for this proxy file.
4. **Downstream constraint** — Any later English TTS/mix still starts from this mixed bed; isolation is required for clean replace (feeds U1).

## Negative findings relevant to S0

- Cannot assume centre-channel vocal extraction (stereo yes, but still a mixed program bed, not stems).
- Cannot assume clean vocal stem for dubbing replace.
- OTS overlay tools that expect stems will leave original French audible under English (feeds AVL-2).

## Record location

| Artifact | Path |
|----------|------|
| This note | `docs/s0/source-audio-characterization.md` |
| Proxy media | `assets/source/proxy_fr_youtube_short_story.mp4` |
| Experiment log | `docs/experiment-log.md` |
