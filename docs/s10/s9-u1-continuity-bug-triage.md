# S10 — Triage bugs from S9 U1 continuity work

**YouTrack:** AVL-56  
**Sprint:** S10 - U2 U3 Continuity (7–18 Apr 2025)  
**Date recorded:** 2025-04-07  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — blockers fixed before U2/U3 trials; Bugs listed for YouTrack  
**Inputs:** AVL-51…AVL-55 U1 continuity trail

## Purpose

Review open defects from S9 separation continuity tests. Fix blockers before U2/U3 trials. Create **Bug** issues for concrete failures.

## Triage summary

| ID | Area | Severity | Action |
|----|------|----------|--------|
| BUG-U1C-01 | S9 writers overwrite dated freeze JSON on re-run | Blocker | **Fixed** — `write_dated_immutable` in prepare/compare/rerun |
| BUG-U1C-02 | U1 status gate too thin for S10 entry | High | **Fixed** — require S9 exit artifact set + mono flags |
| BUG-U1C-03 | No S10 U2/U3 continuity readiness gate | High | **Fixed** — `scripts/check_u2_u3_continuity_ready.py` |
| BUG-U1C-04 | `prepare_u1_continuity_masters` soft-fails empty stems | High | **Fixed** — fail closed if C1–C4 stems incomplete |
| BUG-U1C-05 | Status gate undocumented / unlinked | High | **Fixed** — verify command on AVL-55 note + checklist REPO-19…26 |
| BUG-U1C-06 | Gitea index / KEY_SCRIPTS stop at AVL-51 | Medium | **Fixed** — AVL-52…56 meta + U1 scripts |
| BUG-U1C-07 | Docs checklist / path confirmation omit S9 exit | Medium | **Fixed** — REPO-19…26; U1C-01…06 |
| BUG-U1C-08 | README missing S10; S9 still “in progress” | Medium | **Fixed** — S9 complete; S10 section |
| BUG-U1C-09 | Sprint calendar / experiment-log missing S10 dates | Medium | **Fixed** — S10 card-date table + calendar line |
| BUG-U1C-10 | `rerun_…` hides FFmpeg stderr | Medium | **Fixed** — print stderr on failure |
| BUG-U1C-11 | Manifest missing AVL-53/54/55 pointers | Medium | **Fixed** — selected_u1_* keys |
| BUG-U1C-12 | C4 clip end hardcoded 60.0 vs None | Low | **Fixed** — align to `None` (duration end) |
| BUG-U1C-13 | Weak U1 Closed detection in status gate | Low | **Fixed** — explicit Open status assert |
| BUG-U1C-14 | `assets/s9/*` gitignored (vault sync) | Low | **Deferred** — rebuild scripts; vault sync manual |

## Fixes landed

1. `scripts/prepare_u1_continuity_masters.py` — immutable dated write; stem fail-closed  
2. `scripts/compare_u1_stereo_stems_vs_mono.py` — immutable dated write; manifest pointer  
3. `scripts/rerun_u1_best_prior_dlg_conditioned.py` — immutable dated write; FFmpeg stderr; C4 window  
4. `scripts/check_u1_continuity_status.py` — S9 exit artifact set  
5. `scripts/check_u2_u3_continuity_ready.py` — S10 entry gate  
6. `scripts/build_project_docs_checklist.py` — REPO-19…26  
7. `scripts/confirm_required_artifacts.py` — U1C-01…06  
8. `scripts/index_gitea_commits_artifacts.py` — AVL-52…56 + KEY_SCRIPTS  

Verified:

```text
python scripts/check_u1_continuity_ready.py
python scripts/check_u1_continuity_status.py
python scripts/check_u2_u3_continuity_ready.py
python scripts/build_project_docs_checklist.py   # KEEP dated …
python scripts/confirm_required_artifacts.py     # KEEP dated …
python scripts/index_gitea_commits_artifacts.py  # KEEP dated …
```

## YouTrack Bug issues to create (Type = Bug)

Link to sprint **S10 - U2 U3 Continuity**, relate to **AVL-56**.

### Bug 1 — Title
`[U1C] S9 continuity writers overwrite dated freeze JSON on re-run`

**Description:** Re-running prepare/compare/rerun rewrote `u1_*_2025-03-1x.json` freeze snapshots.  
**Fix:** `write_dated_immutable` (AVL-56).  
**State:** Fixed / Done after verify.

### Bug 2 — Title
`[U1C] U1 status gate skipped S9 exit artifact set`

**Description:** Status check passed without masters/compare/rerun metrics or evidence path existence.  
**Fix:** extend `check_u1_continuity_status.py` (AVL-56).  
**State:** Fixed / Done after verify.

### Bug 3 — Title
`[U1C] No S10 U2/U3 continuity readiness gate`

**Description:** U2/U3 trials could start without verifying S9 U1 exit Open + mono gate + Track A Partial U2/U3.  
**Fix:** `check_u2_u3_continuity_ready.py` (AVL-56).  
**State:** Fixed / Done after verify.

### Bug 4 — Title
`[U1C] Stem-available master pack could register with missing Demucs stems`

**Description:** Missing C1–C4 Demucs stems only WARN’d; `TM_STEM_AVAILABLE` still marked stems_available.  
**Fix:** fail closed in `prepare_u1_continuity_masters.py` (AVL-56).  
**State:** Fixed / Done after verify.

### Bug 5 — Title
`[U1C] Gitea / checklist / path confirmation incomplete for AVL-52…55`

**Description:** Index and living checklist stopped before S9 exit artifacts.  
**Fix:** REPO-19…26, U1C-01…06, TICKET_META AVL-52…56 (AVL-56).  
**State:** Fixed / Done after verify.

## Pre-U2/U3-continuity checklist

```bash
python scripts/check_u1_continuity_status.py
python scripts/check_u2_u3_continuity_ready.py
```

## Record location

| Artifact | Path |
|----------|------|
| This triage | `docs/s10/s9-u1-continuity-bug-triage.md` |
| Bug register JSON | `docs/s10/s9-u1-continuity-bugs.json` |
| Experiment log | `docs/experiment-log.md` |
