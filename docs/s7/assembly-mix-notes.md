# S7 — Assembly mix notes (archived)

**YouTrack:** AVL-44 (archive) / AVL-40 (assembly)  
**Date recorded:** 2025-01-20  
**Owner:** Emmanuel Campeau (`emmanuel-leo-studio`)  
**Assembly run:** 2025-01-14 — `alternate_track_2025-01-14`  
**Architecture:** English alternate track over original French mix (AVL-12)

## Purpose

Store mix / mux decisions used for the proxy alternate-track deliverable so the export can be reproduced without re-deriving settings.

## Stream layout

| Stream | Rate | Role | Notes |
|--------|------|------|-------|
| Video | (source) | Picture | From `proxy_fr_youtube_short_story.mp4` |
| French bed | **16000 Hz** | Original mix (Leo-shaped) | Resampled from proxy AAC 44.1 kHz → 16 kHz |
| English alternate | **44100 Hz** | TTS dialogue track | Separate audio stream in dual-audio MP4 |
| Monitor mix (QC only) | **44100 Hz** | FR upsampled + EN | Not the dual-track deliverable |

## Placement / processing

| Rule | Value |
|------|-------|
| Picture alignment | Each clip delayed to FR window `start_s` (`adelay`) |
| Rate adaptation | FFmpeg `atempo` from per-block `rate_applied` |
| Automatic rate ceiling | **1.25×** (AVL-35) |
| Overflow blocks | Placed at 1.25×; **residual retained**; `overflow_flag=true` |
| Silent truncation | **Forbidden** (`silent_truncation=false` on all placed blocks) |
| Deliverable crossfade | **None** (hard joins on picture; abrupt gaps logged in QC) |
| Mux `-shortest` | **Forbidden** (AVL-45) — use `-t` picture duration |
| EN canvas | ≥ max fitted end so overflow spill is not program-end truncated |

## Monitor mix gains (QC)

| Parameter | Value | Source |
|-----------|-------|--------|
| FR volume (monitor) | **0.7** linear | `assemble_alternate_track.py` filtergraph |
| EN gain (monitor) | **0.0 dB** default (`--en-gain-db`) | CLI default on AVL-40 run |
| Mix mode | `amix` duration=longest, normalize=0 | Same script |

Re-run with a different monitor EN gain only affects the QC MP3, not the dual-audio deliverable streams.

## Dual-audio mux

- Container: MP4  
- Audio 0: French bed @ 16 kHz  
- Audio 1: English alternate @ 44.1 kHz  
- Listener selects EN track in player for alternate-language playback (FR remains present — expected under U1 Open).

## Honesty

- Proxy duration ~60 s; **Leo 00:17:17 not assembled** in this package.  
- Residual French under EN dialogue windows is architectural (alternate track), not a failed mute of FR.

## Linked artifacts

| Artifact | Path |
|----------|------|
| Assembly report | `corpus/assembly/alternate_track_assembly_2025-01-14.json` |
| Package index | `corpus/assembly/assembly_lineage_qc_package_2025-01-20.json` |
| Script | `scripts/assemble_alternate_track.py` |
