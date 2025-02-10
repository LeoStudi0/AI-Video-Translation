# AVL-40 — Assemble English alternate track over French mix

**Date recorded:** 2025-01-14  
**Sprint:** S7 - Assembly (13–24 Jan 2025)  
**Owner:** Emmanuel Campeau  
**Architecture:** U1 locked path — EN alternate track over original FR mix (AVL-12)

## Goal

Assemble approved English dialogue blocks to picture against the original French mix. Export alternate-track deliverable (**Leo target ~17:17**; proxy practice ~60s). TTS/EN export at **44.1 kHz**; French bed **source-limited 16 kHz**.

## Honesty

| Item | Value |
|------|-------|
| Media | Proxy `proxy_fr_youtube_short_story.mp4` (~60.06 s) |
| Leo target duration | **00:17:17** (deferred until Leo master) |
| Proxy native audio | AAC stereo **44.1 kHz** (resampled bed → 16 kHz for Leo-shaped deliverable) |

## Sample rates

| Stream | Rate | Role |
|--------|------|------|
| English alternate | **44100 Hz** | TTS / EN track |
| French bed | **16000 Hz** | Source-limited bed (Leo baseline) |
| Monitor mix (QC) | **44100 Hz** | FR upsampled + EN (not the dual-track deliverable) |

## Method

1. `check_assembly_ready.py`  
2. Apply per-block `rate_applied` from adaptive plan (no silent truncation on overflow)  
3. Place clips at FR picture `start_s`  
4. Mux: video + FR@16k + EN@44.1 as separate audio streams  

```bash
python scripts/assemble_alternate_track.py
```

## Exports

| File | Role |
|------|------|
| `assets/s7/assembly/alternate_track_2025-01-14/proxy_en_alternate_over_fr_2025-01-14.mp4` | Dual-audio deliverable |
| `.../en_alternate_44100.wav` | EN-only @ 44.1 kHz |
| `.../fr_bed_16000.wav` | FR bed @ 16 kHz |
| `.../proxy_monitor_fr_en_mix_44100_2025-01-14.mp3` | QC mix |
| `corpus/assembly/alternate_track_assembly_2025-01-14.json` | Assembly report |

## Placement (proxy)

8 measured blocks placed; **BLK_0007 / BLK_0008** overflow at 1.25x with residual retained (not truncated).

## Archive (AVL-44)

Full reproducibility package (timeline, block lineage, mix notes, QC checklist):  
`docs/s7/assembly-lineage-qc-archive.md` · `corpus/assembly/assembly_lineage_qc_package_2025-01-20.json`

## S8 triage (AVL-45)

Blockers fixed before evidence freeze: voice-map package pointer, placed lineage fields, EN canvas / mux policy, `check_evidence_ready.py`.  
See `docs/s8/s7-assembly-bug-triage.md`.
