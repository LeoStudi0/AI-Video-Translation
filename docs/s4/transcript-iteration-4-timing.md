# S4 — Transcript iteration 4 (boundary and timing correction)

**YouTrack:** AVL-23  
**Sprint:** S4 - Corpus Gate (21 Oct–1 Nov 2024)  
**Date recorded:** 2024-10-24  
**Owner:** Emmanuel Campeau (`emmanuel-leo-studio`)  
**Status:** Complete — `corpus/v4_timing_boundary_correction/` + TTS timing windows

## Purpose

Correct block boundaries and word/segment timing against picture. Prepare timing windows for downstream TTS.

## Method

Locked dialogue-split boundaries to **AVL-15 primary word timestamps** on the proxy:

| Block | Change |
|-------|--------|
| BLK_0005 | End **46.92** (`compte.`) |
| BLK_0006 | **47.94–50.46** narration bridge |
| BLK_0007 | **51.02–56.32** employee |
| BLK_0008 | Start **57.06** (`Un`) |

Drift vs provisional v3: mean |start| **227.5 ms**, max |start| **1140 ms** (BLK_0006).

## TTS windows

`timing_windows.json` — per block: `start_s` / `end_s` / `tts_window_ms` / `fit_policy=adaptive_rate_within_window`.  
Total speech window: **51 940 ms** across 8 blocks.

## Artifacts

| Path | Role |
|------|------|
| `corpus/v4_timing_boundary_correction/fr.srt` | Timed FR SRT |
| `corpus/v4_timing_boundary_correction/segments.json` | Canonical blocks |
| `corpus/v4_timing_boundary_correction/timing_windows.json` | TTS fit windows |
| `corpus/v4_timing_boundary_correction/timing_notes.md` | QC notes |
| `corpus/v4_timing_boundary_correction/drift_vs_v3/` | Review export |
| `scripts/build_corpus_v4_timing.py` | Reproducible rebuild |

## Gate note

v4 is the **corpus gate candidate**. Formal freeze / `s4_gate_ready=true` should follow checklist acceptance (still open until explicitly signed).
