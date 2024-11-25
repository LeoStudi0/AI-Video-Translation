# AVL-32 — Initial timing overflow (pre-adaptive rates)

**Date recorded:** 2024-11-25  
**Sprint:** S5 - TTS Linguistic (18–29 Nov 2024)  
**Owner:** Emil Karachun  
**Inputs:** AVL-31 clips + AVL-23 `timing_windows.json`  
**S6 handoff:** `corpus/tts/initial_overflow_set_2024-11-25.json`

## Goal

Compare each generated clip duration to its FR source timing window. Log the **initial overflow set** for the S6 adaptive algorithm. Reject a **global fixed-rate** hypothesis with evidence.

## Method

1. Load generated proxy clips from `clips_lineage_264_latest.json`.
2. `ffprobe` each clip duration (ms).
3. Compare to `tts_window_ms` from v4 timing windows.
4. Flag **overflow** when `clip_ms - window_ms > 50 ms`.
5. Compute per-block `required_playback_rate = clip_ms / window_ms`.
6. Test global rates (1.0, 1.1, 1.25, mean required, max required).

```bash
python scripts/measure_timing_overflow.py
```

## Results (proxy, 8 blocks)

| Block | Window ms | Clip ms | Delta ms | Required rate | Status |
|-------|-----------|---------|----------|---------------|--------|
| BLK_0001 | 9660 | 9600 | -60 | 0.994 | fit |
| BLK_0002 | 6760 | 6408 | -352 | 0.948 | fit |
| BLK_0003 | 9720 | 9072 | -648 | 0.933 | fit |
| BLK_0004 | 8040 | 7104 | -936 | 0.884 | fit |
| BLK_0005 | 7260 | 4992 | -2268 | 0.688 | fit |
| BLK_0006 | 2520 | 2472 | -48 | 0.981 | fit |
| BLK_0007 | 5300 | 6552 | **+1252** | **1.236** | **OVERFLOW** |
| BLK_0008 | 2680 | 3504 | **+824** | **1.307** | **OVERFLOW** |

- Measured: **8**  
- Overflow: **2** (BLK_0007, BLK_0008)  
- Fit at rate 1.0: **6**  
- Required rate span: **0.688 – 1.307** (spread **0.620**)

## Initial overflow set (S6 input)

| Block | Overflow ms | Required rate |
|-------|-------------|---------------|
| BLK_0007 | 1252 | 1.236 |
| BLK_0008 | 824 | 1.307 |

Machine record: `corpus/tts/initial_overflow_set_2024-11-25.json`  
Full report: `corpus/tts/timing_overflow_report_2024-11-25.json`  
CSV: `corpus/tts/timing_overflow_2024-11-25.csv`

## Fixed-rate hypothesis — REJECTED

**Hypothesis:** One global playback rate can fit all EN TTS clips into FR windows.

**Decision: REJECTED**

Evidence:

1. Rate **1.0** leaves **2** overflows (BLK_0007/0008).
2. Per-block required rates span **0.620** — short blocks (e.g. BLK_0005 at 0.688) and long blocks (BLK_0008 at 1.307) need opposite corrections.
3. **Mean** required rate (~1.0) does not clear the overflow set and cannot reconcile the spread.
4. **Max** required rate (~1.307) would clear overflows but **severely underfill** already-short blocks (e.g. BLK_0005).

**Implication for S6:** use **per-block adaptive rates** within each `tts_window_ms`, seeded from this overflow set — not a single global speed.

## Honesty

Proxy practice media only (8 clips). Leo master (~264) will produce a larger overflow set with the same measurement pipeline.
