# S9 — Stereo / stems vs mono baseline (bed vs residual)

**YouTrack:** AVL-53  
**Sprint:** S9 - U1 Continuity (10–21 Mar 2025)  
**Date recorded:** 2025-03-12  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — controlled comparison on AVL-52 masters  
**Hypothesis:** H-U1-S9-01 (status implications: H-U1-S9-03)  
**Metrics:** `corpus/u1_continuity/u1_stereo_stems_vs_mono_2025-03-12.json`  
**Rebuild:** `python scripts/compare_u1_stereo_stems_vs_mono.py`  
**Gate:** Does **not** rewrite AVL-12 mono separation conclusion

## Purpose

Run a controlled comparison of separation behaviour on **higher-quality / stem-available** sources versus the **mono 16 kHz** mixed baseline. Measure **bed preservation** vs **residual dialogue**.

## Method

| Field | Value |
|-------|--------|
| Masters | AVL-52 `TM_BASE_MONO16`, `TM_STEREO_MIX`, `TM_STEM_AVAILABLE` |
| Clip windows | C1–C4 (0–12 / 12–27 / 27–42 / 42–end s) — same as AVL-4 |
| Mono / stereo separator | Demucs `htdemucs` `--two-stems vocals` (fresh run on each master cut) |
| Stem-available path | Oracle instrumental stem (no re-separation) |
| Bed preservation | `RMS(bed) / RMS(mix)` |
| Residual dialogue | `RMS(speech-band bed) / RMS(speech-band mix)` · 300–3400 Hz |
| Media | `assets/s9/u1_compare/2025-03-12/` |

Honest limit: `TM_STEM_AVAILABLE` stems are **algorithmic Demucs estimates** (not production M&E). Multichannel here means **stereo** (no discrete multi-stem master beyond the estimated pack).

## Mean results (C1–C4)

| Master | Class | Mean bed preservation | Mean residual dialogue | Usable bed?* |
|--------|-------|----------------------:|-----------------------:|:------------:|
| **TM_BASE_MONO16** | Leo-shaped mono 16 kHz | **0.018** | **0.009** | No |
| **TM_STEREO_MIX** | Stereo 44.1 kHz mix | **0.023** | **0.020** | No |
| **TM_STEM_AVAILABLE** | Estimated stems | **0.023** | **0.020** | No |

\*Heuristic: bed preservation ≥ 0.15 **and** residual dialogue ≤ 0.35.

### Deltas vs mono baseline

| Contrast | Δ bed preservation | Δ residual dialogue |
|----------|-------------------:|--------------------:|
| Stereo − mono | +0.005 | +0.011 |
| Stem − mono | +0.005 | +0.011 |

Stereo / stem do **not** clear the +0.05 bed-improvement threshold used in the comparison script. Beds remain near-empty (~2% RMS), matching S1 Demucs behaviour on this proxy.

### Per-clip bed preservation

| Clip | Mono | Stereo | Stem |
|------|-----:|-------:|-----:|
| C1 isolated speech | 0.006 | 0.025 | 0.024 |
| C2 speech-over-music | 0.020 | 0.020 | 0.020 |
| C3 overlapping | 0.027 | 0.023 | 0.024 |
| C4 high-SFX | 0.020 | 0.022 | 0.023 |

## Tradeoff reading

| Observation | Implication |
|-------------|-------------|
| Low residual on all three classes | Demucs removes speech energy from the bed |
| Low bed preservation on all three | Music/SFX bed is effectively destroyed with the vocal stem |
| Stereo ≈ stem ≈ mono (empty bed) | Channel count / estimated stems do **not** yield a usable replaceable bed on this material |
| Stem “oracle” still empty | Estimated instrumental stems inherit Demucs bed damage — not a production M&E |

**One sentence:** On these AVL-52 masters, stereo and stem-available classes do not improve bed preservation enough to support dialogue replacement; residual dialogue is low only because the bed is nearly empty.

## Relation to AVL-12 / U1

| Rule | Status |
|------|--------|
| AVL-12 mono gate | **Preserved** — mono class still fails usable bed-replace |
| U1 (mono / Track A path) | Remains **Open** (alternate-track) |
| H-U1-S9-01 | **Not supported** on this proxy for usable bed |
| H-U1-S9-03 | No status move to Partial for a new class — none of the classes produced a usable bed |

Do **not** claim mono bed-replace is solved because stereo/stems were tested.

## Next

- AVL-54+: re-run best prior configs on the same master classes (H-U1-S9-02) if still scheduled  
- True production stems / Leo documentary master remain deferred

## Record location

| Artifact | Path |
|----------|------|
| This note | `docs/s9/stereo-stems-vs-mono-baseline.md` |
| Metrics JSON | `corpus/u1_continuity/u1_stereo_stems_vs_mono_2025-03-12.json` |
| Latest pointer | `corpus/u1_continuity/u1_stereo_stems_vs_mono_latest.json` |
| Script | `scripts/compare_u1_stereo_stems_vs_mono.py` |
| Listen beds | `assets/s9/u1_compare/2025-03-12/listen/` |
