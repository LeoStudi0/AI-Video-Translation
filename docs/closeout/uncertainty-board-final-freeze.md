# Close-out — Final uncertainty board freeze (U1 / U2 / U3)

**YouTrack:** AVL-66  
**Sprint:** Close-out (5 May – 30 Jun 2025)  
**Date recorded:** 2025-05-09  
**Owner / Technical Direction:** Olivier Gingras-Audet (`olivier-leo-studio`)  
**Status:** **Frozen** — end-of-span board  
**Prior period board:** `docs/s7/uncertainty-board-period-status.md` (AVL-43 / 2025-01-17)  
**Machine snapshot:** `corpus/closeout/uncertainty_board_final_2025-05-09.json`  
**Latest pointer:** `corpus/closeout/uncertainty_board_final_latest.json`  
**Verify:** `python scripts/check_uncertainty_board_final.py`  
**Constraint:** Does **not** rewrite AVL-12 mono gate; does **not** close U1/U2/U3

## Purpose

Freeze **end-of-span** technological uncertainty status after S9 / S10 continuity and Close-out pack entry:

| ID | End-of-span status |
|----|--------------------|
| **U1** | **Open** (updated with S9 evidence; still Open — no Partial) |
| **U2** | **Partially resolved** |
| **U3** | **Partially resolved** |

Attach **continuity report links** for U1 (S9) and U2/U3 (S10).

---

## End-of-span status board (frozen)

| ID | Uncertainty (short) | End-of-span status | Delivery / method path | Continuity report |
|----|---------------------|--------------------|------------------------|-------------------|
| **U1** | Mixed-audio separation / reconstruction | **Open** | EN **alternate track** over original FR mix (not bed replace); mono 16 kHz gate preserved | [AVL-55 U1 continuity status](../s9/u1-continuity-status-update.md) |
| **U2** | Québécois ASR / diarization / time alignment | **Partially resolved** | HITL corpus pack + linguistic gates; S10 automation aids only | [AVL-61 U2/U3 continuity report](../s10/u2-u3-continuity-report.md) |
| **U3** | Cross-lingual TTS in fixed timing windows | **Partially resolved** | Adaptive **1.0×–1.25×**; overflow path; no silent truncation | [AVL-61 U2/U3 continuity report](../s10/u2-u3-continuity-report.md) |

### Continuity report links (required attachments)

| Uncertainty | Report | Date | Snapshot |
|-------------|--------|------|----------|
| **U1** | `docs/s9/u1-continuity-status-update.md` | 2025-03-14 | `corpus/u1_continuity/u1_status_update_2025-03-14.json` |
| **U2 / U3** | `docs/s10/u2-u3-continuity-report.md` | 2025-04-14 | `corpus/u2_continuity/u2_u3_continuity_report_2025-04-14.json` |
| **U2 / U3 notes** | `docs/s10/u2-u3-continuity-notes.md` | 2025-04-11 | (period notes; report is governing exit) |

### Why this status (end-of-span)

| ID | Why not Closed | Continuity outcome |
|----|----------------|--------------------|
| **U1** | Acceptable automatic dialogue removal without material bed damage **not** achieved; S9 stereo/stem proxies did not clear usable bed-replace | H-U1-S9-01/02 **not supported**; H-U1-S9-03 retains **Open**; AVL-12 preserved |
| **U2** | Proxy HITL path works; Leo ~270-block / ~10-speaker automation still open | H-U2-S10-01 aids only; HITL retained; Partial vs S4 method |
| **U3** | Adaptive path + 251/13 typology exist; Leo residual overflow slots remain | H-U3-S10-01/02/03: proxy improved; rate cap reconfirmed; Partial vs S6 typology |

### Character generation

**Out of scope** (unchanged since AVL-3).

---

## S9 / S10 hypothesis outcomes (closed for this span)

| ID | Outcome |
|----|---------|
| **H-U1-S9-01** | Not supported — stereo/stem classes did not preserve usable bed vs mono |
| **H-U1-S9-02** | Not supported — best prior + dialogue-conditioned re-run: no usable bed |
| **H-U1-S9-03** | **Open retained** — no Partial for new material class |
| **H-U2-S10-01** | Supported as **aid** under S4 method — HITL retained |
| **H-U3-S10-01** | Supported on proxy — length budgets / `lc_tight` for overflow pair |
| **H-U3-S10-02** | Partially supported — proxy 2/13 clear; 11 Leo slots deferred |
| **H-U3-S10-03** | Supported — automatic band remains **1.0×–1.25×** |

No further S9/S10 continuity hypotheses are opened on this freeze board.

---

## Board rules (end-of-span freeze)

| Allowed | Forbidden |
|---------|-----------|
| Status labels: Open / Partially resolved | Closing U1, U2, or U3 on this freeze alone |
| Attaching continuity report links | Rewriting AVL-12 mono separation conclusion |
| Citing S9 Open retention + S10 Partial retention | Labour-savings claims |
| Pointing to close-out pack | Treating Still-working Assumptions as Closed uncertainties |

---

## Linked close-out pack

| Artifact | Path |
|----------|------|
| Freeze bugs (AVL-62) | `docs/closeout/remaining-open-bugs-triage.md` |
| Docs checklist (AVL-63) | `docs/closeout/final-documentation-checklist-signoff.md` |
| FY pipeline tag (AVL-64) | `docs/closeout/fy-pipeline-gitea-release.md` |
| Assumptions final (AVL-65) | `docs/closeout/assumptions-register-status-sheet-final.md` |
| This board freeze (AVL-66) | `docs/closeout/uncertainty-board-final-freeze.md` |

## Acceptance

| Role | Name | Decision | Date |
|------|------|----------|------|
| Technical Direction | Olivier Gingras-Audet | **Freeze** end-of-span: U1 Open; U2 Partial; U3 Partial + continuity links | 2025-05-09 |

YouTrack: Comment `Frozen: Uncertainty board U1 Open; U2/U3 Partially resolved; continuity reports attached — docs/closeout/uncertainty-board-final-freeze.md` then Done.

## Record location

| Artifact | Path |
|----------|------|
| This freeze | `docs/closeout/uncertainty-board-final-freeze.md` |
| JSON snapshot | `corpus/closeout/uncertainty_board_final_2025-05-09.json` |
| Latest pointer | `corpus/closeout/uncertainty_board_final_latest.json` |
| Prior S7 board | `docs/s7/uncertainty-board-period-status.md` |
| U1 continuity | `docs/s9/u1-continuity-status-update.md` |
| U2/U3 continuity | `docs/s10/u2-u3-continuity-report.md` |
