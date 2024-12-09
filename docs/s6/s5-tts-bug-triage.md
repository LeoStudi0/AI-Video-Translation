# S6 — Triage bugs from S5 TTS work

**YouTrack:** AVL-33  
**Sprint:** S6 - Adaptive Timing (9–20 Dec 2024)  
**Date recorded:** 2024-12-09  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — blockers fixed before adaptive timing; Bugs listed for YouTrack

## Purpose

Review open defects from TTS generation, voice mapping, and duration logging. Fix blockers before adaptive timing. Create **Bug** issues for concrete failures.

## Triage summary

| ID | Area | Severity | Action |
|----|------|----------|--------|
| BUG-TTS-01 | `timing_windows.json` `overflow_flag` stayed `false` after AVL-32 measure | Blocker | **Fixed** — measure script syncs flags + rates; measured copy under `corpus/tts/` |
| BUG-TTS-02 | `resolve_voice.py` rejected `speaker_00` (case-sensitive) | Medium | **Fixed** — normalize `SPEAKER_xx` |
| BUG-TTS-03 | `generate_tts_clips.py` ignored gitignored `.env` for `OPENAI_API_KEY` | Medium | **Fixed** — `scripts/env_loader.py` + load before synth |
| BUG-TTS-04 | No pre-adaptive readiness check (clips/voice/overflow) | Blocker | **Fixed** — `scripts/check_adaptive_ready.py` |
| BUG-TTS-05 | Windows console Unicode dashes crashed/garbled gate prints | Low | **Fixed** — ASCII messages in `check_tts_gate.py` |
| BUG-TTS-06 | OpenAI `tts-1-hd` path blocked (no paid key) | Process | **Deferred** — edge-tts substitute remains; re-run when key present |
| BUG-TTS-07 | 256 Leo placeholder clip rows could be mistaken for adaptive input | Medium | **Mitigated** — adaptive check excludes `placeholder_leo_master` |

## Fixes landed

1. `scripts/measure_timing_overflow.py` — write `overflow_flag`, `clip_duration_ms`, `required_playback_rate` back to timing windows + `timing_windows_measured_*.json`  
2. `scripts/resolve_voice.py` — case-insensitive speaker id normalize  
3. `scripts/env_loader.py` + `generate_tts_clips.py` — load `.env`  
4. `scripts/check_adaptive_ready.py` — S6 entry gate  
5. `scripts/check_tts_gate.py` — ASCII-safe status lines  

Verified:

```text
python scripts/measure_timing_overflow.py   # syncs overflow flags
python scripts/resolve_voice.py --speaker speaker_00
python scripts/check_adaptive_ready.py      # OK - ready for S6 adaptive timing
```

## YouTrack Bug issues to create (Type = Bug)

Link to sprint **S6 - Adaptive Timing**, relate to **AVL-33**.

### Bug 1 — Title
`[TTS] timing_windows overflow_flag not synced after duration logging`

**Description:** AVL-32 logged overflow set, but v4 windows still had `overflow_flag=false` for BLK_0007/0008 — adaptive timing would miss overflows if reading windows only.  
**Fix:** measure script sync (AVL-33).  
**State:** Fixed / Done after verify.

### Bug 2 — Title
`[TTS] Voice resolver case-sensitive speaker ids`

**Description:** `speaker_00` failed lookup; only `SPEAKER_00` worked.  
**Fix:** normalize in `resolve_voice.py` (AVL-33).  
**State:** Fixed / Done after verify.

### Bug 3 — Title
`[TTS] .env OPENAI_API_KEY not loaded by clip generator`

**Description:** Key in gitignored `.env` never reached `os.environ`, forcing edge-tts even when key present.  
**Fix:** `env_loader.py` (AVL-33).  
**State:** Fixed / Done after verify.

### Bug 4 — Title
`[TTS] No adaptive-readiness gate before S6 rate work`

**Description:** Could start adaptive timing without verifying clips exist, voice map, or overflow sync.  
**Fix:** `check_adaptive_ready.py` (AVL-33).  
**State:** Fixed / Done after verify.

## Pre-adaptive checklist

```bash
python scripts/check_corpus_paths.py
python scripts/check_tts_gate.py
python scripts/check_adaptive_ready.py
```

## Record location

| Artifact | Path |
|----------|------|
| This triage | `docs/s6/s5-tts-bug-triage.md` |
