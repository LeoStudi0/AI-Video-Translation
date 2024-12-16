# S6 — Evidence Gate: Timing pack and U3 status update

**YouTrack:** AVL-38  
**Sprint:** S6 - Adaptive Timing (9–20 Dec 2024)  
**Date recorded:** 2024-12-16  
**Owner:** Daphne Messier (`daphne-leo-studio`) — compliance / records  
**Status:** Complete — Timing pack indexed; compression rule recorded; U3 marked partially resolved  
**Scope:** Proxy practice timing trail (not Leo master claim of zero overflow)

## Purpose

Index timing/overflow artifacts for the Evidence Gate. Record the general rule: **>25% required compression makes rate adaptation unreliable**. Mark **U3 partially resolved**.

## Gate result

| Item | Status |
|------|--------|
| Timing pack indexed | **Pass** |
| Overflow / rate-log artifacts linked | **Pass** |
| >25% compression rule recorded | **Pass** |
| Max automatic rate 1.25x lock retained | **Pass** (AVL-35) |
| U3 working status | **Partially resolved** |
| Claim of silent end-to-end timing success | **Forbidden** (not claimed) |

---

## 1. Artifact index (timing / overflow)

### 1.1 Windows and initial overflow (S4→S5)

| # | Artifact | Path | Ticket |
|---|----------|------|--------|
| T1 | FR timing windows (v4) | `corpus/v4_timing_boundary_correction/timing_windows.json` | AVL-23 |
| T2 | Measured windows + overflow flags | `corpus/tts/timing_windows_measured_2024-11-25.json` | AVL-32/33 |
| T3 | Initial overflow set | `corpus/tts/initial_overflow_set_2024-11-25.json` | AVL-32 |
| T4 | Timing overflow report | `corpus/tts/timing_overflow_report_2024-11-25.json` | AVL-32 |

### 1.2 Adaptive rate and listening (S6)

| # | Artifact | Path | Ticket |
|---|----------|------|--------|
| A1 | Adaptive rates plan (`adaptive_rate_v1`) | `corpus/tts/adaptive_rates_adaptive_rate_v1_2024-12-10.json` | AVL-34 |
| A2 | Listening grid through 1.35x | `corpus/tts/listening_grid_1_35_2024-12-11.json` | AVL-35 |
| A3 | Rate cap lock (1.25x max automatic) | `corpus/tts/rate_cap_lock_2024-12-11.json` | AVL-35 |
| A4 | Overflow fallback method tests | `corpus/tts/overflow_fallback_tests_2024-12-12.json` | AVL-36 |
| A5 | Block rate log (251 within / 13 overflow) | `corpus/tts/block_rate_log_264_2024-12-13.json` | AVL-37 |
| A6 | Accepted overflow extract (13) | `corpus/tts/accepted_overflow_13_2024-12-13.json` | AVL-37 |

### 1.3 Supporting TTS lineage (inputs to timing)

| # | Artifact | Path | Ticket |
|---|----------|------|--------|
| S1 | TTS clips lineage (264 scaffold) | `corpus/tts/clips_lineage_264_2024-11-22.json` | AVL-31 |
| S2 | Voice map / lookup | `corpus/tts/speaker_voice_map_2024-11-21.json` | AVL-30 |

Machine index: `docs/s6/timing-pack-index.json`  
Pack ID: **`timing_pack_proxy_2024-12-16`**

---

## 2. General rule — >25% required compression

**Definition**

```text
required_compression = (generated_duration_ms - available_window_ms) / generated_duration_ms
```

(only when `generated_duration_ms > available_window_ms`; else 0)

`available_window_ms = tts_window_ms * (1 - safety_margin)` with `safety_margin = 0.02` (AVL-34).

**Rule (LOCKED)**

| Condition | Implication |
|-----------|-------------|
| `required_compression ≤ 0.25` (≤25%) | Rate adaptation **may** be attempted within the automatic band (≤1.25x) |
| `required_compression > 0.25` (**>25%**) | Rate adaptation alone is **unreliable** — do **not** force higher speedup; use overflow fallback path (shorter translation / split-combine / alt settings / **overflow flag**). **No silent truncation.** |

**Relation to 1.25x cap:** Automatic playback rate remains capped at **1.25x** (AVL-35 listening grid). A raw need above ~1.333x corresponds to **>25%** duration compression and must enter the overflow / fallback track (AVL-36/37).

Lock file: `corpus/tts/TIMING_COMPRESSION_RULE.md`

---

## 3. Evidence-aligned timing outcome

| Metric | Value |
|--------|-------|
| Blocks in rate log | 264 |
| Within tolerance | 251 |
| Accepted overflow (flagged) | 13 |
| Silent truncation | 0 (forbidden) |

Proxy measured subset: 6 within / 2 overflow (BLK_0007, BLK_0008); Leo slots complete the 251/13 evidence alignment (AVL-37).

---

## 4. U3 status

**U3 — Cross-lingual TTS within fixed timing windows (+ system integration)**

| Before S6 gate | After AVL-38 |
|----------------|--------------|
| Partially resolved (stated in AVL-3 / draft path) | **Partially resolved — confirmed** |

**Why partial (not closed):** Per-block adaptive rates (1.0–1.25x), listening-cap lock, overflow fallbacks, and a flagged 13-overflow log exist on the **proxy** trail. Residual overflows remain **accepted and flagged** (not silently truncated). Leo master end-to-end fit without residual failure remains open (continued S7/S10).

See updated note in `docs/s0/u1-u3-uncertainty-statements.md`.

---

## 5. Forbidden claims

- Timing “solved” / zero overflow on Leo master  
- Automatic rates above 1.25x as production default  
- Silent truncation to force window fit  
- Global fixed rate as sufficient (rejected AVL-32)

---

## Record location

| Artifact | Path |
|----------|------|
| This gate | `docs/s6/timing-pack-evidence-gate.md` |
| Machine index | `docs/s6/timing-pack-index.json` |
| Compression rule lock | `corpus/tts/TIMING_COMPRESSION_RULE.md` |
