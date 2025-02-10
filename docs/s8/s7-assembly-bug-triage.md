# S8 — Triage bugs from S7 assembly work

**YouTrack:** AVL-45  
**Sprint:** S8 - Evidence Pack (10–21 Feb 2025)  
**Date recorded:** 2025-02-10  
**Owner:** Emmanuel Campeau (`emmanuel-leo-studio`)  
**Status:** Complete — blockers fixed before evidence freeze; Bugs listed for YouTrack  
**Inputs:** AVL-40 assembly, AVL-41 system QC, AVL-44 lineage package

## Purpose

Review open defects from alternate-track assembly and system QC. Fix blockers before evidence freeze. Create **Bug** issues for concrete failures.

## Triage summary

| ID | Area | Severity | Action |
|----|------|----------|--------|
| BUG-ASM-01 | Archive package pointed at missing `voice_map_latest.json` | Blocker | **Fixed** — `speaker_voice_map_latest.json` + `voice_lookup_latest.json`; package check asserts |
| BUG-ASM-02 | Assembly `placed` rows lacked speaker / residual / compression lineage | Blocker | **Fixed** — enrich from adaptive plan; evidence gate requires fields |
| BUG-ASM-03 | Dual-audio mux used `-shortest` + EN canvas = picture only | Blocker | **Fixed** — EN canvas ≥ max fitted end; mux uses `-t` picture (not `-shortest`) |
| BUG-ASM-04 | No fail-closed evidence gate for hard QC / broken package pointers | Blocker | **Fixed** — `scripts/check_evidence_ready.py` |
| BUG-ASM-05 | Abrupt hard joins on ~0 ms picture gaps (QC×2) | Medium | **Deferred** — polish crossfade; logged, does not block freeze |
| BUG-ASM-06 | Overflow spill past window (BLK_0007/0008 class) | Accepted | **Retained** — no silent truncation; U3 partial |
| BUG-ASM-07 | Residual French under EN windows (QC×8) | Architectural | **Not a defect** — AVL-12 alternate track; U1 Open |

## Fixes landed

1. `scripts/assemble_alternate_track.py` — placed lineage enrichment; EN canvas for fitted spill; mux policy without `-shortest`  
2. `scripts/archive_assembly_lineage_qc.py` — correct voice map/lookup pointers; richer block lineage CSV  
3. `scripts/check_assembly_package.py` — verify upstream voice artifacts  
4. `scripts/check_evidence_ready.py` — S8 entry gate before evidence freeze  
5. Rebuilt assembly report + lineage package; gates pass  

Verified:

```text
python scripts/assemble_alternate_track.py
python scripts/archive_assembly_lineage_qc.py
python scripts/check_assembly_package.py
python scripts/check_evidence_ready.py
```

## YouTrack Bug issues to create (Type = Bug)

Link to sprint **S8 - Evidence Pack**, relate to **AVL-45**.

### Bug 1 — Title
`[ASM] Assembly package voice_map path pointed to missing file`

**Description:** `assembly_lineage_qc_package` upstream `voice_map` used `corpus/tts/voice_map_latest.json` (does not exist). Real artifact is `speaker_voice_map_latest.json`. Evidence freeze path checks would fail or silently skip.  
**Fix:** archive script + package check (AVL-45).  
**State:** Fixed / Done after verify.

### Bug 2 — Title
`[ASM] Assembly placed rows missing speaker/residual lineage fields`

**Description:** Alternate-track report only stored delay/rate/path; speaker_id, residuals, compression flags lived only in adaptive rates — package lineage incomplete for freeze.  
**Fix:** enrich `placed[]` from adaptive plan; `check_evidence_ready.py` requires fields (AVL-45).  
**State:** Fixed / Done after verify.

### Bug 3 — Title
`[ASM] Dual-audio mux -shortest + picture-length EN canvas risked program-end truncation`

**Description:** EN silence base matched picture duration and mux used `-shortest`, which could clip overflow spill past program end — conflicting with no-silent-truncation policy.  
**Fix:** EN canvas ≥ max fitted end; mux `-t` picture duration; `mux_policy.shortest_flag=false` (AVL-45).  
**State:** Fixed / Done after verify.

### Bug 4 — Title
`[ASM] No evidence-pack readiness gate for hard QC failures`

**Description:** System QC always exited 0; freeze could proceed with wrong voice / collision / gain-jump findings or broken package pointers.  
**Fix:** `check_evidence_ready.py` fail-closed (AVL-45).  
**State:** Fixed / Done after verify.

### Bug 5 — Title
`[ASM] Abrupt hard joins on near-zero picture gaps (no crossfade)`

**Description:** AVL-41 logged 2 abrupt_crossfade findings where picture gaps were ~0 ms. Deliverable still hard-cuts.  
**Fix:** Deferred polish (optional short crossfade). Does **not** block evidence freeze.  
**State:** Open / Deferred.

### Bug 6 — Title
`[ASM] Overflow residual spill past FR window retained (BLK_0007/0008)`

**Description:** Accepted overflow path places ≤1.25× without silent truncation; fitted end may spill past window (QC spill findings).  
**Fix:** None required for freeze — retain flags (U3 partial).  
**State:** Accepted / Won't fix as silent truncate.

## Pre-evidence-freeze checklist

```bash
python scripts/check_assembly_ready.py
python scripts/check_assembly_package.py
python scripts/check_evidence_ready.py
```

## Record location

| Artifact | Path |
|----------|------|
| This triage | `docs/s8/s7-assembly-bug-triage.md` |
| Bug register JSON | `docs/s8/s7-assembly-bugs.json` |
| Experiment log | `docs/experiment-log.md` |
