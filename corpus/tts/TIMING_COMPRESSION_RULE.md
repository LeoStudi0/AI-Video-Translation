# Timing compression rule lock (AVL-38)

**Status:** LOCKED  
**Date:** 2024-12-16  
**Recorded by:** Daphne Messier (Evidence / records)  
**Pack ID:** `timing_pack_proxy_2024-12-16`  
**Related:** AVL-34 adaptive rates, AVL-35 1.25x cap, AVL-36/37 overflow path

## Definition

```text
available_window_ms = tts_window_ms * (1 - safety_margin)   # safety_margin = 0.02
required_compression = (generated_duration_ms - available_window_ms)
                       / generated_duration_ms
```

When `generated_duration_ms ≤ available_window_ms`, `required_compression = 0`.

## Rule

**If required compression > 25% (`required_compression > 0.25`), rate adaptation is unreliable.**

| Band | Action |
|------|--------|
| ≤ 25% compression | May apply automatic rate in **[1.0x, 1.25x]** |
| > 25% compression | Do **not** chase fit with higher rates; use overflow fallbacks / **overflow_flag**; **no silent truncation** |

## Caps

- Max **automatic** playback rate: **1.25x** (`corpus/tts/rate_cap_lock_2024-12-11.json`)
- Rates 1.30x–1.35x fail listening criteria (AVL-35)

## Change control

Edits to this threshold require a new timing pack ID and Evidence Gate re-index (Technical Direction / records).
