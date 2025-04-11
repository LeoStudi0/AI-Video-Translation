# S10 — Reconfirm 1.0×–1.25× automatic rate cap

**YouTrack:** AVL-60  
**Sprint:** S10 - U2 U3 Continuity (7–18 Apr 2025)  
**Date recorded:** 2025-04-11  
**Owner / Technical Direction:** Olivier Gingras-Audet (`olivier-leo-studio`)  
**Status:** **Reconfirmed** — operating band remains **1.0×–1.25×**  
**Hypothesis:** H-U3-S10-03  
**Machine snapshot:** `corpus/u3_continuity/u3_rate_cap_reconfirm_2025-04-11.json`  
**Verify:** `python scripts/reconfirm_rate_cap_1_25.py`  
**Prior lock (unchanged):** `corpus/tts/rate_cap_lock_2024-12-11.json` (AVL-35)

## Purpose

Reconfirm the operating rate cap with listening review. Keep **1.0×–1.25×** unless a **documented new listening study** justifies change. Update **U2/U3 continuity notes**.

## Listening review (reconfirm)

| Source | Value |
|--------|--------|
| Study | AVL-35 listening grid through 1.35× (`docs/s6/listening-grid-1-35.md`) |
| Blocks | BLK_0001, BLK_0005, BLK_0007, BLK_0008 |
| Criteria | Cadence / intelligibility / voice identity (1–5; automatic pass ≥4) |

| Rate | Mean cadence | Mean intelligibility | Mean identity | Pass automatic? |
|-----:|-------------:|---------------------:|--------------:|:---------------:|
| 1.00–1.20 | (see JSON) | … | … | Yes (in-band) |
| **1.25** | Cap | Cap | Cap | **Yes (cap)** |
| 1.30–1.35 | Degraded | Degraded | Degraded | **No** |

**New listening study revising the cap?** **No.**  
AVL-59 duration-aware TTS targets synthesis rate toward window fit; it is **not** a replacement playback listening grid and does **not** authorize raising the automatic cap.

## Code / lock consistency

| Check | Result |
|-------|--------|
| `rate_cap_lock_latest.json` `max_automatic_rate` | **1.25** LOCKED |
| `scripts/adaptive_rate.py` `RATE_MAX` | **1.25** |
| Agreement | **Pass** |

## Decision (accepted)

| Field | Value |
|-------|--------|
| Automatic band | **1.0× – 1.25×** |
| Max automatic rate | **1.25×** |
| Revise cap? | **No** |
| Overflow / >25% compression rule | Unchanged (AVL-38) |
| Silent truncation | Still **forbidden** |

## U2 / U3 continuity notes (S10)

See also: [`docs/s10/u2-u3-continuity-notes.md`](u2-u3-continuity-notes.md)

| ID | Status after S10 | Continuity note |
|----|------------------|-----------------|
| **U1** | **Open** | Unchanged; AVL-12 mono gate preserved (S9) |
| **U2** | **Partially resolved** | H-U2-S10-01 trialed (AVL-57); HITL gates retained |
| **U3** | **Partially resolved** | H-U3-S10-01/02 trialed (AVL-58/59); **H-U3-S10-03 retained** (this card) |

## Acceptance

| Role | Name | Decision | Date |
|------|------|----------|------|
| Technical Direction | Olivier Gingras-Audet | **Reconfirm** 1.0×–1.25×; no cap revision | 2025-04-11 |

YouTrack: Comment `Reconfirmed: automatic rate cap 1.0x-1.25x retained; H-U3-S10-03 — docs/s10/rate-cap-1-25-reconfirm.md` then Done.

## Record location

| Artifact | Path |
|----------|------|
| This note | `docs/s10/rate-cap-1-25-reconfirm.md` |
| Continuity notes | `docs/s10/u2-u3-continuity-notes.md` |
| Reconfirm JSON | `corpus/u3_continuity/u3_rate_cap_reconfirm_2025-04-11.json` |
| Script | `scripts/reconfirm_rate_cap_1_25.py` |
| Original S6 lock | `corpus/tts/rate_cap_lock_2024-12-11.json` |
