# S10 — U2 / U3 continuity report vs S4 / S6 baselines

**YouTrack:** AVL-61  
**Sprint:** S10 - U2 U3 Continuity (7–18 Apr 2025)  
**Date recorded:** 2025-04-14  
**Owner / Linguistic Review:** Marie-Philippe Poulin Samson (`marie-philippe@leo.studio`)  
**Status:** **Recorded** — U2 and U3 remain **Partially resolved**; no Closed claim  
**Machine snapshot:** `corpus/u2_continuity/u2_u3_continuity_report_2025-04-14.json`  
**Latest pointer:** `corpus/u2_continuity/u2_u3_continuity_report_latest.json`  
**Verify:** `python scripts/check_u2_u3_continuity_status.py`  
**Constraint:** Does **not** rewrite Track A acceptance (AVL-50), AVL-12 mono gate, or S9 U1 Open exit

## Purpose

Produce the dated **U2/U3 continuity report** required at S10 exit:

- Compare S10 results to the **S4 corpus method** (HITL pack + TTS rule lock) and the **S6 13-block overflow typology** (251 within / 13 overflow; adaptive 1.0×–1.25×)
- Status remains **Partial** unless evidence supports stronger closure
- Do **not** claim Leo ~270-block / 10-speaker automation or zero-residual Leo overflow closure

## Decision (this card)

| Field | Value |
|-------|--------|
| **U2 status** | **Partially resolved** (unchanged) |
| **U3 status** | **Partially resolved** (unchanged) |
| **Stronger closure (Closed)?** | **No** — evidence does not support Closed |
| **S4 corpus method** | **Reaffirmed** — HITL / linguistic gates retained; automation aids only |
| **S6 13-overflow typology** | **Reaffirmed** — proxy overflow pair cleared under controls; 11 Leo slots deferred; no silent truncation |
| **Rate band** | **1.0× – 1.25×** (AVL-35 lock + AVL-60 reconfirm) |
| **U1** | **Open** (unchanged; out of S10 closure scope) |

### Explicit Partial retention

S10 continuity trials **improved proxy controls** (dialect/embeddings aids, length budgets, duration-aware TTS on the proxy overflow pair, rate-cap reconfirm). They did **not** clear:

- Full Québécois ASR/diarization/alignment automation on Leo ~10-speaker / ~270-block material
- Zero-residual fit for the full Leo portion of the 13-overflow class without master windows

Therefore **Closed is forbidden**. Status remains **Partially resolved** for both U2 and U3.

---

## Baselines

### S4 — Corpus method (AVL-26)

| Control | Baseline |
|---------|----------|
| Method | Four transcript iterations + FR SRT + speaker table; **selected corpus version** before bulk TTS |
| TTS rule | **No bulk TTS** until selected corpus version is approved |
| U2 working status | **Partially resolved** (proxy HITL trail; not full 270×10 automation) |
| Gate doc | `docs/s4/corpus-pack-evidence-gate.md` |

### S6 — 13-block overflow typology (AVL-37 / timing pack)

| Control | Baseline |
|---------|----------|
| Typology | **251 within / 13 overflow** at max automatic **1.25×** |
| Proxy measured | 6 within / **2 overflow** (`BLK_0007`, `BLK_0008`); 11 Leo overflow slots complete the 13 |
| Overflow path | Flagged residual / fallback — **no silent truncation** |
| Rate band | Adaptive **1.0×–1.25×** (listening-cap lock) |
| Gate doc | `docs/s6/timing-pack-evidence-gate.md`, `docs/s6/block-rate-log-13-overflow.md` |

---

## Evidence reviewed (S10 continuity)

| Ticket | Date | Result relevant to U2/U3 |
|--------|------|--------------------------|
| AVL-56 | 2025-04-07 | S10 entry gate; S9 U1 exit immutable; U2/U3 Partial path ready |
| AVL-57 | 2025-04-08 | Speaker embeddings + dialect prompts vs corpus; text CER aid; **HITL retained** |
| AVL-58 | 2025-04-09 | Length-constrained EN from window budgets; `lc_tight` for BLK_0007/0008 |
| AVL-59 | 2025-04-10 | Duration-aware TTS: **2/13 proxy clear** vs S6; **11/13 Leo deferred**; >25% stress fails |
| AVL-60 | 2025-04-11 | Rate cap **reconfirmed 1.0×–1.25×**; continuity notes updated |
| AVL-61 | 2025-04-14 | This report vs S4/S6 baselines; Partial retained |

### Hypothesis outcomes

| ID | Ticket | Outcome vs baseline |
|----|--------|---------------------|
| **H-U2-S10-01** | AVL-57 | Supported as **aid** under S4 method — dialect/register prompts improve proxy CER; embeddings help BLK_0007 employee turn; **does not replace** HITL / selected-corpus gate |
| **H-U3-S10-01** | AVL-58 | Supported on proxy — window budgets + reviewed `lc_tight` EN bring overflow pair into rate band; locked script unchanged pending re-sign-off |
| **H-U3-S10-02** | AVL-59 | Partially supported vs S6 typology — proxy BLK_0007/0008 clear under duration-aware path; **Leo 11-slot residual remains**; >25% compression still fails |
| **H-U3-S10-03** | AVL-60 | Supported — automatic band stays **1.0×–1.25×**; no new listening study raises the cap |

