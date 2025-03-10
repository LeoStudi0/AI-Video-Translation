# S9 — Triage bugs from S8 evidence work

**YouTrack:** AVL-51  
**Sprint:** S9 - U1 Continuity (10–21 Mar 2025)  
**Date recorded:** 2025-03-10  
**Owner:** Daphne Messier (`daphne-leo-studio`) — compliance / records  
**Status:** Complete — blockers fixed before U1 continuity tests; Bugs listed for YouTrack  
**Inputs:** AVL-46…AVL-50 evidence pack / Track A acceptance

## Purpose

Review open defects from evidence indexing and artifact packaging. Fix blockers before U1 continuity tests. Create **Bug** issues for concrete failures.

## Triage summary

| ID | Area | Severity | Action |
|----|------|----------|--------|
| BUG-EVD-01 | Evidence scanners overwrite dated freeze snapshots on re-run | Blocker | **Fixed** — `evidence_io.write_dated_immutable`; keep dated, refresh `*_latest` only |
| BUG-EVD-02 | `check_evidence_ready` did not require Track A acceptance | Blocker | **Fixed** — require Track A pack + acceptance doc + path confirmation |
| BUG-EVD-03 | No S9 U1 continuity readiness gate | Blocker | **Fixed** — `scripts/check_u1_continuity_ready.py` (preserves AVL-12) |
| BUG-EVD-04 | Docs checklist omitted S8 Track A / assumptions / path confirmation | Medium | **Fixed** — REPO-13…REPO-18 on living `*_latest` checklist |
| BUG-EVD-05 | Gitea index stopped at AVL-48; missing AVL-49/50 tips | Medium | **Fixed** — TICKET_META extended; latest index refreshed (dated kept) |
| BUG-EVD-06 | Abrupt joins / overflow spill from prior QC | Deferred | **Retained** — not evidence-index blockers; U3/assembly polish |

## Fixes landed

1. `scripts/evidence_io.py` — immutable dated snapshot helper  
2. `scripts/build_project_docs_checklist.py` — immutable dated write; REPO-13…18  
3. `scripts/confirm_required_artifacts.py` — immutable dated write  
4. `scripts/index_gitea_commits_artifacts.py` — immutable dated write; AVL-49…51 meta  
5. `scripts/check_evidence_ready.py` — Track A + path confirmation required  
6. `scripts/check_u1_continuity_ready.py` — S9 entry gate  

Verified:

```text
python scripts/check_evidence_ready.py
python scripts/check_u1_continuity_ready.py
python scripts/build_project_docs_checklist.py   # KEEP dated …
python scripts/confirm_required_artifacts.py     # KEEP dated …
python scripts/index_gitea_commits_artifacts.py  # KEEP dated …
```

## YouTrack Bug issues to create (Type = Bug)

Link to sprint **S9 - U1 Continuity**, relate to **AVL-51**.

### Bug 1 — Title
`[EVD] Evidence scanners overwrite dated S8 freeze JSON on re-run`

**Description:** Re-running checklist / gitea index / path confirmation rewrote `*_2025-02-1x.json` snapshots, mutating freeze evidence.  
**Fix:** `write_dated_immutable` (AVL-51).  
**State:** Fixed / Done after verify.

### Bug 2 — Title
`[EVD] Evidence readiness gate skipped Track A package acceptance`

**Description:** S8 freeze gate could pass without `track_a_evidence_pack_latest.json` Accepted.  
**Fix:** require Track A pack + acceptance doc in `check_evidence_ready.py` (AVL-51).  
**State:** Fixed / Done after verify.

### Bug 3 — Title
`[EVD] No U1 continuity readiness gate before S9 stereo/stem tests`

**Description:** S9 could start without verifying Track A acceptance and AVL-12 mono alternate-track decision still Open.  
**Fix:** `check_u1_continuity_ready.py` (AVL-51).  
**State:** Fixed / Done after verify.

### Bug 4 — Title
`[EVD] Project docs checklist missing Track A / S8 acceptance artifacts`

**Description:** Living checklist stopped before AVL-47…50 paths.  
**Fix:** REPO-13…18 on latest checklist (AVL-51).  
**State:** Fixed / Done after verify.

### Bug 5 — Title
`[EVD] Gitea commit index incomplete for AVL-49/50`

**Description:** Index meta ended at AVL-48; later acceptance commits not mapped.  
**Fix:** extend TICKET_META; refresh latest only (AVL-51).  
**State:** Fixed / Done after verify.

## Pre-U1-continuity checklist

```bash
python scripts/check_evidence_ready.py
python scripts/check_u1_continuity_ready.py
```

## Record location

| Artifact | Path |
|----------|------|
| This triage | `docs/s9/s8-evidence-bug-triage.md` |
| Bug register JSON | `docs/s9/s8-evidence-bugs.json` |
| Experiment log | `docs/experiment-log.md` |
