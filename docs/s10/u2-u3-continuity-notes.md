# S10 — U2 / U3 continuity notes

**YouTrack:** AVL-60 (board update) · evidence AVL-57…59  
**Sprint:** S10 - U2 U3 Continuity (7–18 Apr 2025)  
**Date recorded:** 2025-04-11  
**Owner / Technical Direction:** Olivier Gingras-Audet (`olivier-leo-studio`)  
**Status:** Recorded — period continuity after S10 hypothesis trials  
**Constraint:** Does not rewrite Track A acceptance (AVL-50) or AVL-12 mono gate

## Purpose

Update **U2/U3 continuity notes** after S10 trials, including reconfirmation of the **1.0×–1.25×** automatic rate cap (H-U3-S10-03).

## Status board (after S10)

| ID | Uncertainty | Status | Delivery / control path |
|----|-------------|--------|-------------------------|
| **U1** | Mixed-audio separation / reconstruction | **Open** | EN alternate track over FR mix (AVL-12); S9 continuity preserved |
| **U2** | Québécois ASR / diarization / alignment | **Partially resolved** | HITL corpus pack + linguistic gates; automation aids only |
| **U3** | Cross-lingual TTS in fixed windows | **Partially resolved** | Adaptive **1.0×–1.25×**; >25% compression → overflow path; no silent truncation |

## S10 hypothesis outcomes

| ID | Ticket | Outcome (proxy) |
|----|--------|-----------------|
| **H-U2-S10-01** | AVL-57 | Dialect/register prompts improve text CER; speaker-ref embeddings help BLK_0007 employee turn; **HITL retained** |
| **H-U3-S10-01** | AVL-58 | Window-derived length budgets + reviewed `lc_tight` EN clear proxy overflow pair into rate band; locked script unchanged pending re-sign-off |
| **H-U3-S10-02** | AVL-59 | Duration-aware TTS clears proxy BLK_0007/0008 vs S6; **11/13 Leo slots deferred**; >25% stress still fails |
| **H-U3-S10-03** | AVL-60 | Automatic band **reconfirmed 1.0×–1.25×**; no new listening study justifies raising the cap |

## Rate cap (operating control)

| Field | Value |
|-------|--------|
| Band | **1.0× – 1.25×** |
| Max automatic | **1.25×** (AVL-35 lock + AVL-60 reconfirm) |
| New listening study? | **No** |
| Evidence | `docs/s10/rate-cap-1-25-reconfirm.md` |

## What remains open / partial

| Item | Note |
|------|------|
| U2 on Leo ~10-speaker / ~270-block | Still open beyond proxy HITL trail |
| U3 Leo zero-residual / full 13-class audio | Leo overflow slots still lack master windows/clips |
| Closing U2 or U3 | **Forbidden** on S10 notes alone |
| Automatic rate > 1.25× as default | **Forbidden** |

## Evidence index (S10)

| Artifact | Path |
|----------|------|
| U2 embeddings / dialect trial | `corpus/u2_continuity/u2_embeddings_dialect_trial_2025-04-08.json` |
| U3 length-constrained translation | `corpus/u3_continuity/u3_length_constrained_translation_2025-04-09.json` |
| U3 duration-aware 13-overflow | `corpus/u3_continuity/u3_duration_aware_tts_13_overflow_2025-04-10.json` |
| U3 rate-cap reconfirm | `corpus/u3_continuity/u3_rate_cap_reconfirm_2025-04-11.json` |
| S9 U1 status (unchanged) | `corpus/u1_continuity/u1_status_update_2025-03-14.json` |

## Acceptance

| Role | Name | Decision | Date |
|------|------|----------|------|
| Technical Direction | Olivier Gingras-Audet | **Record** U2/U3 Partial continuity; rate cap retained | 2025-04-11 |

## Formal exit report (AVL-61)

Period notes above are superseded for **S10 exit** by the continuity report vs S4/S6 baselines:

| Artifact | Path |
|----------|------|
| Continuity report | `docs/s10/u2-u3-continuity-report.md` |
| Snapshot | `corpus/u2_continuity/u2_u3_continuity_report_2025-04-14.json` |
| Verify | `python scripts/check_u2_u3_continuity_status.py` |

Status after AVL-61: U2/U3 remain **Partially resolved** (no Closed).

## Record location

| Artifact | Path |
|----------|------|
| This note | `docs/s10/u2-u3-continuity-notes.md` |
| Continuity report (AVL-61) | `docs/s10/u2-u3-continuity-report.md` |
| Rate-cap reconfirm | `docs/s10/rate-cap-1-25-reconfirm.md` |
| S7 period board (prior) | `docs/s7/uncertainty-board-period-status.md` |
