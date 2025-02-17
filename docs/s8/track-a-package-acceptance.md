# S8 — Evidence Gate: Track A package acceptance (S0–S7 core experiments)

**YouTrack:** AVL-50  
**Sprint:** S8 - Evidence Pack (10–21 Feb 2025)  
**Date recorded:** 2025-02-17  
**Owner / Technical Direction:** Olivier Gingras-Audet (`olivier-leo-studio`)  
**Status:** **Accepted** — Track A core experiment evidence pack for S0–S7 outcomes  
**Package ID:** `track_a_evidence_pack_s0_s7_2025-02-17`  
**Scope:** Proxy practice trail + evidence-aligned Leo log rows where noted. Not a claim that Leo master end-to-end product is complete.

## Purpose

Technical Direction **accepts** the core experiment evidence pack for **Track A (S0–S7)** outcomes:

1. Separation decision (U1)  
2. Corpus / validation method (U2)  
3. Timing / adaptive bounds (U3)  
4. Assembly (alternate-track system path)  

Record acceptance for the **S8 Evidence Gate**. Continuity sprints **S9/S10** may extend open/partial uncertainties without rewriting this acceptance.

## Gate result

| Item | Status |
|------|--------|
| Separation decision pack linked | **Pass** (AVL-12 / AVL-13) |
| Corpus pack + TTS lock linked | **Pass** (AVL-26) |
| Timing pack + compression rule linked | **Pass** (AVL-38) |
| Assembly lineage + QC package linked | **Pass** (AVL-40 / AVL-41 / AVL-44) |
| Advancements 1–3 freeze linked | **Pass** (AVL-42) |
| Uncertainty board period status linked | **Pass** (AVL-43) |
| S8 docs checklist + assumptions + path confirmation | **Pass** (AVL-46 / AVL-47 / AVL-49) |
| Evidence readiness gate | **Pass** (`check_evidence_ready.py`) |
| Track A package acceptance | **Accepted** |
| Labour-savings claims | **Forbidden** (not accepted) |
| U1 Closed / U2 Closed / U3 Closed | **Forbidden** (statuses unchanged) |

---

## 1. Accepted outcome pillars

### 1.1 Separation decision (S0–S2)

| Field | Accepted content |
|-------|------------------|
| Decision | Acceptable automatic dialogue removal **not** achieved without material bed damage |
| Delivery architecture | **English alternate track** over original French mix |
| U1 status | **Open** |
| Evidence | AVL-2, AVL-5–13; `docs/s2/u1-decision-alternate-track.md`; separation pack gate |

### 1.2 Corpus (S3–S4)

| Field | Accepted content |
|-------|------------------|
| Method | Versioned HITL corpus v1–v4 + FR SRT + speaker table |
| Pack ID | `corpus_pack_proxy_2024-10-30` |
| TTS rule | No bulk TTS except against approved pack |
| U2 status | **Partially resolved** |
| Evidence | AVL-21–26; corpus pack gate |

### 1.3 Timing (S5–S6)

| Field | Accepted content |
|-------|------------------|
| Control | Per-block adaptive rate **1.0×–1.25×**; max automatic **1.25×** |
| Rule | Required compression **>25%** → rate adaptation unreliable |
| Log | **251 within / 13 accepted overflow / 0 silent truncation** |
| U3 status | **Partially resolved** |
| Evidence | AVL-34–38; timing pack gate |

### 1.4 Assembly (S7)

| Field | Accepted content |
|-------|------------------|
| Deliverable path | Dual-audio alternate track (proxy ~60s); Leo ~17:17 deferred |
| QC | System QC logged (residual FR expected; overflow spill retained; no hard voice/collision/gain fails) |
| Package | `assembly_lineage_qc_package_2025-01-20` |
| Evidence | AVL-39–45; assembly archive + evidence readiness |

---

## 2. Evidence pack index (acceptance pointers)

| # | Pillar | Gate / freeze | Path |
|---|--------|---------------|------|
| P1 | Separation | AVL-13 | `docs/s2/separation-pack-evidence-gate.md` |
| P2 | U1 decision | AVL-12 | `docs/s2/u1-decision-alternate-track.md` |
| P3 | Corpus | AVL-26 | `docs/s4/corpus-pack-evidence-gate.md` |
| P4 | Timing | AVL-38 | `docs/s6/timing-pack-evidence-gate.md` |
| P5 | Advancements 1–3 | AVL-42 | `docs/s7/advancements-1-3-knowledge-freeze.md` |
| P6 | Uncertainty board | AVL-43 | `docs/s7/uncertainty-board-period-status.md` |
| P7 | Assembly lineage | AVL-44 | `docs/s7/assembly-lineage-qc-archive.md` |
| P8 | Docs checklist | AVL-46 | `docs/s8/project-documentation-checklist.md` |
| P9 | Assumptions sweep | AVL-47 | `docs/s8/assumptions-register-sweep.md` |
| P10 | Gitea/artifact index | AVL-48 | `docs/s8/gitea-commit-artifact-index.md` |
| P11 | Path confirmation | AVL-49 | `docs/s8/required-artifacts-path-confirmation.md` |
| P12 | U1–U3 statements | AVL-3 + updates | `docs/s0/u1-u3-uncertainty-statements.md` |

Machine package: `corpus/evidence/track_a_evidence_pack_s0_s7_2025-02-17.json`

---

## 3. Working status after acceptance (unchanged)

| ID | Status | Continuity |
|----|--------|------------|
| U1 | **Open** | S9 |
| U2 | **Partially resolved** | S10 |
| U3 | **Partially resolved** | S10 |
| Character generation | **Out of scope** | — |

## 4. Explicit non-acceptance

This gate does **not** accept:

- Successful French-bed dialogue removal on the mono / no-stems master  
- Closure of U1, U2, or U3  
- Leo master zero-overflow / full 270×10 automation as demonstrated  
- Labour-hours saved or costing % as experimental outcomes  
- Still-working Assumptions Register rows (A-02, A-04, A-05, A-08, A-17) as final facts  

---

## Acceptance

| Role | Name | Decision | Date |
|------|------|----------|------|
| Technical Direction | Olivier Gingras-Audet | **Accept** Track A evidence pack for S0–S7 core experiments | 2025-02-17 |

YouTrack: Comment `Accepted: Track A package track_a_evidence_pack_s0_s7_2025-02-17 — S8 Evidence Gate` then Done.

## Record location

| Artifact | Path |
|----------|------|
| This gate | `docs/s8/track-a-package-acceptance.md` |
| Machine package | `corpus/evidence/track_a_evidence_pack_s0_s7_2025-02-17.json` |
| Experiment log | `docs/experiment-log.md` |
