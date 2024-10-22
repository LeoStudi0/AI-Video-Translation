# S4 — Transcript iteration 2 (language correction)

**YouTrack:** AVL-21  
**Sprint:** S4 - Corpus Gate (21 Oct–1 Nov 2024)  
**Date recorded:** 2024-10-22  
**Owner:** Marie-Philippe Poulin Samson (`marie-philippe-leo-studio`)  
**Status:** Complete — `corpus/v2_language_correction/` versioned

## Purpose

Correct Québécois wording, contractions, punctuation, and obvious omissions from raw ASR. Produce versioned transcript iteration 2.

## What was done

1. **Seeded v1** (immutable) from AVL-15 `primary_pass_v1` into `corpus/v1_raw_asr/` (required promote-from).
2. **Language pass → v2** with stable `BLK_*` IDs and unchanged timings/speakers.
3. Logged changes against AVL-17 classes (EC-CE, EC-OR).

## Key corrections

- `Luca` → `Lucas`
- `habituelles` → `habituels`
- French numeral spacing (`1 050`, `1 000`)
- `aux banquiers` → `au banquier`

## Artifacts

| Path | Role |
|------|------|
| `corpus/v2_language_correction/fr.srt` | Corrected FR SRT |
| `corpus/v2_language_correction/segments.json` | Canonical table |
| `corpus/v2_language_correction/language_corrections.json` | Change log |
| `corpus/v2_language_correction/review_notes.md` | Linguistic notes |
| `scripts/build_corpus_v2_language.py` | Reproducible rebuild |

## Next

AVL speaker/split pass → `corpus/v3_speaker_split_correction/` (timings still deferred to v4).
