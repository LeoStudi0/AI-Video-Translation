# S2 — Centre-channel subtraction, EQ, gating, recombination (proxy)

**YouTrack:** AVL-9  
**Sprint:** S2 - Separation B (26 Aug–6 Sep 2024)  
**Date recorded:** 2024-08-26  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — FFmpeg recon methods on C1–C4 (proxy)

## Purpose

Run FFmpeg-based **centre-channel subtraction**, **dynamic EQ**, **gating**, and **recombination** on representative clips. Log where methods help low-overlap passages and where they fail (reverb, spectral overlap, speech-over-music).

## Why stereo from MP4

S1 WAVs are mono (no L/R). AVL-9 extracts **stereo** from clip MP4s (`assets/s1/clips/*.mp4`) before mid/side processing.

## Script

```powershell
python scripts/run_s2_recon_ffmpeg.py
```

Outputs: `assets/s2/recon/<clip_slug>/` + `assets/s2/recon_manifest.json`

## Methods

| ID | Method | FFmpeg approach |
|----|--------|-----------------|
| A | Centre-channel subtraction | Mid=(L+R)/2, Side=(L−R)/2; keep **side only** |
| B | Dynamic / speech-band EQ on mid | Peaking cuts ~800 / 2000 / 3000 Hz on mid, recombine with side |
| C | Gating on mid | `agate` on mid, recombine with side |
| D | EQ + gate then recombine | Speech-band EQ then gate on mid + side |

## Energy metrics (RMS)

| Clip | side/mid | recombined_eq/mid | recombined_gate/mid | eq+gate/mid |
|------|----------|-------------------|---------------------|-------------|
| C1 isolated speech | 0.004 | 0.86 | 0.94 | 0.80 |
| C2 speech-over-music | 0.001 | 0.86 | 0.96 | 0.81 |
| C3 overlapping | 0.001 | 0.89 | 0.96 | 0.85 |
| C4 high-SFX | ~0.000 | 0.91 | 0.97 | 0.88 |

**Key fact:** Side energy ≈ **0** vs mid → this proxy is effectively **dual-mono / fully centre-correlated**. Classic centre cancel has almost nothing left.

## Where methods might help (low-overlap / true stereo)

| Situation | Expected help |
|-----------|----------------|
| Hard-panned music/SFX with centre dialogue | Centre sub / side keep can preserve sides |
| Brief low-overlap pauses | Gate on mid may duck speech bursts if threshold tuned |
| Narrow speech band vs wide music | EQ cut on mid can *partially* soften dialogue without full mute |

On **this proxy**, those conditions are largely **absent** (near-zero side).

## Where methods fail (logged)

| Failure case | Observation on C1–C4 proxy |
|--------------|----------------------------|
| **Centre subtraction** | Fails hard — side≈0; “bed” after centre sub is silence/near-silence |
| **Spectral overlap** | EQ reduces mid energy ~10–20% but speech remains intelligible (same bands as voice) |
| **Speech-over-music** | No usable separation; music not independently recoverable from mid/side |
| **Reverb / correlated room** | Not strongly present; when present, mid/side bleed would worsen residual speech |
| **Gating** | Mild level duck only; does not remove continuous narration |
| **Recombination** | Still speech-dominated; not a clean instrumental bed for EN replace |

### Per-clip notes (proxy labels)

| Clip | Centre sub | EQ / gate | Verdict |
|------|------------|-----------|---------|
| C1 isolated speech | Fail (empty side) | Softens only | Fail usable bed |
| C2 speech-over-music | Fail | Fail spectral overlap | Fail |
| C3 overlapping | Fail | Fail | Fail |
| C4 high-SFX | Fail | Fail | Fail |

## FM codes (link to AVL-8)

| Code | On AVL-9 recon |
|------|----------------|
| FM-RF | High residual speech after EQ/gate |
| FM-EB | Centre-sub bed empty |
| FM-ML / FM-SX | No independent music/SFX recovery |
| FM-BL | Dual-mono → mid holds everything |

## Conclusion for S2 / U1

FFmpeg centre-channel / EQ / gate / recombine **does not** solve dialogue removal on this material. Helps only when true stereo width exists; fails on mono-like mixes, spectral overlap, and speech-over-music. Aligns with alternate-track delivery while U1 stays Open.

## Listen

Compare `stereo_source.wav` / `mid.wav` vs `centre_sub_side_only.wav` and `recombined_*.wav` under `assets/s2/recon/<clip>/`.

## Record location

| Artifact | Path |
|----------|------|
| This note | `docs/s2/centre-channel-eq-gate-recombine.md` |
| Script | `scripts/run_s2_recon_ffmpeg.py` |
| Samples | `assets/s2/recon/` (gitignored) |
| Experiment log | `docs/experiment-log.md` |
