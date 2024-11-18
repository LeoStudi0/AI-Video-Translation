# S5 — Triage bugs from S4 corpus work

**YouTrack:** AVL-27  
**Sprint:** S5 - TTS Linguistic (18–29 Nov 2024)  
**Date recorded:** 2024-11-18  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — blockers fixed before translation/TTS; Bugs listed for YouTrack

## Purpose

Review open defects from corpus/SRT/speaker-table tooling. Fix blockers before translation/TTS. Create **Bug** issues for concrete failures.

## Triage summary

| ID | Area | Severity | Action |
|----|------|----------|--------|
| BUG-CORP-01 | FR SRT v2 lost `block_id` (cue index only) → drift/TTS join broken | Blocker | **Fixed** — emit `[SPEAKER\|BLK]` tags; parser extracts `block_id` |
| BUG-CORP-02 | `Segment` had no `block_id` for multi-cue blocks | Medium | **Fixed** — `block_id` field on Segment |
| BUG-CORP-03 | No corpus-pack path check for S5 TTS entry | Medium | **Fixed** — `scripts/check_corpus_paths.py` |
| BUG-CORP-04 | No automated TTS gate enforcement | Blocker | **Fixed** — `scripts/check_tts_gate.py` (pack lock + validated rows only) |
| BUG-CORP-05 | `check_asr_paths.py` stale vs S4 artifacts | Low | **Deferred** — superseded by `check_corpus_paths.py` for S5 |
| BUG-CORP-06 | 262 speaker-table placeholders could be mistaken for TTS cast | Medium | **Mitigated** — gate script excludes `placeholder_leo_master` |
| BUG-CORP-07 | Proxy ≠ 270 Leo blocks / 10 active speakers | Gate risk | **Deferred** — pack already scoped proxy (AVL-26) |

## Fixes landed

1. `scripts/asr_srt_tools.py` — SRT tag parse/emit; `Segment.block_id`  
2. `scripts/build_fr_srt_v1_v2.py` — rebuild dated FR SRT with block tags  
3. `scripts/check_corpus_paths.py` — required corpus/SRT/speaker/gate files  
4. `scripts/check_tts_gate.py` — fail closed if pack/lock/validated rows invalid  

Verified: `check_corpus_paths` → REQUIRED missing: none; `check_tts_gate` → OK for `corpus_pack_proxy_2024-10-30`.

## YouTrack Bug issues to create (Type = Bug)

Link to sprint **S5 - TTS Linguistic**, relate to **AVL-27**.

### Bug 1 — Title
`[CORP] FR SRT v2 cues not joinable to corpus block_id`

**Description:** Cue numbers alone normalized to BLK_0001… colliding / wrong joins for TTS.  
**Fix:** `[SPEAKER_xx|BLK_yyyy]` tags + parser (AVL-27).  
**State:** Fixed / Done after verify.

### Bug 2 — Title
`[CORP] No pre-TTS gate check for approved corpus pack`

**Description:** S5 could start TTS without verifying AVL-26 lock.  
**Fix:** `scripts/check_tts_gate.py` (AVL-27).  
**State:** Fixed / Done after verify.

### Bug 3 — Title
`[CORP] Speaker-table placeholders must never map TTS voices`

**Description:** Rows 9–270 are Leo placeholders.  
**Mitigation:** gate filters `validated_proxy` only; document in lock.  
**State:** Fixed / Done after verify (process + script).

## Pre-TTS checklist

```bash
python scripts/check_corpus_paths.py
python scripts/check_tts_gate.py
```

## Record location

| Artifact | Path |
|----------|------|
| This triage | `docs/s5/s4-corpus-bug-triage.md` |
