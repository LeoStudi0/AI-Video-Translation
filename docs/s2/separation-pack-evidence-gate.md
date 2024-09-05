# S2 — Evidence Gate: Separation pack index

**YouTrack:** AVL-13  
**Sprint:** S2 - Separation B (26 Aug–6 Sep 2024)  
**Date recorded:** 2024-09-05  
**Owner:** Daphne Messier (`daphne-leo-studio`) — compliance / records  
**Status:** Complete — Separation pack checklist filled for project evidence  
**Scope:** Proxy practice path (same C1–C4 corpus)

## Purpose

Complete the **Separation pack** checklist: exports, rejected-tool register, and decision-record paths stored for project evidence (S2 evidence gate).

## Gate result

| Item | Status |
|------|--------|
| Separation pack indexed | **Pass** |
| Negative findings retained | **Pass** |
| U1 alternate-track decision linked | **Pass** (AVL-12) |
| Claim of successful separation | **Forbidden** (not claimed) |

---

## 1. Exports checklist

| # | Export / artifact | Path | Present |
|---|-------------------|------|---------|
| E1 | Source proxy | `assets/source/proxy_fr_youtube_short_story.mp4` | Yes (local) |
| E2 | Clip set C1–C4 | `assets/s1/clips/` | Yes (local) |
| E3 | Demucs htdemucs stems | `assets/s1/demucs/htdemucs/` | Yes (local) |
| E4 | UVR/MDX stems | `assets/s1/uvr_mdx/` | Yes (local) |
| E5 | S1 A/B review exports | `assets/s1/ab_exports/` | Yes (local) |
| E6 | Orchestration manifest | `assets/s1/orchestration_manifest.json` | Yes (local) |
| E7 | S2 recon (centre/EQ/gate) | `assets/s2/recon/` | Yes (local) |
| E8 | S2 recon manifest | `assets/s2/recon_manifest.json` | Yes (local) |
| E9 | AVL-10 A/B + spectra | `assets/s2/avl10_ab/` | Yes (local) |
| E10 | AVL-10 metrics | `assets/s2/avl10_metrics.json` | Yes (local) |

Large media are **gitignored**; paths are the evidence locations on the project workstation / vault.

---

## 2. Rejected-tool / rejected-config register

| ID | Tool / config | Ticket | Reject reason | Detail doc |
|----|---------------|--------|---------------|------------|
| R1 | OTS overlay (ElevenLabs/HeyGen/Synthesia-class) | AVL-2 | Dual-language; no stems | `docs/s0/ots-overlay-dual-language-failure.md` |
| R2 | Demucs htdemucs `no_vocals` as bed | AVL-5 | Empty/unusable bed | `docs/s1/demucs-htdemucs-vocal-attenuation.md` |
| R3 | UVR-MDX-NET-Inst_HQ_3 Instrumental | AVL-6 | Bed destroyed | `docs/s1/uvr-mdx-vocal-isolation.md` |
| R4 | Kim_Vocal_2 Instrumental | AVL-6 | Residual speech / bleed | `docs/s1/uvr-mdx-vocal-isolation.md` |
| R5 | FFmpeg centre-sub side-only | AVL-9 | Side≈0; empty bed | `docs/s2/centre-channel-eq-gate-recombine.md` |
| R6 | FFmpeg recombined EQ / gate / EQ+gate | AVL-9 | Residual French intelligible | `docs/s2/centre-channel-eq-gate-recombine.md` |

Master reject list also in: `docs/s2/separation-iteration-log.json` → `rejected_config_ids`.

---

## 3. Decision & index document paths

| Role | Path |
|------|------|
| U1 decision (alternate track) | `docs/s2/u1-decision-alternate-track.md` |
| Failure-mode library | `docs/s1/separation-failure-mode-library.md` |
| Failure-mode JSON | `docs/s1/failure-mode-library.json` |
| Bed damage vs residual French | `docs/s2/bed-damage-vs-residual-french.md` |
| Structured iteration log | `docs/s2/separation-iteration-log.md` |
| Iteration JSON | `docs/s2/separation-iteration-log.json` |
| Experiment log | `docs/experiment-log.md` |
| Sprint calendar | `docs/sprint-calendar.md` |
| **This gate index** | `docs/s2/separation-pack-evidence-gate.md` |

---

## 4. Separation pack checklist (signed)

| Checklist item | Done |
|----------------|------|
| Clip corpus paths recorded | Yes |
| Stem-separation exports paths recorded | Yes |
| Reconstruction exports paths recorded | Yes |
| A/B / spectral review paths recorded | Yes |
| Rejected-tool register complete | Yes |
| U1 decision record path stored | Yes |
| Iteration index (AVL-11) linked | Yes |
| No claim of successful separation | Yes |

**Gate owner:** Daphne Messier  
**Date:** 2024-09-05  

---

## Machine-readable pack index

See `docs/s2/separation-pack-index.json`.

## Record location

| Artifact | Path |
|----------|------|
| This gate note | `docs/s2/separation-pack-evidence-gate.md` |
| JSON index | `docs/s2/separation-pack-index.json` |
| Experiment log | `docs/experiment-log.md` |
