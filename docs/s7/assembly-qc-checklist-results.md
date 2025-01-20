# S7 — Assembly QC checklist results (archived)

**YouTrack:** AVL-44 (archive) / AVL-41 (system QC)  
**Date recorded:** 2025-01-20  
**QC owner (original):** Emilie (`emilie-leo-studio`)  
**Archive owner:** Emmanuel Campeau (`emmanuel-leo-studio`)  
**Input assembly:** AVL-40 proxy alternate track (2025-01-14)

## Purpose

Archive the picture-locked **QC checklist** outcomes with the assembly package so pass/fail and expected findings travel with the deliverable lineage.

## Checklist thresholds (locked for this run)

| Check | Threshold / rule |
|-------|------------------|
| Abrupt crossfade | Picture gap &lt; 80 ms |
| Adjacent collision | Prior fitted EN end overlaps next start |
| Gain jump | Adjacent EN RMS Δ ≥ 6 dB |
| Timing spill / drift | Fitted end past window &gt; 50 ms; cumulative residual warn ≥ 200 ms |
| Residual French | FR energy in EN dialogue windows |
| Voice assignment | Speaker has voice-map profile |

Runner: `python scripts/system_qc_assembly.py`  
Full metrics: `corpus/assembly/system_qc_2025-01-15.json`  
Findings CSV: `corpus/assembly/system_qc_findings_2025-01-15.csv`

## Checklist results (proxy, 8 blocks)

| # | Check | Count / outcome | Blocks assembly? | Notes |
|---|-------|-----------------|------------------|-------|
| 1 | Residual French | **8** | No | **Expected** under alternate-track (U1 Open); not separation success |
| 2 | Cumulative timing drift / spill | **2** | No | Overflow residual retained (BLK_0007/0008 class); no silent truncation |
| 3 | Abrupt crossfade | **2** | No | Hard joins on ~0 ms picture gaps; polish later optional |
| 4 | Gain jump (≥6 dB) | **0 — Pass** | No | — |
| 5 | Wrong voice assignment | **0 — Pass** | No | SPEAKER_00/01 → MALE → echo |
| 6 | Adjacent block collision | **0 — Pass** | No | — |

**Findings total:** 12 (8 high residual FR + 4 medium / context)  
**Cumulative residual sum:** ≈ −3344 ms (underfill-dominated)

## Disposition for archive

| Finding class | Disposition in package |
|---------------|------------------------|
| Expected residual FR | Retained as architectural note |
| Overflow spill | Retained with overflow flags from assembly lineage |
| Abrupt joins | Logged; not silently crossfaded in this deliverable |
| Pass items (gain / voice / collision) | Recorded as pass |

## Linked artifacts

| Artifact | Path |
|----------|------|
| System QC note | `docs/s7/system-qc-assembly.md` |
| Package index | `corpus/assembly/assembly_lineage_qc_package_2025-01-20.json` |
| Block lineage | `corpus/assembly/block_lineage_2025-01-20.csv` |
