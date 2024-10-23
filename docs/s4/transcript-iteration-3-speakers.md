# S4 — Transcript iteration 3 (speaker reassignment and splits)

**YouTrack:** AVL-22  
**Sprint:** S4 - Corpus Gate (21 Oct–1 Nov 2024)  
**Date recorded:** 2024-10-23  
**Owner:** Marie-Philippe Poulin Samson (`marie-philippe-leo-studio`)  
**Status:** Complete — `corpus/v3_speaker_split_correction/` versioned (proxy: 2/10 speakers)

## Purpose

Correct speaker identity across ten speakers; manually split merged segments. Update speaker mapping notes for the validated table.

## Proxy honesty

| Card target | This pass |
|-------------|-----------|
| ~10 speakers (Leo doc) | **2 active** (Lucas + bank employee) |
| SPEAKER_02–09 | Reserved / unassigned until Leo master |

## What changed (v2 → v3)

| New block | Speaker | Action |
|-----------|---------|--------|
| BLK_0001–0004 | SPEAKER_00 (Lucas) | Keep / label |
| BLK_0005 | SPEAKER_00 | Split Lucas address; drop stage direction |
| BLK_0006 | SPEAKER_00 | Narration bridge `Il vérifie sur son ordinateur.` |
| BLK_0007 | SPEAKER_01 (Employé) | Split from merged bank dialogue |
| BLK_0008 | SPEAKER_00 | Merge `Un` + `virement ? De qui ?` |

Segment count: **7 → 8**.

## Artifacts

| Path | Role |
|------|------|
| `corpus/v3_speaker_split_correction/fr.srt` | Speaker-tagged SRT |
| `corpus/v3_speaker_split_correction/segments.json` | Canonical blocks |
| `corpus/v3_speaker_split_correction/speaker_table.json` | Validated mapping (10 slots) |
| `corpus/v3_speaker_split_correction/speaker_mapping_notes.md` | Review notes |
| `corpus/v3_speaker_split_correction/split_reassign_log.json` | Split ops log |
| `scripts/build_corpus_v3_speakers.py` | Reproducible rebuild |

## Next

Timing/boundary refinement → **v4** (AVL drift tools); do not freeze corpus until v4 gate.
