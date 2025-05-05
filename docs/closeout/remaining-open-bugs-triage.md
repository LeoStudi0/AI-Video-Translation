# Close-out — Triage and fix remaining open bugs before freeze

**YouTrack:** AVL-62  
**Sprint:** Close-out (5 May – 30 Jun 2025)  
**Date recorded:** 2025-05-05  
**Owner / QA:** Emilie (`emilie-leo-studio`)  
**Status:** Complete — all open Bug issues Closed or formally Deferred; no unresolved Critical/Show-stopper without TD waiver  
**Machine snapshot:** `corpus/closeout/freeze_bug_disposition_2025-05-05.json`  
**Latest pointer:** `corpus/closeout/freeze_bug_disposition_latest.json`  
**Verify:** `python scripts/check_freeze_ready.py`  
**Constraint:** Does not rewrite AVL-12, Track A acceptance, or U1 Open / U2–U3 Partial board status

## Purpose

Before documentation freeze:

1. Close or **formally defer** every remaining open Bug from S3–S10 triage registers  
2. Fix freeze blockers discovered at Close-out entry  
3. Ensure **no unresolved Critical / Show-stopper / Blocker** without a Technical Direction waiver note

## Critical / Show-stopper / Blocker gate

| Severity class | Open unresolved? | TD waiver required? | Result |
|----------------|------------------|---------------------|--------|
| Critical | **None** | N/A | Pass |
| Show-stopper | **None** | N/A | Pass |
| Blocker (freeze) | **None** after AVL-62 fixes | N/A | Pass |

**Technical Direction waiver note:** Not applicable — no Critical or Show-stopper remains open. Prior Blockers from S3–S10 were already Fixed in their sprint triage cards; AVL-62 freeze Blockers (BUG-FRZ-01…04) are Fixed in this card.

---

## New freeze bugs (AVL-62)

| ID | Area | Severity | Action |
|----|------|----------|--------|
| BUG-FRZ-01 | No freeze readiness gate for open Critical/Show-stopper | Blocker | **Fixed** — `scripts/check_freeze_ready.py` |
| BUG-FRZ-02 | S10 exit (AVL-57…61) missing from Gitea / checklist / path confirm | High | **Fixed** — TICKET_META, REPO-27…32, FRZ-01…06 |
| BUG-FRZ-03 | README / sprint calendar missing Close-out card dates | Medium | **Fixed** — Close-out section + AVL-62 date |
| BUG-FRZ-04 | No consolidated freeze disposition for historical deferred Bugs | High | **Fixed** — this register + snapshot |
| BUG-FRZ-05 | `check_asr_paths` / ASR-10 seed language stale vs S4 corpus | Low | **Closed** — superseded (corpus seeded; `check_corpus_paths`) |

## Historical deferred — freeze disposition

Every prior **Deferred** Bug is either **Closed (superseded)** or **Formally deferred** for freeze. None are Critical/Show-stopper.

| Legacy ID | Severity | Freeze disposition | Rationale |
|-----------|----------|--------------------|-----------|
| BUG-SEP-06 | Low | **Formally deferred** | Design: mono WAV cannot drive centre-channel; S2 uses stereo MP4 |
| BUG-SEP-08 | Low | **Formally deferred** | Large media gitignored; vault sync outside repo (AVL-13 paths) |
| BUG-ASR-07 | Low | **Formally deferred** | VTT unsupported; convert to SRT (documented) |
| BUG-ASR-08 | Process | **Formally deferred** | Paid OpenAI diarize blocked; local substitute primary (AVL-15) |
| BUG-ASR-09 | Low | **Formally deferred** | Use per-clip JSON under assets archive |
| BUG-ASR-10 | Gate risk | **Closed (superseded)** | `corpus/v1_raw_asr` seeded in S4; no longer open seed gap |
| BUG-CORP-05 | Low | **Closed (superseded)** | Replaced by `check_corpus_paths.py` for S5+ |
| BUG-CORP-07 | Gate risk | **Formally deferred** | Proxy ≠ Leo 270×10; pack scoped proxy (AVL-26 / U2 Partial) |
| BUG-TTS-06 | Process | **Formally deferred** | `tts-1-hd` needs paid key; edge-tts substitute remains |
| BUG-TIME-07 | Gate risk | **Formally deferred** | Leo overflow residual; U3 Partial (AVL-38 / S10) |
| BUG-ASM-05 | Medium | **Formally deferred** | Abrupt joins polish; logged QC; does not block freeze |
| BUG-EVD-06 | Deferred | **Formally deferred** | Same residual as ASM-05 / overflow spill; not index blocker |
| BUG-U1C-14 | Low | **Formally deferred** | `assets/s9/*` gitignored; rebuild scripts + vault sync |

## Fixes landed

1. `scripts/check_freeze_ready.py` — S10 exit + disposition register; fail closed on Critical/Show-stopper/Blocker not fixed  
2. `scripts/index_gitea_commits_artifacts.py` — AVL-57…62 meta; freeze/continuity scripts  
3. `scripts/build_project_docs_checklist.py` — REPO-27…32  
4. `scripts/confirm_required_artifacts.py` — FRZ-01…06  
5. `docs/sprint-calendar.md` / `README.md` / `docs/experiment-log.md` — Close-out entry  

Verified:

```text
python scripts/check_u2_u3_continuity_status.py
python scripts/check_freeze_ready.py
```

## YouTrack Bug issues to create / update (Type = Bug)

Link to sprint **Close-out**, relate to **AVL-62**.

### Bug 1 — Title
`[FRZ] No freeze readiness gate for Critical/Show-stopper Bugs`

**Description:** Close-out could proceed without a machine check that open Critical/Show-stopper items are Fixed or TD-waived.  
**Fix:** `check_freeze_ready.py` (AVL-62).  
**State:** Fixed / Done after verify.

### Bug 2 — Title
`[FRZ] S10 continuity exit missing from Gitea / checklist / path confirmation`

**Description:** Living indexes stopped at AVL-56; AVL-57…61 report/gates absent.  
**Fix:** extend TICKET_META, REPO-27…32, FRZ rows (AVL-62).  
**State:** Fixed / Done after verify.

### Bug 3 — Title
`[FRZ] Historical Deferred Bugs lacked freeze close-or-defer disposition`

**Description:** Prior Deferred items still read as open residual without Close-out formal disposition.  
**Fix:** freeze disposition register (AVL-62).  
**State:** Fixed / Done — all Closed or Formally deferred.

## Pre-freeze checklist

```bash
python scripts/check_u2_u3_continuity_status.py
python scripts/check_freeze_ready.py
```

## Record location

| Artifact | Path |
|----------|------|
| This triage | `docs/closeout/remaining-open-bugs-triage.md` |
| Bug register JSON | `docs/closeout/freeze-bugs.json` |
| Disposition snapshot | `corpus/closeout/freeze_bug_disposition_2025-05-05.json` |
| Experiment log | `docs/experiment-log.md` |
