# S10 — Length-constrained translation from window budgets (U3)

**YouTrack:** AVL-58  
**Sprint:** S10 - U2 U3 Continuity (7–18 Apr 2025)  
**Date recorded:** 2025-04-09  
**Owner:** Marie-Philippe Poulin Samson (`marie-philippe-leo-studio`) — Linguistic Reviewer  
**Status:** Complete — budgets derived; overflow-class EN variants reviewed  
**Hypothesis:** H-U3-S10-01  
**Metrics:** `corpus/u3_continuity/u3_length_constrained_translation_2025-04-09.json`  
**Rebuild:** `python scripts/apply_length_constrained_translation.py`  
**Scope:** Proxy overflow-class EN + budgets for full 13-row overflow typology (Leo slots deferred)

## Purpose

Derive **per-block translation length targets** from timing windows. Produce **length-constrained English** for high-risk / overflow-class blocks and **review linguistically**.

## Length-budget formula

```text
available_window_ms = tts_window_ms × (1 − 0.02)
chars_per_ms_budget = median(proxy EN chars / measured TTS ms) × 0.92
target_chars_fit_1x        = floor(available_window_ms × chars_per_ms_budget)
target_chars_fit_at_1_25   = floor(available_window_ms × 1.25 × chars_per_ms_budget)
```

Calibration (8 proxy measured clips): median ≈ **0.0101** chars/ms → budget rate ≈ **0.0093** chars/ms.

Risk classes: `overflow_class` (S6 13-set / adaptive overflow path), `high_risk` (rate_raw > 1.15 or chars over 1.25× budget), else `ok`.

## Budgets — proxy validated blocks (excerpt)

| Block | Window ms | Chars 1× / 1.25× | Baseline chars | Risk |
|-------|----------:|-----------------:|---------------:|------|
| BLK_0007 | 5300 | 48 / 60 | **71** | overflow_class |
| BLK_0008 | 2680 | 24 / 30 | 22 | overflow_class |
| BLK_0001…0006 | (see JSON) | … | … | ok / underfill |

Leo evidence overflow slots (BLK_0024…0255): **budget deferred** — no timing window / EN on proxy pack.

## Length-constrained variants + linguistic review

| Block | Variant | Constrained EN | Chars | Decision | Measured rate_raw | vs baseline | Path |
|-------|---------|----------------|-----:|----------|------------------:|------------:|------|
| BLK_0007 | lc_tight | No sir, all correct. A 1,000-euro transfer. | 43 | **approve_candidate** | 1.044 | **−0.217** | in-band |
| BLK_0007 | lc_ultra | All correct, sir. One-thousand-euro transfer. | 45 | **approve_candidate** | 0.989 | **−0.273** | underfill@1× |
| BLK_0008 | lc_tight | Transfer? Who? | 14 | **approve_candidate** | 1.142 | **−0.192** | in-band |
| BLK_0008 | lc_ultra | A transfer? Who from? | 21 | **approve_candidate** | 1.298 | −0.037 | still overflow |

Criteria (all approved candidates): accuracy / tone / cultural fit **pass**; euros retained; meaning preserved.

**Recommended for overflow cut:** `lc_tight` on both BLK_0007 and BLK_0008 (fits ≤1.25×). Prefer `lc_ultra` on BLK_0007 when 1.0× headroom is desired. Do **not** prefer BLK_0008 `lc_ultra` for timing (still overflows despite char budget — char budgets are approximate).

## H-U3-S10-01 reading

| Field | Value |
|-------|--------|
| Upstream compression cut on proxy overflow pair? | **Yes** — rate_raw drops ~0.19–0.27 on recommended variants |
| Full 13-class Leo slots | Budgets only; EN deferred |
| Locked EN script replaced? | **No** |
| U3 status | Remains **Partially resolved** |

**One sentence:** Window-derived length budgets plus reviewed shorter EN move proxy overflow blocks into the automatic rate band; adopting them still needs linguistic re-sign-off before bulk TTS.

## Human approval gates (retained)

| Gate | Status |
|------|--------|
| AVL-29 baseline EN sign-off | **approved** retained |
| Auto-promote constrained text into `en_script_v1` | **Forbidden** |
| Bulk TTS with new EN | Requires **new** linguistic sign-off |
| Silent truncation | Still forbidden |
| Rate cap 1.25× / >25% compression rule | Unchanged (AVL-35/38) |

## Record location

| Artifact | Path |
|----------|------|
| This note | `docs/s10/length-constrained-translation-window-budgets.md` |
| Metrics | `corpus/u3_continuity/u3_length_constrained_translation_2025-04-09.json` |
| Script | `scripts/apply_length_constrained_translation.py` |
| Trial audio | `assets/s10/u3_length_constrained/2025-04-09/` |
