# S4 — Corpus iteration plan (versions 1–4)

**YouTrack:** AVL-19  
**Sprint:** S3 close → S4 Corpus Gate prep (plan dated within S3; folders for S4)  
**Date recorded:** 2024-10-03  
**Owner:** Marie-Philippe Poulin Samson (`marie-philippe-leo-studio`) — Linguistic Review  
**Status:** Complete — iteration purposes defined; `corpus/` tree aligned for S4

## Purpose

Document planned transcript iteration purposes:

1. **raw ASR**
2. **language correction**
3. **speaker/split correction**
4. **timing/boundary correction**

Align folder structure for the S4 corpus gate. TTS must not start from raw ASR (see AVL-17).

## Iteration versions

| Version | Folder | Purpose | Primary inputs | Exit criteria |
|---------|--------|---------|----------------|---------------|
| **v1** | `corpus/v1_raw_asr/` | Immutable capture of automation output | AVL-15/16 ASR JSON → SRT via AVL-18 | Raw archived with model/settings; no silent edits |
| **v2** | `corpus/v2_language_correction/` | Fix wording (joual, CE, RS, HA, OR) | v1 + taxonomy tags (AVL-17) | FR text linguistically acceptable; glossary notes filed |
| **v3** | `corpus/v3_speaker_split_correction/` | Fix speaker IDs, merges, splits (EC-SP, EC-OV) | v2 + picture/audio | Speaker table consistent; no unlabeled dialogue blocks |
| **v4** | `corpus/v4_timing_boundary_correction/` | Fix start/end / block cuts (EC-TD) | v3 + drift CSV/XLSX (AVL-18) | Drift flags cleared or deferred with note; ready for S4 gate |

**Promotion rule:** Only copy forward; never overwrite prior version folders. Record `promoted_from` + date in each version’s `manifest.json`.

## S4 folder alignment

```text
corpus/
  README.md                 # how to use iterations
  manifest.json             # pointer: current_version, history
  v1_raw_asr/
    README.md
    manifest.json           # model/settings, source hash
    fr.srt                  # normalized SRT (when populated)
    segments.json           # canonical segment table
  v2_language_correction/
    README.md
    manifest.json
    fr.srt
    segments.json
    review_notes.md         # optional linguistic notes
  v3_speaker_split_correction/
    README.md
    manifest.json
    fr.srt
    segments.json
    speaker_table.json      # block_id → speaker
  v4_timing_boundary_correction/
    README.md
    manifest.json
    fr.srt
    segments.json
    drift_review.csv        # optional export from AVL-18 tools
```

Large media stays gitignored via `*.wav` / `*.mp4` rules; **SRT/JSON/MD** under `corpus/` are versioned.

## Workflow (S4)

1. **Seed v1** from AVL-15 (or later approved automation) using `export_asr_review.py asr-to-srt` / `normalize`.
2. **Language pass → v2** (Marie-Philippe): fix EC-JV/CE/RS/HA/OR; keep IDs stable where possible.
3. **Speaker/split pass → v3** (Emil + Marie-Philippe): resolve EC-SP/OV; update `speaker_table.json`.
4. **Timing pass → v4** (Emil + review): `export_asr_review.py drift` against picture; clear warn/fail flags.
5. **S4 gate:** set `corpus/manifest.json` → `current_version: "v4_timing_boundary_correction"` only after checklist pass.

## Version manifest fields (minimum)

```json
{
  "version": "v1_raw_asr",
  "promoted_from": null,
  "date_recorded": "2024-10-21",
  "purpose": "raw ASR",
  "source_media": "assets/source/...",
  "source_sha256": "...",
  "asr_model_or_tool": "...",
  "segment_count": 0,
  "notes": ""
}
```

## Link to earlier S3 work

| Ticket | Role for this plan |
|--------|-------------------|
| AVL-15 | Seeds **v1** raw ASR |
| AVL-16 | Model-choice evidence (do not silent-swap without note) |
| AVL-17 | Error tags used in **v2–v4** review |
| AVL-18 | Drift CSV/XLSX for **v4** |

## Artifacts

| Artifact | Path |
|----------|------|
| This plan | `docs/s4/corpus-iteration-plan.md` |
| Corpus tree | `corpus/` |
