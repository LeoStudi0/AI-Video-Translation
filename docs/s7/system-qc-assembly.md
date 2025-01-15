# AVL-41 — System-only QC (picture-locked)

**Date recorded:** 2025-01-15  
**Sprint:** S7 - Assembly (13–24 Jan 2025)  
**Owner:** Emilie (`emilie-leo-studio`) — system QC  
**Input:** AVL-40 alternate-track assembly (proxy ~60s)

## Goal

Picture-locked review for failures not obvious in isolated clips: cumulative timing drift, gain jumps, abrupt crossfades, residual French, wrong voice assignment, adjacent-block collisions. Log findings.

## Method

```bash
python scripts/system_qc_assembly.py
```

Analyzes EN@44.1kHz + FR bed (upsampled for window RMS) against placed block timeline from the assembly report.

| Check | Threshold / rule |
|-------|------------------|
| Abrupt crossfade | Picture gap &lt; 80 ms |
| Adjacent collision | Prior fitted EN end overlaps next start |
| Gain jump | Adjacent EN RMS Δ ≥ 6 dB |
| Timing spill / drift | Fitted end past window &gt; 50 ms; cumulative residual warn ≥ 200 ms |
| Residual French | FR energy in EN dialogue windows (U1 dual-language) |
| Voice assignment | Speaker has voice-map profile |

## Proxy results (8 blocks)

| Category | Count | Notes |
|----------|-------|-------|
| residual_french | 8 | FR bed still present under all EN windows — **expected** (AVL-12 alternate track, not bed replace) |
| cumulative_timing_drift / spill | 2 | Overflow blocks BLK_0007 / BLK_0008 spill past window (no silent truncation) |
| abrupt_crossfade | 2 | Hard joins where picture gaps are very small |
| gain_jump | 0 | No ≥6 dB adjacent EN RMS jumps on this proxy |
| wrong_voice_assignment | 0 | SPEAKER_00/01 map to MALE→echo |
| adjacent_block_collision | 0 | No fitted-end overlap into next block start |
| Cumulative residual sum | ≈ −3344 ms | Dominated by underfill blocks (short EN vs windows) |

## Artifacts

| Path | Role |
|------|------|
| `corpus/assembly/system_qc_2025-01-15.json` | Full metrics + findings |
| `corpus/assembly/system_qc_findings_2025-01-15.csv` | Finding table |
| `scripts/system_qc_assembly.py` | Runner |

## Follow-ups (not silent fixes)

- Overflow spill: keep flags; consider AVL-36 shorter-translation adoption after linguistic re-sign-off  
- Abrupt joins: optional short crossfade in a later polish pass (not claimed fixed here)  
- Residual French: architectural (U1 Open) — do not treat as separation success  
