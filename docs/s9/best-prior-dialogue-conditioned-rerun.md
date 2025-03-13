# S9 — Best prior + dialogue-conditioned re-run on new masters

**YouTrack:** AVL-54  
**Sprint:** S9 - U1 Continuity (10–21 Mar 2025)  
**Date recorded:** 2025-03-13  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — before/after samples + settings archived  
**Hypothesis:** H-U1-S9-02 (status implications: H-U1-S9-03)  
**Metrics:** `corpus/u1_continuity/u1_best_prior_dlg_cond_rerun_2025-03-13.json`  
**Rebuild:** `python scripts/rerun_u1_best_prior_dlg_conditioned.py`  
**Gate:** Does **not** rewrite AVL-12 mono separation conclusion

## Purpose

Re-apply **best S1/S2 configurations** and **dialogue-conditioned** separation options on AVL-52 masters. Archive before/after samples and settings.

## Inputs

| Master | Role |
|--------|------|
| `TM_BASE_MONO16` | Leo-shaped mono baseline |
| `TM_STEREO_MIX` | Stereo mixed (centre / EQ / gate) |
| `TM_STEM_AVAILABLE` | Estimated stems (oracle + activity blend) |

Clip windows C1–C4 same as AVL-4/53. Dialogue windows from `corpus/v4_timing_boundary_correction/timing_windows.json`.

## Configs re-run

### Best prior (S1/S2)

| Config ID | Origin | Settings |
|-----------|--------|----------|
| `demucs_htdemucs_two_stems` | AVL-5 / AVL-53 archive | `htdemucs` `--two-stems vocals` |
| `ffmpeg_centre_sub_side_only` | AVL-9 | Keep side `(L−R)/2` |
| `ffmpeg_recombined_eq` | AVL-9 | Mid speech-band EQ + side |
| `ffmpeg_recombined_gate` | AVL-9 | Mid `agate` + side |
| `ffmpeg_recombined_eq_gate` | AVL-9 | Mid EQ then gate + side |
| `stem_oracle_instrumental` | AVL-52 pack | Instrumental stem as bed |

### Dialogue-conditioned (new)

| Config ID | Behaviour |
|-----------|-----------|
| `dlg_cond_window_duck` | Duck mix to 5% during v4 FR dialogue windows; preserve between |
| `dlg_cond_window_eq` | Speech-band EQ **only** inside dialogue windows |
| `dlg_cond_activity_blend` | Blend original ↔ Demucs `no_vocals` using vocals envelope as activity |

### Deferred

| Config | Reason |
|--------|--------|
| UVR Inst_HQ_3 / Kim_Vocal_2 | ONNX models not in local vault; prior reject retained (AVL-6) |

## Settings + samples

| Artifact | Path |
|----------|------|
| Settings JSON | `assets/s9/u1_rerun/2025-03-13/settings.json` |
| Before/after WAVs | `assets/s9/u1_rerun/2025-03-13/samples/<clip>/` |
| Metrics | `corpus/u1_continuity/u1_best_prior_dlg_cond_rerun_2025-03-13.json` |

Naming: `before_*.wav` = source mix; `after_<config>__<master>.wav` = candidate bed.

## Mean results (all applicable clip×master runs)

| Config | Family | Mean bed preservation | Mean residual dialogue | Usable bed?* |
|--------|--------|----------------------:|-----------------------:|:------------:|
| `ffmpeg_recombined_gate` | prior | 0.956 | 0.961 | No |
| `dlg_cond_window_eq` | dlg-cond | 0.889 | 0.791 | No |
| `ffmpeg_recombined_eq` | prior | 0.880 | 0.772 | No |
| `ffmpeg_recombined_eq_gate` | prior | 0.832 | 0.744 | No |
| `dlg_cond_activity_blend` | dlg-cond | 0.686 | 0.684 | No |
| `dlg_cond_window_duck` | dlg-cond | **0.187** | **0.203** | No† |
| `stem_oracle_instrumental` | prior | 0.023 | 0.020 | No |
| `demucs_htdemucs_two_stems` | prior | 0.020 | 0.015 | No |
| `ffmpeg_centre_sub_side_only` | prior | 0.002 | 0.001 | No |

\*Heuristic: bed ≥ 0.15 **and** residual ≤ 0.35 on a run.  
†Closest on **means**, but **no per-clip run** cleared both thresholds (C1 residual high before first window; C2–C4 bed dips under 0.15 under near-continuous dialogue).

## Tradeoff reading

| Family | Finding |
|--------|---------|
| Always-on Demucs / centre-sub / stem oracle | Low residual **only** with near-empty bed (same S1/S2 failure class) |
| EQ / gate recombine | High bed energy **and** high residual French |
| Window duck | Best mean tradeoff on this material; still fails usable-bed heuristic |
| Window EQ / activity blend | Soften dialogue somewhat; residual remains intelligible |

**One sentence:** On AVL-52 masters, re-running best priors plus dialogue-conditioned options does **not** yield an accepted bed-replace config; the FM-RF vs FM-EB tradeoff persists.

## Relation to AVL-12 / U1

| Rule | Status |
|------|--------|
| AVL-12 mono gate | **Preserved** |
| U1 | Remains **Open** (alternate-track) |
| H-U1-S9-02 | **Not supported** for usable bed-replace on this material |
| H-U1-S9-03 | No Partial move for a new class |

## Record location

| Artifact | Path |
|----------|------|
| This note | `docs/s9/best-prior-dialogue-conditioned-rerun.md` |
| Script | `scripts/rerun_u1_best_prior_dlg_conditioned.py` |
| Latest metrics | `corpus/u1_continuity/u1_best_prior_dlg_cond_rerun_latest.json` |
