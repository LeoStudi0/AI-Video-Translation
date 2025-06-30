# S0 — U1–U3 technological uncertainty statements

**YouTrack:** AVL-3  
**Sprint:** S0 - OTS Baseline (1–12 Jul 2024)  
**Date recorded:** 2024-07-08 (timesheet spent day; see `docs/closeout/AI-Video-Report.csv`)  
**Owner:** Olivier Gingras-Audet (timesheet)  
**Draft commit author:** Emil Karachun (git subject AVL-3, author date 2024-07-07)  
**Status:** Complete — statements recorded; U1 Open / U2–U3 Partial / character gen out of scope

## Purpose

Write and agree the three technological uncertainties. Confirm character generation is out of scope. Get Technical Direction acceptance.

## Scope boundary

| In scope | Out of scope |
|----------|----------------|
| French → English translation and dubbing pipeline | **Character generation** |
| Mixed-audio handling, ASR/diarization, TTS + timing, assembly | Routine polish unrelated to U1–U3 |
| System integration of those stages | Claiming OTS tools alone solve the mixed master |

**Confirmed:** Character generation is **out of scope**.

---

## U1 — Mixed-audio separation / reconstruction

**Uncertainty:** Can we attenuate or remove dialogue from a mixed mono documentary master (dialogue + music + SFX, no stems) while preserving music/SFX for English replace?

**Why uncertain:** OTS/stem tools assume clean vocals. Overlay leaves French audible (AVL-2). Mixed beds lack centre-channel/stem cues.

**Sprints:** S0–S2, continued S9  
**Working status:** **Open** — delivery path = English alternate track over original mix.

---

## U2 — Québécois ASR, diarization, and time alignment

**Uncertainty:** Can we obtain reliable transcription, speaker diarization, and time alignment for Québécois / informal French across ~ten speakers for block-level dubbing?

**Why uncertain:** Models degrade on joual, contractions, overlap, speech-over-music, merges.

**Sprints:** S3–S4, continued S10  
**Working status:** **Partially resolved** — ASR + human-in-the-loop corpus path.

**S4 confirmation (AVL-26, 2024-10-30):** Technical Direction (Olivier) accepted proxy **Corpus pack** `corpus_pack_proxy_2024-10-30` and locked **no bulk TTS** except against that approved version. U2 remains **partially** resolved: path demonstrated; Leo ~270-block / ~10-speaker Québécois reliability still open.

---

## U3 — Cross-lingual TTS within fixed timing windows (+ system integration)

**Uncertainty:** Can we generate English TTS that fits fixed French timing windows using per-block adaptive control, without silent end-to-end failure?

**Why uncertain:** EN duration rarely matches FR windows; global rate inadequate; assembly errors compound.

**Sprints:** S5–S7, continued S10  
**Working status:** **Partially resolved** — adaptive rate path with flagged overflows.

**S6 confirmation (AVL-38, 2024-12-16):** Evidence Gate Timing pack `timing_pack_proxy_2024-12-16` indexed (Daphne). General rule locked: **>25% required compression makes rate adaptation unreliable**. Automatic rate remains ≤1.25x; **251 within tolerance / 13 accepted overflow** logged with **no silent truncation**. U3 remains **partially** resolved: proxy path demonstrated; Leo zero-residual end-to-end fit still open.

**S7 freeze (AVL-42, 2025-01-16):** Technical Direction (Olivier) froze transferable **Advancements 1–3** knowledge statements (separation limits, corpus/validation method, adaptive timing bounds), including negative findings and **excluding labour-savings claims**. See `docs/s7/advancements-1-3-knowledge-freeze.md`. Working statuses unchanged: U1 Open / U2 Partial / U3 Partial.

**S7 uncertainty board (AVL-43, 2025-01-17):** Period status recorded: **U1 Open**; **U2 Partially resolved**; **U3 Partially resolved**. Next hypotheses noted for **S9** (U1) and **S10** (U2/U3). See `docs/s7/uncertainty-board-period-status.md`.

**S8 Evidence Gate (AVL-50, 2025-02-17):** Technical Direction (Olivier) **accepted** Track A core experiment evidence pack `track_a_evidence_pack_s0_s7_2025-02-17` for S0–S7 outcomes (separation decision, corpus, timing, assembly). Working statuses **unchanged**: U1 Open / U2 Partial / U3 Partial. See `docs/s8/track-a-package-acceptance.md`.

**GATE G6 / Sprint Close (AVL-67, 2025-06-30):** Technical Direction (Olivier) **accepted** the full FY package `fy_package_acceptance_2025-06-30` for span ending 30 Jun 2025 (evidence pack, assembly, uncertainty board freeze, final checklist). Working statuses **unchanged**: U1 Open / U2 Partial / U3 Partial. See `docs/closeout/fy-package-acceptance-g6.md`.

---

## Prioritization

**U1 → U2 → U3 → system integration → evidence pack**

**Continuity (after S7 board):** S9 → U1 hypotheses; S10 → U2/U3 hypotheses (board AVL-43).

**Track A acceptance (AVL-50):** S0–S7 evidence pack accepted; S9/S10 must not rewrite accepted Track A negative/partial findings.

**FY GATE G6 (AVL-67):** Sprint Close signed; does not close U1/U2/U3 or rewrite AVL-12 / Track A.

## Technical Direction acceptance

| Role | Name | Decision | Evidence |
|------|------|----------|----------|
| Technical Direction | Olivier Gingras-Audet | Accept / Reject | YouTrack AVL-3 comment |
| Draft author | Emil Karachun | Ready for review | This document |

YouTrack: Comment `Accepted: U1-U3 as in docs/s0/u1-u3-uncertainty-statements.md` then Done.

## Record location

| Artifact | Path |
|----------|------|
| This statement | `docs/s0/u1-u3-uncertainty-statements.md` |
| Period board (S7) | `docs/s7/uncertainty-board-period-status.md` |
| Related | AVL-1, AVL-2, AVL-43 |
