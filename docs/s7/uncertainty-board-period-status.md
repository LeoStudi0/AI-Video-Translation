# S7 — Uncertainty board (period status)

**YouTrack:** AVL-43  
**Sprint:** S7 - Assembly (13–24 Jan 2025)  
**Date recorded:** 2025-01-17  
**Owner / Technical Direction:** Olivier Gingras-Audet (`olivier-leo-studio`)  
**Status:** **Recorded** — period board after Advancements 1–3 freeze (AVL-42) and assembly QC (AVL-40/41)  
**Source statements:** `docs/s0/u1-u3-uncertainty-statements.md`  
**Machine snapshot:** `docs/s7/uncertainty_board_2025-01-17.json`

## Purpose

Record **period status** on the technological uncertainty board after S0–S7 experimental work:

- **U1** — Open  
- **U2** — Partially resolved  
- **U3** — Partially resolved  

Note **next hypotheses** for continuity sprints **S9** (U1) and **S10** (U2/U3). This board does **not** close any uncertainty and does **not** rewrite the S2 mono separation gate (AVL-12).

---

## Period status board (frozen for this record)

| ID | Uncertainty (short) | Period status | Delivery / method path (current) | Next sprint |
|----|---------------------|---------------|----------------------------------|-------------|
| **U1** | Mixed-audio separation / reconstruction | **Open** | EN **alternate track** over original FR mix (not bed replace) | **S9** U1 Continuity (10–21 Mar 2025) |
| **U2** | Québécois ASR / diarization / time alignment | **Partially resolved** | Versioned HITL corpus + approved pack before bulk TTS | **S10** U2/U3 Continuity (7–18 Apr 2025) |
| **U3** | Cross-lingual TTS in fixed timing windows + system integration | **Partially resolved** | Per-block adaptive rate ≤1.25×; >25% compression → overflow path; no silent truncation | **S10** U2/U3 Continuity (7–18 Apr 2025) |

### Why this status (evidence anchors)

| ID | Why not Closed | Key evidence |
|----|----------------|--------------|
| U1 | Acceptable automatic dialogue removal without material bed damage **not** achieved on mixed mono / no-stems path | AVL-2, AVL-5–13, AVL-12 decision; residual FR expected under alternate track (AVL-41) |
| U2 | Proxy HITL path works; Leo ~270-block / ~10-speaker Québécois reliability still open; automation alone unsafe for bulk TTS | AVL-26 corpus pack; Adv.2 freeze (AVL-42) |
| U3 | Adaptive path + 251/13 log exist; residual overflows accepted/flagged; Leo zero-residual end-to-end fit still open | AVL-35–38; Adv.3 freeze (AVL-42); spill on overflow blocks (AVL-41) |

### Character generation

**Out of scope** (unchanged since AVL-3).

---

## Next hypotheses — S9 (U1 Continuity)

**Constraint:** Do **not** rewrite the AVL-12 mono / no-stems negative conclusion. New tests may refine **scope** (e.g. stem-available material) without claiming the original master is “solved.”

| ID | Hypothesis (testable) | Intent |
|----|----------------------|--------|
| **H-U1-S9-01** | On **stereo / multichannel / stem-available** material (vs mono 16 kHz combined baseline), dialogue attenuation can preserve a usable music/SFX bed at lower bed-damage than S1–S2 configs | Compare material class vs mono baseline |
| **H-U1-S9-02** | Re-running **best prior configs** plus new options on that expanded material class yields measurable bed-preservation gains without high residual French | Re-measure FM-RF vs FM-ML/FM-EB tradeoff |
| **H-U1-S9-03** | Period decision remains **Open** or moves to **Partial** only if evidence supports a **new** material class — without reversing the mono gate | Governance update only |

**S9 exit note required:** Written U1 update dated in March 2025; mono 16 kHz negative finding preserved.

---

## Next hypotheses — S10 (U2 / U3 Continuity)

### U2

| ID | Hypothesis (testable) | Intent |
|----|----------------------|--------|
| **H-U2-S10-01** | **Speaker reference embeddings** and/or dialect-aware prompts improve diarization / speaker consistency vs the validated project corpus (HITL still required for TTS gate) | Reduce merge/overlap errors; keep human approval |

### U3

| ID | Hypothesis (testable) | Intent |
|----|----------------------|--------|
| **H-U3-S10-01** | **Length-constrained translation** from per-block window budgets reduces required compression before TTS | Cut overflow class size upstream |
| **H-U3-S10-02** | **Duration-aware TTS** (or settings) on the **S6 13-overflow class** improves fit within ≤1.25× without silent truncation | Target confirmed overflow typology |
| **H-U3-S10-03** | Automatic band remains **1.0×–1.25×** unless a **new listening study** revises the AVL-35 cap | Control lock retained by default |

**S10 exit note required:** Results vs 13-block overflow typology; human approval gates retained; regression against reference corpus method.

---

## Board rules (period)

| Allowed | Forbidden |
|---------|-----------|
| Status labels: Open / Partially resolved / Closed (only with new gate) | Closing U1/U2/U3 on this board alone |
| Logging next hypotheses for S9/S10 | Labour-savings claims |
| Pointing to Adv.1–3 freeze + evidence packs | Rewriting AVL-12 mono separation conclusion |

---

## Acceptance

| Role | Name | Decision | Date |
|------|------|----------|------|
| Technical Direction | Olivier Gingras-Audet | **Record** period board: U1 Open; U2 Partial; U3 Partial + S9/S10 hypotheses | 2025-01-17 |

YouTrack: Comment `Recorded: Uncertainty board U1 Open; U2/U3 Partially resolved; S9/S10 hypotheses noted — docs/s7/uncertainty-board-period-status.md` then Done.

## Record location

| Artifact | Path |
|----------|------|
| This board | `docs/s7/uncertainty-board-period-status.md` |
| JSON snapshot | `docs/s7/uncertainty_board_2025-01-17.json` |
| Base statements | `docs/s0/u1-u3-uncertainty-statements.md` |
| Advancements freeze | `docs/s7/advancements-1-3-knowledge-freeze.md` |
