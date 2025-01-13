# S7 — Triage bugs from S6 timing work

**YouTrack:** AVL-39  
**Sprint:** S7 - Assembly (13–24 Jan 2025)  
**Date recorded:** 2025-01-13  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — blockers fixed before final assembly; Bugs listed for YouTrack

## Purpose

Review open defects from adaptive rate, overflow flags, and timing logs. Fix blockers before final assembly. Create **Bug** issues for concrete failures.

## Triage summary

| ID | Area | Severity | Action |
|----|------|----------|--------|
| BUG-TIME-01 | `compute_block_rate` omitted `required_compression` / AVL-38 >25% rule | Blocker | **Fixed** — compression fields + unreliable ⇒ overflow path |
| BUG-TIME-02 | Rate cap lock missing was soft-skipped (WARN only) | Blocker | **Fixed** — fail closed unless `--allow-missing-cap-lock` |
| BUG-TIME-03 | No pre-assembly readiness check (251/13, no truncation) | Blocker | **Fixed** — `scripts/check_assembly_ready.py` |
| BUG-TIME-04 | Block rate log assumed proxy always has exactly 2 overflows | Medium | **Fixed** — Leo slot count = 13 − proxy_overflow_n |
| BUG-TIME-05 | Timing pack check did not verify 251/13 log counts | Medium | **Fixed** — `check_timing_pack.py` count assert |
| BUG-TIME-06 | Leo overflow slot IDs could collide with measured proxy | Low | **Fixed** — collision guard in builder |
| BUG-TIME-07 | Listening / overflow residual still open on Leo master | Gate risk | **Deferred** — U3 partial (AVL-38); assembly must keep flags |

## Fixes landed

1. `scripts/adaptive_rate.py` — `required_compression`, `compression_unreliable`, `silent_truncation=false`; cap lock required  
2. `scripts/build_block_rate_log.py` — dynamic Leo overflow fill; compression fields on measured rows  
3. `scripts/check_assembly_ready.py` — S7 entry gate  
4. `scripts/check_timing_pack.py` — 251/13 + silent_truncation=0  
5. Rebuilt adaptive rates + block rate log  

Verified:

```text
python scripts/adaptive_rate.py
python scripts/build_block_rate_log.py
python scripts/check_assembly_ready.py
```

## YouTrack Bug issues to create (Type = Bug)

Link to sprint **S7 - Assembly**, relate to **AVL-39**.

### Bug 1 — Title
`[TIME] Adaptive rate missing required_compression (>25% rule)`

**Description:** AVL-38 locked >25% compression as unreliable, but rate plan rows had no compression fields — assembly could not enforce the rule.  
**Fix:** `compute_block_rate` fields + overflow path (AVL-39).  
**State:** Fixed / Done after verify.

### Bug 2 — Title
`[TIME] Rate cap lock soft-fail allowed missing 1.25x lock`

**Description:** Missing `rate_cap_lock_latest.json` only warned; assembly could proceed uncapped.  
**Fix:** fail closed by default (AVL-39).  
**State:** Fixed / Done after verify.

### Bug 3 — Title
`[TIME] No assembly gate for 251/13 rate log + no silent truncation`

**Description:** S7 could start mix without verifying evidence-aligned overflow log.  
**Fix:** `check_assembly_ready.py` (AVL-39).  
**State:** Fixed / Done after verify.

### Bug 4 — Title
`[TIME] Block rate log Leo overflow count hard-coded to 11`

**Description:** Assumed proxy always contributes exactly 2 overflows when filling to 13.  
**Fix:** `leo_needed = 13 - proxy_overflow_n` (AVL-39).  
**State:** Fixed / Done after verify.

## Pre-assembly checklist

```bash
python scripts/check_adaptive_ready.py
python scripts/check_timing_pack.py
python scripts/check_assembly_ready.py
```

## Record location

| Artifact | Path |
|----------|------|
| This triage | `docs/s7/s6-timing-bug-triage.md` |
