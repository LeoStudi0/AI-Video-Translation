# AVL-34 — Block-level adaptive rate algorithm (1.0x–1.25x)

**Date recorded:** 2024-12-10  
**Sprint:** S6 - Adaptive Timing (9–20 Dec 2024)  
**Owner:** Emil Karachun  
**Algo version:** `adaptive_rate_v1`

## Goal

Implement per-block  
`rate = generated_duration / (available_window after safety margin)`,  
clamped **1.0x–1.25x**. Values above the cap trigger the **fallback/overflow** path.

Card text also says commit to Gitea — **operator commits** (this workspace does not auto-commit).

## Formula

```text
available_window_ms = tts_window_ms * (1 - safety_margin)   # default safety_margin = 0.02
rate_raw            = generated_duration_ms / available_window_ms
rate_applied        = clamp(rate_raw, 1.0, 1.25)
```

| Condition | Path | Applied rate |
|-----------|------|--------------|
| `1.0 ≤ rate_raw ≤ 1.25` | `adaptive_in_band` | `rate_raw` |
| `rate_raw < 1.0` | `underfill_hold_1x` | `1.0` (do not slow; leave slack) |
| `rate_raw > 1.25` | `overflow_fallback` | `1.25` + residual overflow logged |

## Proxy results (from AVL-32 durations, safety_margin=0.02)

| Block | Rate raw | Applied | Path |
|-------|----------|---------|------|
| BLK_0001 | 1.014 | 1.014 | adaptive_in_band |
| BLK_0002 | 0.967 | 1.000 | underfill_hold_1x |
| BLK_0003 | 0.952 | 1.000 | underfill_hold_1x |
| BLK_0004 | 0.902 | 1.000 | underfill_hold_1x |
| BLK_0005 | 0.702 | 1.000 | underfill_hold_1x |
| BLK_0006 | 1.001 | 1.001 | adaptive_in_band |
| BLK_0007 | 1.261 | 1.250 | overflow_fallback (+48 ms residual) |
| BLK_0008 | 1.334 | 1.250 | overflow_fallback (+177 ms residual) |

Summary: **2** in-band, **4** underfill@1x, **2** overflow_fallback.

## Artifacts

| Path | Role |
|------|------|
| `scripts/adaptive_rate.py` | Algorithm + CLI |
| `corpus/tts/adaptive_rates_adaptive_rate_v1_2024-12-10.json` | Rate plan / lineage |
| `corpus/tts/adaptive_rates_2024-12-10.csv` | Tabular S6 input |
| `assets/s6/tts/adapted_adaptive_rate_v1_2024-12-10/` | Optional atempo-adapted mp3 (gitignored) |

## Run

```bash
python scripts/check_adaptive_ready.py
python scripts/adaptive_rate.py
python scripts/adaptive_rate.py --apply-audio
```

`scripts/adaptive_rate.py` `RATE_MAX=1.25` remains the automatic ceiling. AVL-35 listening grid locked this cap (`corpus/tts/rate_cap_lock_2024-12-11.json`).

## S7 handoff

Blocks with `path=overflow_fallback` still exceed the available window after 1.25x — residual ms is recorded for assembly / U3 continuity (do not silently drop).
