# S9 — U1 continuity status update (mono gate preserved)

**YouTrack:** AVL-55  
**Sprint:** S9 - U1 Continuity (10–21 Mar 2025)  
**Date recorded:** 2025-03-14  
**Owner / Technical Direction:** Olivier Gingras-Audet (`olivier-leo-studio`)  
**Status:** **Recorded** — U1 remains **Open**; no Partial move  
**Machine snapshot:** `corpus/u1_continuity/u1_status_update_2025-03-14.json`  
**Latest pointer:** `corpus/u1_continuity/u1_status_update_latest.json`  
**Verify:** `python scripts/check_u1_continuity_status.py`  
**Constraint:** Does **not** rewrite the S2 mono 16 kHz negative finding (AVL-12)

## Purpose

Produce the dated **U1 continuity report** required at S9 exit (H-U1-S9-03 / AVL-43 board):

- Status remains **Open**, or moves to **Partial** only with new evidence for a **new material class**
- Do **not** rewrite the mono 16 kHz / no-stems negative conclusion from S2

## Decision (this card)

| Field | Value |
|-------|--------|
| **U1 status** | **Open** (unchanged) |
| **Delivery architecture** | English **alternate track** over original French mix (unchanged) |
| **Partial for new material class?** | **No** — stereo / stem-available proxy classes did not clear usable bed-replace |
| **AVL-12 mono gate** | **Preserved** — not rewritten, not reversed |
| **U1 Closed?** | **Forbidden** — not claimed |

### Explicit preservation of S2 mono conclusion (AVL-12)

The following remains the governing negative finding for the **mono 16 kHz combined dialogue/music/SFX, no-stems** class (and the Track A baseline shaped to it):

> Acceptable automatic dialogue removal was not achieved on this mixed master **without material bed damage**. Deliverable architecture is locked to **English as an alternate audio track over the original French mix**. **U1 remains Open.**

This S9 update **reaffirms** that sentence. It does **not** amend, soften, or replace it.

---

## Evidence reviewed (S9 continuity)

| Ticket | Date | Result relevant to U1 |
|--------|------|------------------------|
| AVL-51 | 2025-03-10 | Continuity readiness gate; mono gate must stay preserved before tests |
| AVL-52 | 2025-03-11 | Masters selected: `TM_BASE_MONO16`, `TM_STEREO_MIX`, `TM_STEM_AVAILABLE` (Leo doc deferred) |
| AVL-53 | 2025-03-12 | Stereo / stems vs mono: bed ~2% all classes; H-U1-S9-01 **not supported** |
| AVL-54 | 2025-03-13 | Best prior + dialogue-conditioned re-run: **no** usable bed; H-U1-S9-02 **not supported** |

### Hypothesis outcomes

| ID | Outcome |
|----|---------|
| **H-U1-S9-01** | Not supported on this proxy — stereo / estimated-stem classes did not preserve a usable bed vs mono baseline |
| **H-U1-S9-02** | Not supported — re-run priors + dialogue-conditioned options leave FM-RF ↔ FM-EB tradeoff |
| **H-U1-S9-03** | **Open retained** — insufficient evidence for Partial on any new material class |

### Why not Partial

Partial would require evidence that a **new** material class (e.g. true production stems or true multichannel M&E) supports dialogue attenuation with usable bed **without** reversing the mono gate. S9 proxy stereo and **algorithmic** stem packs did not meet that bar. Estimated Demucs stems are not production M&E.

---

## Status board (U1 row after S9)

| ID | Uncertainty | Status after S9 | Delivery path | Notes |
|----|-------------|-----------------|---------------|-------|
| **U1** | Mixed-audio separation / reconstruction | **Open** | EN alternate track over FR mix | Continuity tested; mono gate preserved |
| U2 | (unchanged this card) | Partially resolved | — | S10 continuity |
| U3 | (unchanged this card) | Partially resolved | — | S10 continuity |

Period board source (S7): `docs/s7/uncertainty-board-period-status.md` — this card is the **S9 exit note**, not a rewrite of that file’s S7 freeze.

---

## Forbidden claims (reaffirmed)

- Claiming mono 16 kHz / no-stems bed-replace is “solved”
- Rewriting or deleting AVL-12 / Separation pack negative findings
- Treating stereo or estimated-stem proxy results as proof that the original master class is solved
- Closing U1 based on S9 continuity alone
- Labour-savings claims

---

## Acceptance

| Role | Name | Decision | Date |
|------|------|----------|------|
| Technical Direction | Olivier Gingras-Audet | **Record** U1 **Open**; mono gate preserved; no Partial | 2025-03-14 |

YouTrack: Comment `Recorded: U1 continuity status Open; mono 16 kHz gate preserved; no Partial — docs/s9/u1-continuity-status-update.md` then Done.

## Record location

| Artifact | Path |
|----------|------|
| This report | `docs/s9/u1-continuity-status-update.md` |
| Machine snapshot | `corpus/u1_continuity/u1_status_update_2025-03-14.json` |
| Latest pointer | `corpus/u1_continuity/u1_status_update_latest.json` |
| Status gate | `scripts/check_u1_continuity_status.py` |
| S2 mono decision (unchanged) | `docs/s2/u1-decision-alternate-track.md` |
| S9 evidence | AVL-52 / AVL-53 / AVL-54 notes under `docs/s9/` |
