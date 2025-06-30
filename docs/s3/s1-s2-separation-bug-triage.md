# S3 — Triage bugs from S1–S2 separation work

**YouTrack:** AVL-14  
**Sprint:** S3 - ASR Diarization (23 Sep–4 Oct 2024)  
**Date recorded:** 2024-09-23 (S3 sprint-start card date; **no spent hours** in `docs/closeout/AI-Video-Report.csv`)  
**Owner:** Emil Karachun (`emil-leo-studio`) — evidence owner; ticket absent from timesheet export  
**Status:** Complete — blockers fixed; remaining items deferred or filed as Bugs

## Purpose

Review open defects from separation experiments (exports, scripts, naming, A/B review path). Fix blockers or defer with note. Create **Bug** issues for concrete failures.

## Triage summary

| ID | Area | Severity | Action |
|----|------|----------|--------|
| BUG-SEP-01 | A/B concat demuxer fragile on Windows path quoting | Blocker | **Fixed** in `separation_orchestrate.py` (filter_complex concat) |
| BUG-SEP-02 | FFmpeg not found when PATH stale after Winget install | Blocker | **Fixed** — Winget Gyan.FFmpeg fallback in orchestrate + S2 recon |
| BUG-SEP-03 | S2 recon hid FFmpeg stderr (`DEVNULL`) | Medium | **Fixed** — print stderr on failure |
| BUG-SEP-04 | No dependency pin file for Demucs/UVR tooling | Medium | **Fixed** — `requirements-separation.txt` |
| BUG-SEP-05 | No path sanity check for Separation pack exports | Medium | **Fixed** — `scripts/check_separation_paths.py` |
| BUG-SEP-06 | Mono WAV clips cannot drive centre-channel tests | Low | **Deferred** — by design; S2 uses stereo from MP4 (documented AVL-9) |
| BUG-SEP-07 | Proxy dual-mono → centre-sub empty bed | N/A (finding) | **Not a code bug** — retained as negative finding (AVL-9/10) |
| BUG-SEP-08 | Large media gitignored; vault sync not automated | Low | **Deferred** — paths indexed in AVL-13; vault process outside repo |

## Fixes landed (this card)

1. `scripts/separation_orchestrate.py` — Windows-safe A/B concat; FFmpeg discovery fallback  
2. `scripts/run_s2_recon_ffmpeg.py` — FFmpeg discovery + stderr on error  
3. `scripts/check_separation_paths.py` — required/optional path check  
4. `requirements-separation.txt` — demucs / audio-separator / torch  

Verified: `python scripts/check_separation_paths.py` → REQUIRED missing: none; A/B concat smoke test OK.

## YouTrack Bug issues to create (Type = Bug)

Paste each as a new issue in project **AVL**, link to sprint **S3**, relate to **AVL-14**.

### Bug 1 — Title
`[SEP] A/B concat demuxer path quoting fails on Windows`

**Description:**  
`separation_orchestrate.concat_ab` used ffmpeg concat demuxer with quoted absolute paths; fragile on Windows.  
**Fix:** switched to `filter_complex` concat (AVL-14).  
**State:** Fixed / Done after verify.

### Bug 2 — Title
`[SEP] ffmpeg not on PATH after Winget install breaks orchestration`

**Description:**  
Fresh shells sometimes lack ffmpeg even when Gyan.FFmpeg is installed via Winget.  
**Fix:** discover `AppData/.../Gyan.FFmpeg*/bin/ffmpeg.exe` fallback (AVL-14).  
**State:** Fixed / Done after verify.

### Bug 3 — Title
`[SEP] Mono clip WAVs insufficient for centre-channel reconstruction`

**Description:**  
S1 mono WAVs cannot express L/R mid-side. S2 correctly re-extracts stereo from MP4.  
**Resolution:** Deferred as design constraint; document only.  
**State:** Open → Won’t fix / Deferred (or Done with defer note).

## Deferred (explicit)

| Item | Note |
|------|------|
| Auto-upload gitignored exports to vault | Ops process; not blocking S3 ASR |
| Re-run full Demucs/UVR on Leo master | Blocked until real master available |

## Record location

| Artifact | Path |
|----------|------|
| This triage | `docs/s3/s1-s2-separation-bug-triage.md` |
| Experiment log | `docs/experiment-log.md` |
