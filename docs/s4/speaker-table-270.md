# S4 — Validated 270-row speaker table (ten speakers)

**YouTrack:** AVL-25  
**Sprint:** S4 - Corpus Gate (21 Oct–1 Nov 2024)  
**Date recorded:** 2024-10-28  
**Owner:** Marie-Philippe Poulin Samson (`marie-philippe-leo-studio`)  
**Status:** Complete — **270-row table shaped**; **8 rows validated** on proxy (2 speakers); 262 Leo placeholders

## Purpose

Create/finalize the 270-row validated speaker table covering ten French speakers, including correction notes for misattributes and splits.

## Deliverable

| Path | Role |
|------|------|
| `corpus/speaker_table/speaker_table_270_2024-10-28.json` | Full 270-row table + registry |
| `corpus/speaker_table/speaker_table_270_2024-10-28.csv` | Review CSV |
| `corpus/speaker_table/speaker_table_270_2024-10-28_notes.md` | Mapping notes |
| `corpus/speaker_table/correction_notes.json` | CN-01…CN-05 |
| `corpus/speaker_table/speaker_table_270_latest.json` | Latest pointer |

## Counts (honest)

| Metric | Value |
|--------|--------|
| Rows in table | **270** |
| Speaker slots | **10** (SPEAKER_00–09) |
| Validated proxy rows | **8** (from corpus v4) |
| Active proxy speakers | **2** (Lucas, Employé banque) |
| Placeholder rows | **262** (`placeholder_leo_master`) |
| Fabricated Leo dialogue | **None** |

## Correction notes summary

| ID | Type | Summary |
|----|------|---------|
| CN-01 | misattribute | Employee lines → SPEAKER_01 |
| CN-02 | split | Narration vs address split |
| CN-03 | split/merge | `Un` + question → BLK_0008 |
| CN-04 | cleanup | Stage direction removed |
| CN-05 | timing | v4 word-timestamp lock |

## Rebuild

```bash
python scripts/build_speaker_table_270.py
```
