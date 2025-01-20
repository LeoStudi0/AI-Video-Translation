# S7 — Archive: Assembly lineage + QC package

**YouTrack:** AVL-44  
**Sprint:** S7 - Assembly (13–24 Jan 2025)  
**Date recorded:** 2025-01-20  
**Owner:** Emmanuel Campeau (`emmanuel-leo-studio`) — A/V assembly  
**Status:** **Archived** — alternate-track deliverable reproducible from stored artifacts  
**Package ID:** `assembly_lineage_qc_package_2025-01-20`  
**Scope:** Proxy practice (~60s). Leo ~17:17 deferred — not claimed here.

## Purpose

Archive **timeline/project**, **block lineage**, **mix notes**, and **QC checklist results** so the English alternate-track deliverable can be rebuilt and audited from stored paths (not tribal knowledge).

## Package contents

| Layer | Artifact | Path |
|-------|----------|------|
| Index | Machine package | `corpus/assembly/assembly_lineage_qc_package_2025-01-20.json` |
| Index | Latest pointer | `corpus/assembly/assembly_lineage_qc_package_latest.json` |
| Lineage | Per-block CSV | `corpus/assembly/block_lineage_2025-01-20.csv` |
| Mix | Mix notes | `docs/s7/assembly-mix-notes.md` |
| QC | Checklist results | `docs/s7/assembly-qc-checklist-results.md` |
| Assembly | Placement report | `corpus/assembly/alternate_track_assembly_2025-01-14.json` |
| QC | System QC report | `corpus/assembly/system_qc_2025-01-15.json` |
| QC | Findings table | `corpus/assembly/system_qc_findings_2025-01-15.csv` |

---

## 1. Timeline / project

| Field | Value |
|-------|--------|
| Architecture | EN alternate track over original FR mix (AVL-12) |
| Source video | `assets/source/proxy_fr_youtube_short_story.mp4` |
| Proxy duration | ~60.057 s |
| Leo target | **00:17:17** (deferred) |
| Picture locked | Yes (assembly + system QC against FR windows) |
| EN sample rate | **44100 Hz** |
| FR bed sample rate | **16000 Hz** |
| Blocks placed | 8 (2 overflow, 0 silent truncation) |
| Assembly ticket / date | AVL-40 / 2025-01-14 |
| QC ticket / date | AVL-41 / 2025-01-15 |

### Upstream inputs (required to rebuild)

| Input | Path / ID |
|-------|-----------|
| Approved corpus pack | `corpus_pack_proxy_2024-10-30` |
| Timing windows | `corpus/v4_timing_boundary_correction/timing_windows.json` |
| TTS clips lineage | `corpus/tts/clips_lineage_264_2024-11-22.json` |
| Adaptive rates | `corpus/tts/adaptive_rates_latest.json` |
| Block rate log | `corpus/tts/block_rate_log_264_latest.json` |
| Rate cap lock | `corpus/tts/rate_cap_lock_latest.json` |
| Compression rule | `corpus/tts/TIMING_COMPRESSION_RULE.md` |

---

## 2. Block lineage

Each placed block records: picture window, delay, rate path, source TTS clip, adapted work WAV, overflow flag, and QC metrics (fitted end, spill, voice assignment).

Full table: `corpus/assembly/block_lineage_2025-01-20.csv`  
Also embedded in the package JSON under `block_lineage`.

| Block | Start–end (s) | Rate | Path | Overflow |
|-------|---------------|------|------|----------|
| BLK_0001 | 4.22–13.88 | 1.01407 | adaptive_in_band | no |
| BLK_0002 | 13.88–20.64 | 1.0 | underfill_hold_1x | no |
| BLK_0003 | 20.64–30.36 | 1.0 | underfill_hold_1x | no |
| BLK_0004 | 30.52–38.56 | 1.0 | underfill_hold_1x | no |
| BLK_0005 | 39.66–46.92 | 1.0 | underfill_hold_1x | no |
| BLK_0006 | 47.94–50.46 | 1.000972 | adaptive_in_band | no |
| BLK_0007 | 51.02–56.32 | 1.25 | overflow_fallback | **yes** |
| BLK_0008 | 57.06–59.74 | 1.25 | overflow_fallback | **yes** |

---

## 3. Mix notes

See `docs/s7/assembly-mix-notes.md` (EN/FR rates, monitor mix gains, no deliverable crossfade, overflow placement policy).

### Deliverable exports

| File | Role |
|------|------|
| `assets/s7/assembly/alternate_track_2025-01-14/proxy_en_alternate_over_fr_2025-01-14.mp4` | Dual-audio MP4 |
| `.../en_alternate_44100.wav` | EN-only @ 44.1 kHz |
| `.../fr_bed_16000.wav` | FR bed @ 16 kHz |
| `.../proxy_monitor_fr_en_mix_44100_2025-01-14.mp3` | QC monitor mix |

Large media may be **gitignored**; paths remain the evidence locations on the workstation / vault.

---

## 4. QC checklist results

See `docs/s7/assembly-qc-checklist-results.md` (archived from AVL-41).

| Check | Result |
|-------|--------|
| Residual French | 8 — **expected** (alternate track) |
| Timing spill / drift | 2 logged (overflow retained) |
| Abrupt crossfade | 2 logged (not silently fixed) |
| Gain jump | **Pass** (0) |
| Wrong voice | **Pass** (0) |
| Adjacent collision | **Pass** (0) |

---

## Rebuild (reproducibility)

```bash
python scripts/check_assembly_ready.py
python scripts/assemble_alternate_track.py
python scripts/system_qc_assembly.py
python scripts/archive_assembly_lineage_qc.py
python scripts/check_assembly_package.py
```

Ready-check fail-closes if timing pack / 251×13 rate log / compression rule / no-silent-truncation policy is inconsistent.

---

## Archive checklist (signed)

| Item | Done |
|------|------|
| Timeline / project fields recorded | Yes |
| Block lineage CSV + JSON | Yes |
| Mix notes archived | Yes |
| QC checklist results archived | Yes |
| Export paths indexed | Yes |
| Rebuild order documented | Yes |
| Package verify script | Yes |
| Leo ~17:17 claimed as done | **No** |

**Owner:** Emmanuel Campeau  
**Date:** 2025-01-20

YouTrack: Comment `Archived: assembly lineage QC package assembly_lineage_qc_package_2025-01-20` then Done.

## Record location

| Artifact | Path |
|----------|------|
| This archive note | `docs/s7/assembly-lineage-qc-archive.md` |
| Package JSON | `corpus/assembly/assembly_lineage_qc_package_2025-01-20.json` |
| Experiment log | `docs/experiment-log.md` |
