# S4 — French SRT v1 and v2

**YouTrack:** AVL-24  
**Sprint:** S4 - Corpus Gate (21 Oct–1 Nov 2024)  
**Date recorded:** 2024-10-25  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — **proxy practice** dated SRTs versioned (Leo ~270 target not met on 60s source)

## Purpose

Consolidate corrected transcript into French SRT v1 (target 270 blocks), then finalize timecodes/line breaks as French SRT v2. Version and store dated files.

## What was produced

| Version | File | Cues | Role |
|---------|------|------|------|
| **FR v1** | `corpus/srt/fr_v1_2024-10-25.srt` | **8** | One cue per v4 corpus block (corrected FR + speakers) |
| **FR v2** | `corpus/srt/fr_v2_2024-10-25.srt` | **20** | Sentence splits + ≤42-char / 2-line wraps; proportional times inside each block window |

Also: `fr_v*_2024-10-25.manifest.json`, `fr_v1_latest.srt` / `fr_v2_latest.srt`, `corpus/srt/index.json`.

Source: `corpus/v4_timing_boundary_correction/`.

## 270-block target (honest)

| Item | Value |
|------|--------|
| Card / Leo documentary target | **~270** FR blocks |
| Proxy validated corpus blocks | **8** |
| Meets Leo target | **No** — ~60s learner clip cannot yield 270 real blocks |
| Path to 270 | Re-run consolidation on Leo master after v1–v4 corpus on that media |

Do not pad fake cues to invent 270.

## Rebuild

```bash
python scripts/build_fr_srt_v1_v2.py
```
