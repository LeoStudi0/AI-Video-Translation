# S3 — ASR/SRT parse, drift, and review export scripts

**YouTrack:** AVL-18  
**Sprint:** S3 - ASR Diarization (23 Sep–4 Oct 2024)  
**Date recorded:** 2024-10-02  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — scripts + smoke-test exports ready for S4 corpus gate

## Purpose

Implement Python scripts to parse ASR/SRT, normalize IDs/time formats, compute start/end drift, and export review tables (CSV/XLSX). Prepare for S4 corpus gate.

## Scripts

| Path | Role |
|------|------|
| `scripts/asr_srt_tools.py` | Library: parse ASR JSON / SRT, `BLK_0001` IDs, SRT timecodes, align, drift |
| `scripts/export_asr_review.py` | CLI: `asr-to-srt`, `normalize`, `drift`, `make-shifted-demo` |

Deps: stdlib + `openpyxl` (already available; listed in `requirements-asr.txt`).

## Normalization rules

| Field | Canonical form |
|-------|----------------|
| Block ID | `BLK_0001` (from numeric ASR/`SRT` index) |
| Time (seconds) | float seconds, 3 decimal places |
| Time (SRT) | `HH:MM:SS,mmm` |
| Speaker | optional `[SPEAKER_XX]` prefix in SRT body |

## Drift review columns (CSV/XLSX)

`block_id`, ref/hyp times (s + SRT), texts, speakers, `start_drift_ms`, `end_drift_ms`, `duration_drift_ms`, `drift_flag` (`ok` / `warn` ≥200 ms / `fail` ≥500 ms / `review`), `alignment_status`.

## Smoke test (proxy primary ASR)

```text
python scripts/export_asr_review.py asr-to-srt --asr assets/s3/asr/whisper_local_diarize/primary_pass_v1/segments.json --out assets/s3/asr/review/primary_pass_v1.srt
python scripts/export_asr_review.py make-shifted-demo --ref assets/s3/asr/review/primary_pass_v1.srt --out assets/s3/asr/review/primary_pass_v1_shifted.srt --shift-ms 350
python scripts/export_asr_review.py drift --ref assets/s3/asr/review/primary_pass_v1.srt --hyp assets/s3/asr/review/primary_pass_v1_shifted.srt --out-dir assets/s3/asr/review/drift_demo
```

Shifted demo result: **6 paired** cues @ **350 ms** abs drift → `warn`; **1 ref_only** (dropped last cue).

Roundtrip ASR JSON ↔ exported SRT: expect ~0 ms drift when comparing the same primary segments.

## S4 corpus gate prep

1. Export approved human FR SRT as `--ref`  
2. Export automation (AVL-15/16 or later) as `--hyp`  
3. Open `drift_review.xlsx` for linguistic/timing review  
4. Feed corrected rows into corpus pack (S4) — do not TTS from raw ASR (AVL-17)

## Artifacts

| Artifact | Path |
|----------|------|
| This note | `docs/s3/asr-srt-parse-drift-exports.md` |
| Sample CSV/XLSX | `docs/s3/asr/review_exports/drift_review_demo.csv` / `.xlsx` |
| Local review tree | `assets/s3/asr/review/` (gitignored under `assets/`) |