---

## Results vs S4 corpus method

| S4 control | S10 result | Continuity verdict |
|------------|------------|--------------------|
| Selected corpus before bulk TTS | No bulk TTS unlocked without linguistic gates; locked EN script unchanged (AVL-58) | **Aligned** |
| HITL / Linguistic Reviewer sign-off | Embeddings/dialect are aids only; HITL retained (AVL-57) | **Aligned** |
| U2 Partial (not Closed) | Automation still unsafe for full Québécois Leo claim | **Partial retained** |
| Proxy practice honesty | Trials on proxy corpus; Leo ~270 deferred | **Aligned** |

**Verdict:** S10 does **not** supersede the S4 corpus method. It **extends** it with optional automation aids under the same gates.

---

## Results vs S6 13-block overflow typology

| S6 control | S10 result | Continuity verdict |
|------------|------------|--------------------|
| 251 / 13 typology | Still the governing overflow class; proxy pair = BLK_0007/0008 | **Reaffirmed** |
| Max automatic 1.25× | Reconfirmed (AVL-60); no raise | **Aligned** |
| Overflow flagged, no silent truncation | Duration-aware path + stress >25% fail-closed (AVL-59) | **Aligned** |
| Residual overflows accepted | 11 Leo overflow slots still deferred (no master windows) | **Partial retained** |
| Proxy 2-overflow clear under controls | Length budgets + duration-aware TTS clear proxy pair into band | **Improved control; not Closed** |

**Verdict:** S10 **reaffirms** the S6 typology and rate lock. Proxy overflow handling improved; the **13-class Leo residual** prevents Closed for U3.

---

## Why not Closed

| Uncertainty | Why Closed is not granted |
|-------------|---------------------------|
| **U2** | S4 method still requires HITL; embeddings/dialect do not clear Leo ~10-speaker / ~270-block automation |
| **U3** | S6 13-overflow class still has **11 Leo slots** without master audio/windows; >25% stress remains fail; residual overflow path retained |

Partial remains the honest board status (same as Track A / S7 period board).

---

## Status board (S10 exit)

| ID | Uncertainty | Status | Delivery / control path |
|----|-------------|--------|-------------------------|
| **U1** | Mixed-audio separation / reconstruction | **Open** | EN alternate track over FR mix (AVL-12); S9 continuity preserved |
| **U2** | Québécois ASR / diarization / alignment | **Partially resolved** | HITL corpus pack + linguistic gates; S10 aids only |
| **U3** | Cross-lingual TTS in fixed windows | **Partially resolved** | Adaptive **1.0×–1.25×**; overflow path; proxy pair improved; Leo residual open |

---

## Evidence index

| Artifact | Path |
|----------|------|
| This report | `docs/s10/u2-u3-continuity-report.md` |
| Continuity notes (AVL-60) | `docs/s10/u2-u3-continuity-notes.md` |
| S4 corpus gate | `docs/s4/corpus-pack-evidence-gate.md` |
| S6 timing gate | `docs/s6/timing-pack-evidence-gate.md` |
| S6 13-overflow log | `docs/s6/block-rate-log-13-overflow.md` |
| U2 embeddings trial | `corpus/u2_continuity/u2_embeddings_dialect_trial_2025-04-08.json` |
| U3 length-constrained | `corpus/u3_continuity/u3_length_constrained_translation_2025-04-09.json` |
| U3 duration-aware 13-overflow | `corpus/u3_continuity/u3_duration_aware_tts_13_overflow_2025-04-10.json` |
| U3 rate-cap reconfirm | `corpus/u3_continuity/u3_rate_cap_reconfirm_2025-04-11.json` |
| Report snapshot | `corpus/u2_continuity/u2_u3_continuity_report_2025-04-14.json` |

## Forbidden claims

- U2 or U3 **Closed** from S10 alone
- Full Leo ~270-block / 10-speaker automation
- Zero-residual Leo 13-overflow without masters
- Raising automatic rate default above **1.25×**
- Rewriting AVL-12 / moving U1 off **Open**
- Silent truncation of overflow blocks

## Acceptance

| Role | Name | Decision | Date |
|------|------|----------|------|
| Linguistic Review | Marie-Philippe Poulin Samson | **Record** U2/U3 Partial continuity vs S4/S6; no Closed | 2025-04-14 |

## Record location

| Artifact | Path |
|----------|------|
| This report | `docs/s10/u2-u3-continuity-report.md` |
| Prior notes | `docs/s10/u2-u3-continuity-notes.md` |
| S9 U1 exit (unchanged) | `docs/s9/u1-continuity-status-update.md` |
