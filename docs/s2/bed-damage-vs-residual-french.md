# S2 — Bed damage vs residual French intelligibility (AVL-10)

**YouTrack:** AVL-10  
**Sprint:** S2 - Separation B (26 Aug–6 Sep 2024)  
**Date recorded:** 2024-08-28  
**Owner:** Emmanuel Campeau (`emmanuel-leo-studio`) — A/V listening / QC  
**Status:** Complete — A/B + waveform/spectral review (proxy)

## Purpose

A/B listening and waveform/spectral review of reconstruction candidates from AVL-9. Document the tradeoff between **residual French intelligibility** and **music/SFX bed damage**. Keep before/after samples.

## Candidates reviewed

| ID | Candidate | From |
|----|-----------|------|
| A | `centre_sub_side_only` | Centre-channel subtraction |
| B | `recombined_eq` | Mid speech-band EQ + side |
| C | `recombined_gate` | Mid gate + side |
| D | `recombined_eq_gate` | Mid EQ+gate + side |

Reference: `mid.wav` (stereo mid = original dialogue-dominant bed).

## Samples kept

| Kind | Path |
|------|------|
| Recon stems | `assets/s2/recon/<clip>/` |
| A/B listen (mid → candidate) | `assets/s2/avl10_ab/*__ab_mid_vs_*.wav` |
| Spectra / waveforms | `assets/s2/avl10_ab/spectra/*.png` |
| Metrics JSON | `assets/s2/avl10_metrics.json` |

A/B order: **first = mid (before)**, **second = candidate (after)**, loudness-normalized (~−23 LUFS).

## Objective energy (vs mid)

| Clip | centre_sub | recombined_eq | recombined_gate | eq+gate |
|------|------------|---------------|-----------------|---------|
| C1 isolated speech | 0.004 | 0.86 | 0.94 | 0.80 |
| C2 speech-over-music | 0.001 | 0.86 | 0.96 | 0.81 |
| C3 overlapping | 0.001 | 0.89 | 0.96 | 0.85 |
| C4 high-SFX | ~0.000 | 0.91 | 0.97 | 0.88 |

## Tradeoff matrix (listening + metrics)

Score: **Residual French** (H = still clear) · **Bed damage** (H = bed ruined/empty)

| Candidate | Residual French intelligibility | Music/SFX bed damage | Usable EN-replace bed? |
|-----------|----------------------------------|----------------------|-------------------------|
| A centre_sub | **L** (almost nothing left to hear) | **H** (empty bed) | No |
| B recombined_eq | **H** (speech still clear; softened) | **M** (timbre thin; not a clean M&E) | No |
| C recombined_gate | **H** (narration continues) | **L–M** (level duck only) | No |
| D eq+gate | **H** (still intelligible) | **M** | No |

### Clip-type notes

| Clip type | Finding |
|-----------|---------|
| Low-overlap / isolated speech (C1) | Centre-sub removes “speech” only by deleting the bed; EQ/gate leave French understandable |
| Speech-over-music (C2) | Worst tradeoff — cannot lower French without also losing any shared-band bed content |
| Overlap (C3) | Same as C1/C2 on this dual-mono proxy |
| High-SFX (C4) | Centre-sub destroys bed; EQ does not isolate SFX from voice |

## Waveform / spectral review (C1 examples)

| File | What it shows |
|------|----------------|
| `…/spectra/01_isolated_speech__mid_wave.png` | Full mid energy (dialogue) |
| `…/spectra/01_isolated_speech__centre_sub_wave.png` | Near-flat / empty after centre-sub |
| `…/spectra/01_isolated_speech__eq_wave.png` | Energy retained after EQ (speech still present) |
| `…/spectra/*_spectrum.png` | Broadband speech energy remains on EQ/gate candidates; centre-sub spectrum near empty |

## Documented tradeoff (one sentence)

**Lower residual French ↔ higher bed damage:** the only candidate with low residual French (centre-sub) has catastrophic bed damage; candidates that keep any bed leave French clearly intelligible.

## Decision for S2 gate / U1

No reconstruction candidate accepted for dialogue removal with usable music/SFX. Supports **alternate-track** delivery; U1 remains **Open**. Proceed to bed-damage vs residual comparison close-out and alternate-track decision (later S2 cards).

## Record location

| Artifact | Path |
|----------|------|
| This note | `docs/s2/bed-damage-vs-residual-french.md` |
| Experiment log | `docs/experiment-log.md` |
