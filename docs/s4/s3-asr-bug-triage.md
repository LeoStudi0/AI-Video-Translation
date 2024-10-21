# S4 — Triage bugs from S3 ASR / diarization work

**YouTrack:** AVL-20  
**Sprint:** S4 - Corpus Gate (21 Oct–1 Nov 2024)  
**Date recorded:** 2024-10-21  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — blockers fixed; remaining items deferred or filed as Bugs before corpus freeze

## Purpose

Review open defects from ASR/diarization scripts and exports. Fix blockers or defer with note. Create **Bug** issues for concrete failures before corpus freeze.

## Triage summary

| ID | Area | Severity | Action |
|----|------|----------|--------|
| BUG-ASR-01 | Drift CSV opened in Excel mangled French (no BOM) | Blocker for review | **Fixed** — `utf-8-sig` in `export_asr_review.write_csv` |
| BUG-ASR-02 | `parse_asr_json` rejected AVL-15 `primary_pass_summary.json` (`segment_preview`) | Medium | **Fixed** — accept `segment_preview` fallback |
| BUG-ASR-03 | Inverted start/end times produced negative durations / bad drift | Medium | **Fixed** — swap when `end < start` |
| BUG-ASR-04 | Duplicate normalized IDs silently collapsed in `align_by_id` | Medium | **Fixed** — uniquify colliding IDs |
| BUG-ASR-05 | `Path.with_suffix(".normalized.json")` awkward beside `.srt` | Low | **Fixed** — `with_name(stem + ".normalized.json")` |
| BUG-ASR-06 | No path sanity check before corpus freeze | Medium | **Fixed** — `scripts/check_asr_paths.py` |
| BUG-ASR-07 | VTT input not supported | Low | **Deferred** — convert to SRT first (documented) |
| BUG-ASR-08 | OpenAI `gpt-4o-transcribe-diarize` path blocked (no paid key) | N/A (process) | **Deferred** — free local substitute remains primary (AVL-15) |
| BUG-ASR-09 | AVL-16 comparison summary (`clips[]`) not drift-comparable as one file | Low | **Deferred** — use per-clip JSON under assets archive |
| BUG-ASR-10 | Proxy ≠ Leo Québécois master; v1 corpus not seeded yet | Gate risk | **Deferred** — seed `corpus/v1_raw_asr` in later S4 cards |

## Fixes landed (this card)

1. `scripts/asr_srt_tools.py` — preview fallback, inverted times, unique IDs, dead code removed  
2. `scripts/export_asr_review.py` — Excel-safe CSV BOM; normalized JSON naming  
3. `scripts/check_asr_paths.py` — required/optional ASR + corpus path check  

Verified: `python scripts/check_asr_paths.py` → REQUIRED missing: none; summary JSON parse + self-drift OK.

## YouTrack Bug issues to create (Type = Bug)

Paste each as a new issue in project **AVL**, link to sprint **S4 - Corpus Gate**, relate to **AVL-20**.

### Bug 1 — Title
`[ASR] Drift CSV UTF-8 without BOM breaks French in Excel`

**Description:** Review CSV from `export_asr_review.py drift` opened garbled in Excel (Windows).  
**Fix:** write with `utf-8-sig` (AVL-20).  
**State:** Fixed / Done after verify.

### Bug 2 — Title
`[ASR] primary_pass_summary.json not parseable (segment_preview only)`

**Description:** Docs summary uses `segment_preview`; parser required `segments`.  
**Fix:** accept `segment_preview` fallback (AVL-20).  
**State:** Fixed / Done after verify.

### Bug 3 — Title
`[ASR] Inverted cue times break drift math`

**Description:** If ASR/SRT has `end < start`, durations/drift go wrong.  
**Fix:** swap endpoints on ingest (AVL-20).  
**State:** Fixed / Done after verify.

### Bug 4 — Title
`[ASR] VTT not supported in export_asr_review`

**Description:** `.vtt` inputs exit with convert-to-SRT message.  
**Resolution:** Deferred until needed; use SRT for S4.  
**State:** Open → Deferred / Won’t fix for S4 freeze.

## Deferred (explicit, before corpus freeze)

| Item | Note |
|------|------|
| Seed `corpus/v1_raw_asr` from AVL-15 | Next S4 corpus cards |
| Paid OpenAI primary re-run | Blocked on billing; local substitute stands |
| True Québécois / 254-seg archive | Needs Leo master |

## Record location

| Artifact | Path |
|----------|------|
| This triage | `docs/s4/s3-asr-bug-triage.md` |
| Experiment log | `docs/experiment-log.md` |
