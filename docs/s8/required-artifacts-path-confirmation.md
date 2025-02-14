# S8 — Required project artifacts path confirmation

**YouTrack:** AVL-49  
**Sprint:** S8 - Evidence Pack (10–21 Feb 2025)  
**Date recorded:** 2025-02-14  
**Owner:** Emmanuel Campeau (`emmanuel-leo-studio`) — A/V / vault paths  
**Status:** Complete — required artifacts confirmed stored with clear paths  
**Machine index:** `corpus/evidence/required_artifacts_confirmation_2025-02-14.json`  
**Rebuild:** `python scripts/confirm_required_artifacts.py`

## Purpose

Verify required **media**, **logs**, **SRT / speaker table**, **TTS blocks**, **overflow log**, and **assembly package** are stored with **clear repo-relative paths** and registered in the evidence index.

## Gate result

| Metric | Value |
|--------|-------|
| Required items | **27** |
| Confirmed | **27** |
| Missing | **0** |
| All paths clear | **Yes** |
| Confirmation ID | `required_artifacts_confirmation_2025-02-14` |

Media may be **gitignored**; paths remain the evidence locations (workstation / vault). Presence verified on the scan host.

---

## 1. Media

| ID | Item | Status | Clear path |
|----|------|--------|------------|
| MED-01 | Source proxy video | Confirmed | `assets/source/proxy_fr_youtube_short_story.mp4` |
| MED-02 | Separation clip set C1–C4 | Confirmed | `assets/s1/clips/` |
| MED-03 | Demucs / UVR sample roots | Confirmed | `assets/s1/demucs/htdemucs/` (+ `assets/s1/uvr_mdx/`) |
| MED-04 | S2 recon / A/B samples | Confirmed | `assets/s2/recon/` (+ `assets/s2/avl10_ab/`) |
| MED-05 | TTS block audio (proxy set) | Confirmed | `assets/s5/tts/clips_v1_2024-11-22/` |
| MED-06 | Alternate-track assembly media | Confirmed | `assets/s7/assembly/alternate_track_2025-01-14/` |

---

## 2. Logs

| ID | Item | Status | Clear path |
|----|------|--------|------------|
| LOG-01 | Experiment log | Confirmed | `docs/experiment-log.md` |
| LOG-02 | Separation iteration log | Confirmed | `docs/s2/separation-iteration-log.json` |
| LOG-03 | System QC findings | Confirmed | `corpus/assembly/system_qc_2025-01-15.json` (+ findings CSV) |
| LOG-04 | Gitea commit / artifact index | Confirmed | `corpus/evidence/gitea_commit_artifact_index_latest.json` |

---

## 3. SRT / speaker table

| ID | Item | Status | Clear path |
|----|------|--------|------------|
| SRT-01 | FR SRT v2 (selected) | Confirmed | `corpus/srt/fr_v2_2024-10-25.srt` |
| SRT-02 | EN SRT v1 | Confirmed | `corpus/srt/en_v1_2024-11-19.srt` |
| SRT-03 | SRT index | Confirmed | `corpus/srt/index.json` |
| SRT-04 | Speaker table 270 | Confirmed | `corpus/speaker_table/speaker_table_270_2024-10-28.json` |
| SRT-05 | Speaker correction notes | Confirmed | `corpus/speaker_table/correction_notes.json` |

---

## 4. TTS blocks

| ID | Item | Status | Clear path |
|----|------|--------|------------|
| TTS-01 | TTS clips lineage 264 | Confirmed | `corpus/tts/clips_lineage_264_latest.json` |
| TTS-02 | TTS clips index | Confirmed | `corpus/tts/clips_index_latest.json` |
| TTS-03 | Speaker voice map | Confirmed | `corpus/tts/speaker_voice_map_latest.json` |
| TTS-04 | Adaptive rates plan | Confirmed | `corpus/tts/adaptive_rates_latest.json` |

---

## 5. Overflow log

| ID | Item | Status | Clear path |
|----|------|--------|------------|
| OVF-01 | Block rate log 264 (251/13) | Confirmed | `corpus/tts/block_rate_log_264_latest.json` |
| OVF-02 | Accepted overflow 13 | Confirmed | `corpus/tts/accepted_overflow_13_latest.json` |
| OVF-03 | Initial overflow set | Confirmed | `corpus/tts/initial_overflow_set_latest.json` |
| OVF-04 | Timing compression rule | Confirmed | `corpus/tts/TIMING_COMPRESSION_RULE.md` |

---

## 6. Assembly package

| ID | Item | Status | Clear path |
|----|------|--------|------------|
| ASM-01 | Alternate-track assembly report | Confirmed | `corpus/assembly/alternate_track_assembly_2025-01-14.json` |
| ASM-02 | Assembly lineage QC package | Confirmed | `corpus/assembly/assembly_lineage_qc_package_2025-01-20.json` |
| ASM-03 | Block lineage CSV | Confirmed | `corpus/assembly/block_lineage_2025-01-20.csv` |
| ASM-04 | Dual-audio deliverable MP4 | Confirmed | `assets/s7/assembly/alternate_track_2025-01-14/proxy_en_alternate_over_fr_2025-01-14.mp4` |

---

## Category summary

| Category | Confirmed | Missing |
|----------|-----------|---------|
| Media | 6 | 0 |
| Logs | 4 | 0 |
| SRT / speaker | 5 | 0 |
| TTS blocks | 4 | 0 |
| Overflow log | 4 | 0 |
| Assembly package | 4 | 0 |
| **All** | **27** | **0** |

## Evidence index linkage

| Related index | Path |
|---------------|------|
| This confirmation | `corpus/evidence/required_artifacts_confirmation_2025-02-14.json` |
| Project docs checklist (AVL-46) | `corpus/evidence/project_docs_checklist_latest.json` |
| Gitea/commit index (AVL-48) | `corpus/evidence/gitea_commit_artifact_index_latest.json` |
| Assembly lineage package (AVL-44) | `corpus/assembly/assembly_lineage_qc_package_latest.json` |
| Corpus manifest pointers | `corpus/manifest.json` |

## Honesty

- Proxy practice trail; Leo **00:17:17** master assembly deferred.  
- Media paths are clear even when blobs are local/vault-only.  
- Placeholder Leo TTS/speaker rows remain labeled in their source files (not “confirmed as Leo-complete”).

## Acceptance

| Role | Name | Decision | Date |
|------|------|----------|------|
| A/V / vault confirmation | Emmanuel Campeau | **Confirm** — 27/27 required artifacts stored with clear paths | 2025-02-14 |

YouTrack: Comment `Confirmed: required artifacts 27/27 clear paths — docs/s8/required-artifacts-path-confirmation.md` then Done.

## Record location

| Artifact | Path |
|----------|------|
| This confirmation | `docs/s8/required-artifacts-path-confirmation.md` |
| Machine JSON | `corpus/evidence/required_artifacts_confirmation_2025-02-14.json` |
| Scanner | `scripts/confirm_required_artifacts.py` |
