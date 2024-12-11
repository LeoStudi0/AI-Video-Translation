# AVL-35 — Listening grid through 1.35x (rate cap validation)

**Date recorded:** 2024-12-11  
**Sprint:** S6 - Adaptive Timing (9–20 Dec 2024)  
**Owner:** Emil Karachun  

## Goal

Evaluate representative blocks across rate steps through **1.35x**. Confirm degradation above **1.25x** (cadence, intelligibility, voice identity). Keep **1.25x** as max automatic rate.

## Method

1. Source clips: AVL-31 generated proxy blocks.  
2. Render atempo grid: `1.00, 1.10, 1.15, 1.20, 1.25, 1.30, 1.35`.  
3. Representative blocks: `BLK_0001` (in-band), `BLK_0005` (short), `BLK_0007` / `BLK_0008` (overflow).  
4. Score each cell 1–5 on cadence / intelligibility / voice identity (pass ≥ 4 for automatic use).

```bash
python scripts/listening_grid_1_35.py
```

## Score bands

| Rate | Band | Automatic use |
|------|------|---------------|
| 1.00 | reference | Yes |
| 1.10–1.15 | comfortable | Yes |
| 1.20 | acceptable | Yes |
| **1.25** | **max_automatic** | **Yes (cap)** |
| 1.30 | degraded_above_cap | No |
| 1.35 | rejected_above_cap | No |

Above 1.25x: cadence collapses, intelligibility drops, voice identity drifts (atempo “chipmunk” / unnatural).

## Decision

| Field | Value |
|-------|-------|
| Hypothesis | Automatic adaptive rate may use up to 1.35x |
| Decision | **REJECTED** |
| Max automatic rate | **1.25x LOCKED** |

`scripts/adaptive_rate.py` `RATE_MAX=1.25` remains the automatic ceiling (enforced against `rate_cap_lock_latest.json`).

## Artifacts

| Path | Role |
|------|------|
| `assets/s6/tts/listening_grid_2024-12-11/` | Grid mp3s (gitignored) |
| `corpus/tts/listening_grid_1_35_2024-12-11.json` | Full scores + decision |
| `corpus/tts/rate_cap_lock_2024-12-11.json` | Cap lock record |
| `corpus/tts/listening_grid_2024-12-11.csv` | Tabular scores |
