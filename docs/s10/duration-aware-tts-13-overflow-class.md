# S10 — Duration-aware TTS on 13-overflow class (U3)

**YouTrack:** AVL-59  
**Sprint:** S10 - U2 U3 Continuity (7–18 Apr 2025)  
**Date recorded:** 2025-04-10  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — proxy overflow pair trialed; Leo slots deferred; >25% failures logged  
**Hypothesis:** H-U3-S10-02  
**Metrics:** `corpus/u3_continuity/u3_duration_aware_tts_13_overflow_2025-04-10.json`  
**Rebuild:** `python scripts/trial_duration_aware_tts_13_overflow.py`  
**Scope:** S6 **13-overflow class** typology — 2 proxy measured + 11 Leo evidence slots

## Purpose

Run **duration-aware / duration-conditioned** TTS on the historical 13 overflow blocks. Compare vs **S6 baseline**. Report what still fails under **>25% compression** need. No silent truncation.

## Class coverage

| Subset | Count | Trial |
|--------|------:|-------|
| Proxy measured (`BLK_0007`, `BLK_0008`) | 2 | Full D0–D3 synthesis |
| Leo evidence slots (`BLK_0024`…`0255`) | 11 | **Deferred** — no master audio/windows |

## Conditions (proxy)

| ID | Method |
|----|--------|
| **S6 baseline** | Locked EN + S5 edge-tts clip; adaptive `overflow_fallback` @ 1.25× |
| **D0** | Re-synth locked EN at edge rate `+0%` (control) |
| **D1** | Duration-aware: edge rate targets `available_window_ms` (cap **+25%**) on locked EN |
| **D2** | Duration-aware on AVL-58 `lc_tight` EN |
| **D3** | Synthetic ~40% compression window (stress) + capped duration-aware |

## Results vs S6 (proxy)

| Block | S6 rate_raw | D1 Δ rate_raw | D1 ≤1.25×? | D2 Δ rate_raw | D2 ≤1.25×? | Best |
|-------|------------:|--------------:|:----------:|--------------:|:----------:|------|
| BLK_0007 | 1.261 | **−0.171** | **Yes** | **−0.268** | **Yes** | D2 |
| BLK_0008 | 1.334 | **−0.265** | **Yes** | **−0.338** | **Yes** | D2 |

D0 control still overflows (required_compression ≈ **0.25–0.27** on re-synth) — same class of failure as S6 playback-rate chasing.

## What still fails under >25% compression need

| Pattern | Observation |
|---------|-------------|
| Locked long EN @ default synth | D0 already lands in/near the **>25%** compression band |
| Extreme short windows (~40% designed compression) | Even **+25%** duration-aware synthesis **still overflows / unreliable** — AVL-38 holds |
| Leo 11/13 slots | Cannot trial; typology not “solved” by proxy pair alone |
| Silent truncation | Still **forbidden** — residual must be flagged |

## H-U3-S10-02 / U3 status

| Field | Value |
|-------|--------|
| On proxy overflow pair | **Supported** — duration-aware (± lc text) clears ≤1.25× |
| Full 13-class claim | **Not supported** (11 deferred) |
| Raise 1.25× listening cap? | **No** (H-U3-S10-03 / AVL-35 lock) |
| U3 status | Remains **Partially resolved** |

**One sentence:** Duration-aware TTS helps the proxy overflow pair vs S6, especially with length-constrained EN; it does not waive the >25% compression rule or cover Leo slots without master audio.

## Record location

| Artifact | Path |
|----------|------|
| This note | `docs/s10/duration-aware-tts-13-overflow-class.md` |
| Metrics | `corpus/u3_continuity/u3_duration_aware_tts_13_overflow_2025-04-10.json` |
| Script | `scripts/trial_duration_aware_tts_13_overflow.py` |
| Audio | `assets/s10/u3_duration_aware_tts/2025-04-10/` |
