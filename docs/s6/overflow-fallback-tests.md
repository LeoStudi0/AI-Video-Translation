# AVL-36 — Overflow fallbacks (translation / split / silence / alt voice)

**Date recorded:** 2024-12-12  
**Sprint:** S6 - Adaptive Timing (9–20 Dec 2024)  
**Owner:** Marie-Philippe Poulin Samson  
**Scope:** Blocks needing **>1.25x** after AVL-34 (`BLK_0007`, `BLK_0008`)

## Goal

For overflow blocks: test **shorter translation**, **split/combine**, **silence trim**, **alternate voice/settings**, then **overflow flag**. Record results per method.

## Method order

1. `shorter_translation` — compressed EN (meaning preserved)  
2. `split_combine` — split phrases; combine with adjacent window  
3. `silence_trim` — conservative edge silence remove  
4. `alternate_voice_settings` — other neural voice / faster edge rate  
5. `overflow_flag` — accept residual at 1.25x cap (terminal)

Pass = fits within automatic cap (`rate_raw` path ≠ `overflow_fallback` after 2% safety margin).  
Silence trim also fails if kept duration &lt; 85% of baseline (unsafe trim).

```bash
python scripts/test_overflow_fallbacks.py
```

## Results (proxy)

### BLK_0007 — “No, sir, everything is correct…”

| Method | Status | Rate raw | Notes |
|--------|--------|----------|-------|
| shorter_translation | **pass** | 1.026 | “No sir, all correct. A 1,000-euro transfer.” |
| split | **pass** | 1.049 | Two sub-phrases concat |
| combine + BLK_0006 | **pass** | 1.018 | Summed windows |
| silence_trim | **fail** | — | Unsafe trim (kept ~7% — dense TTS, little true silence) |
| alternate_voice_settings | **pass** | 1.183 | Alt voice / faster rate |
| overflow_flag | applied | — | Terminal only if needed |

**Recommended:** `shorter_translation` (first pass in order).

### BLK_0008 — “A transfer? From whom?”

| Method | Status | Rate raw | Notes |
|--------|--------|----------|-------|
| shorter_translation | **pass** | 1.142 | “Transfer? Who?” |
| split | **fail** | 1.352 | Still over cap |
| combine + BLK_0007 | **pass** | 1.221 | Summed windows |
| silence_trim | **fail** | — | Unsafe trim (kept ~26%) |
| alternate_voice_settings | **pass** | 1.042 | Alt voice / faster rate |
| overflow_flag | applied | — | Terminal |

**Recommended:** `shorter_translation`.

## Summary

| Block | Recommended | Overflow flag retained? |
|-------|-------------|-------------------------|
| BLK_0007 | shorter_translation | No |
| BLK_0008 | shorter_translation | No |

**Silence trim** is ineffective on these edge-tts clips (almost no edge silence; aggressive remove destroys speech). Keep method in the playbook for bed/SFX-padded takes, not dense TTS.

**Process note:** Adopting shorter EN into the locked script requires a new AVL-29-class linguistic re-sign-off before bulk use.

## Artifacts

| Path | Role |
|------|------|
| `scripts/test_overflow_fallbacks.py` | Runner |
| `corpus/tts/overflow_fallback_tests_2024-12-12.json` | Per-method results |
| `corpus/tts/overflow_fallback_tests_2024-12-12.csv` | Tabular |
| `assets/s6/tts/overflow_fallbacks_2024-12-12/` | Trial audio (gitignored) |
