# S2 — Structured separation iteration log (S1+S2 pack)

**YouTrack:** AVL-11  
**Sprint:** S2 - Separation B (26 Aug–6 Sep 2024)  
**Date recorded:** 2024-09-01  
**Owner:** Daphne Messier (`daphne-leo-studio`) — records / evidence indexing  
**Status:** Complete — Separation pack index for evidence gate  
**Scope:** Proxy practice iterations (same clip set C1–C4)

## Purpose

Index **S1 + S2** separation/reconstruction iterations, settings, and rejected configs into one reviewable log for the **Separation pack** evidence gate.

## Clip set (constant)

| ID | Slug | Category |
|----|------|----------|
| C1 | `01_isolated_speech` | Isolated speech |
| C2 | `02_speech_over_music` | Speech-over-music |
| C3 | `03_overlapping_dialogue` | Overlapping dialogue |
| C4 | `04_high_sfx` | High-SFX |

Source: `assets/source/proxy_fr_youtube_short_story.mp4` (proxy; not Leo mono 16 kHz master).

---

## Iteration index

| Iter | Sprint | Ticket | Date | Method / settings | Clips | Decision | Sample path |
|------|--------|--------|------|-------------------|-------|----------|-------------|
| I01 | S1 | AVL-4 | 2024-07-29 | Clip prep; mono 44.1 kHz WAV + MP4 | C1–C4 | Keep as corpus | `assets/s1/clips/` |
| I02 | S1 | AVL-5 | 2024-07-30 | Demucs `htdemucs` `--two-stems vocals` | C1–C4 | **Reject** `no_vocals` as bed | `assets/s1/demucs/htdemucs/` |
| I03 | S1 | AVL-6 | 2024-07-31 | UVR-MDX-NET-Inst_HQ_3.onnx | C1–C4 | **Reject** Instrumental bed | `assets/s1/uvr_mdx/UVR-MDX-NET-Inst_HQ_3/` |
| I04 | S1 | AVL-6 | 2024-07-31 | Kim_Vocal_2.onnx | C1–C4 | **Reject** Instrumental (bleed) | `assets/s1/uvr_mdx/Kim_Vocal_2/` |
| I05 | S1 | AVL-7 | 2024-08-01 | FFmpeg orchestrate; loudnorm −23 LUFS; A/B exports | C1–C4 | Keep tooling | `assets/s1/ab_exports/` |
| I06 | S1 | AVL-8 | 2024-08-05 | Failure-mode library FM-RF/MP/ML/SX/EB/BL | — | Keep catalog | `docs/s1/separation-failure-mode-library.md` |
| I07 | S2 | AVL-9 | 2024-08-26 | Centre-sub (side only); mid EQ; mid gate; EQ+gate recombine | C1–C4 | **Reject** all as usable bed | `assets/s2/recon/` |
| I08 | S2 | AVL-10 | 2024-08-28 | A/B + spectrum; bed damage vs residual French | C1–C4 | Tradeoff confirmed | `assets/s2/avl10_ab/` |
| I09 | S2 | AVL-12 | 2024-09-03 | U1 gate: alternate-track architecture | — | **Accept** decision; U1 Open | `docs/s2/u1-decision-alternate-track.md` |

Machine-readable copy: `docs/s2/separation-iteration-log.json`

---

## Rejected configs (summary)

| Config ID | Ticket | Why rejected |
|-----------|--------|--------------|
| `demucs_htdemucs_novocals_bed` | AVL-5 | Empty/unusable bed (FM-EB/ML/SX) |
| `uvr_mdx_inst_hq_3_instrumental` | AVL-6 | Bed destroyed (FM-EB/ML) |
| `uvr_kim_vocal_2_instrumental` | AVL-6 | Residual speech / bleed (FM-RF/BL) |
| `ffmpeg_centre_sub_side_only` | AVL-9 | Side≈0; empty bed |
| `ffmpeg_recombined_eq` | AVL-9 | Residual French intelligible |
| `ffmpeg_recombined_gate` | AVL-9 | Residual French; weak duck only |
| `ffmpeg_recombined_eq_gate` | AVL-9 | Residual French remains |

**No accepted automatic dialogue-removal config** in S1–S2.

---

## Settings quick reference

| Method | Key settings |
|--------|----------------|
| Demucs | model=`htdemucs`, two-stems=`vocals`, device=CPU |
| UVR Inst_HQ_3 | `UVR-MDX-NET-Inst_HQ_3.onnx` via audio-separator |
| UVR Kim_Vocal_2 | `Kim_Vocal_2.onnx` via audio-separator |
| Centre-sub | mid=(L+R)/2, side=(L−R)/2; keep side |
| Mid EQ | equalizer cuts ~800 / 2000 / 3000 Hz |
| Mid gate | `agate` threshold=0.12 ratio=4 attack=5 release=80 |
| A/B loudness | loudnorm I=−23 LUFS, TP=−1.5 |

Detail docs: AVL-5, AVL-6, AVL-7, AVL-9, AVL-10.

---

## Separation pack checklist (evidence gate)

- [x] Clip set indexed (I01)  
- [x] Stem-separation iterations indexed with reject reasons (I02–I04)  
- [x] Orchestration / A/B review path indexed (I05)  
- [x] Failure-mode codes linked (I06)  
- [x] Reconstruction iterations indexed with reject reasons (I07–I08)  
- [x] U1 alternate-track decision linked (I09 / AVL-12)  
- [x] Negative findings retained (no silent deletion of failed configs)  

## Gate statement

Separation pack for S1+S2 is **indexed and reviewable**. Outcome: **reject automatic separation for deliverable bed**; **lock English alternate track** (AVL-12); **U1 remains Open**.

## Record location

| Artifact | Path |
|----------|------|
| This log | `docs/s2/separation-iteration-log.md` |
| JSON index | `docs/s2/separation-iteration-log.json` |
| Experiment log | `docs/experiment-log.md` |
