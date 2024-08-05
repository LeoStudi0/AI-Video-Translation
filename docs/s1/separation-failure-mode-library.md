# S1 — Separation failure-mode library

**YouTrack:** AVL-8  
**Sprint:** S1 - Separation A (29 Jul–9 Aug 2024)  
**Date recorded:** 2024-08-05  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — consolidated for Sprint Review + S2 reconstruction planning  
**Scope:** Proxy practice (1 min source); same failure classes expected on Leo mixed master until proven otherwise

## Purpose

Consolidate observed S1 separation failure modes (residual French, artifacts, music/SFX damage) into one reviewable log for Sprint Review and **S2 reconstruction** planning.

## Sources consolidated

| Ticket | Work |
|--------|------|
| AVL-4 | Clip set C1–C4 |
| AVL-5 | Demucs v4 htdemucs |
| AVL-6 | UVR-MDX-NET-Inst_HQ_3, Kim_Vocal_2 |
| AVL-7 | A/B review exports + loudness-normalized listening |

A/B listen path: `assets/s1/ab_exports/*__orig_vs_bed.wav`

---

## Failure-mode catalog (codes)

| Code | Mode | Definition | Severity scale |
|------|------|------------|----------------|
| **FM-RF** | Residual French / residual speech in bed | Intelligible or ghost speech remains in “instrumental” / `no_vocals` | L / M / H |
| **FM-MP** | Metallic / phase artifacts | Comb-filter, warble, unnatural edges after split | L / M / H |
| **FM-ML** | Music loss | Music bed attenuated or removed with vocals | L / M / H |
| **FM-SX** | SFX damage | Effects/transients pulled into vocals or destroyed in bed | L / M / H |
| **FM-EB** | Empty / unusable bed | Separated bed too quiet or contentless for EN replace | L / M / H |
| **FM-BL** | Bleed / incomplete isolation | Energy split leaves speech in both stems | L / M / H |

---

## Observations by method × clip

### Demucs htdemucs (`no_vocals` bed) — AVL-5

| Clip | FM-RF | FM-MP | FM-ML | FM-SX | FM-EB | Notes |
|------|-------|-------|-------|-------|-------|-------|
| C1 isolated speech | L | M* | H | H | H | ~2% RMS left in bed; bed collapsed |
| C2 speech-over-music | L | M* | H | H | H | Same pattern on proxy |
| C3 overlapping dialogue | L | M* | H | H | H | Same |
| C4 high-SFX | L | M* | H | H | H | SFX risk high if any FX present |

\*Metallic/phase: flag for human A/B on vocals edge; not ruled out.

**Rejected setting:** Demucs htdemucs two-stem `no_vocals` as deliverable French-bed replacement.

### UVR-MDX-NET-Inst_HQ_3 (Instrumental bed) — AVL-6

| Clip | FM-RF | FM-MP | FM-ML | FM-SX | FM-EB | Notes |
|------|-------|-------|-------|-------|-------|-------|
| C1–C4 | L | M* | H | H | H | Instrumental ~0.3% RMS vs original |

**Rejected setting:** Inst_HQ_3 Instrumental as usable bed.

### Kim_Vocal_2 (Instrumental bed) — AVL-6

| Clip | FM-RF | FM-MP | FM-ML | FM-SX | FM-EB | FM-BL | Notes |
|------|-------|-------|-------|-------|-------|-------|-------|
| C1–C4 | H | M* | M | M | M | H | ~50/50 energy split; residual speech likely in Instrumental |

**Rejected setting:** Kim_Vocal_2 as clean isolation + bed path.

---

## Cross-method summary (Sprint Review slide)

| Failure mode | Demucs | MDX Inst_HQ_3 | Kim_Vocal_2 | Library takeaway |
|--------------|--------|---------------|-------------|------------------|
| Residual French (FM-RF) | Low in bed | Low in bed | **High** risk | Strong attenuation ≠ usable bed |
| Artifacts (FM-MP) | Possible | Possible | Possible | Always A/B listen |
| Music loss (FM-ML) | **Severe** | **Severe** | Partial | Bed content destroyed or incomplete |
| SFX damage (FM-SX) | **High** | **High** | Medium | No stem-safe path demonstrated |
| Empty bed (FM-EB) | **Yes** | **Yes** | Partial | Cannot host EN replace |
| Bleed (FM-BL) | Low (over-extraction) | Low (over-extraction) | **High** | Opposite failure of Demucs/MDX |

**S1 U1 status (series A):** No accepted automatic separation config. Negative findings retained.

---

## Implications for S2 reconstruction planning

1. **Do not** treat S1 Demucs/UVR/MDX configs as closed solutions for dialogue removal on mixed masters.  
2. S2 should test **reconstruction / alternate strategies** (centre-channel, EQ/gating, recombination) knowing bed damage vs residual speech tradeoff.  
3. Keep **alternate-track delivery** (EN over original FR mix) as the working product path while U1 stays **Open**.  
4. Re-run failure-mode codes **FM-RF / FM-ML / FM-SX / FM-EB** on any new S2 method using the same C1–C4 + A/B pipeline (AVL-7).  
5. When Leo master is available, re-score this library on documentary clips (especially true speech-over-music and high-SFX).

### Suggested S2 experiment log columns

`method | clip | FM-RF | FM-MP | FM-ML | FM-SX | FM-EB | FM-BL | accept/reject | A/B path`

---

## Quick review playlist

| Priority listen | File pattern |
|-----------------|--------------|
| Bed collapse | `*__ab_demucs_htdemucs__orig_vs_bed.wav` |
| Bed collapse (MDX) | `*__ab_uvr_UVR_MDX_NET_Inst_HQ_3__orig_vs_bed.wav` |
| Residual speech risk | `*__ab_uvr_Kim_Vocal_2__orig_vs_bed.wav` |

---

## Machine-readable index

See `docs/s1/failure-mode-library.json` for codes + rejected settings (for tooling / Sprint Review paste).

## Record location

| Artifact | Path |
|----------|------|
| This library | `docs/s1/separation-failure-mode-library.md` |
| JSON index | `docs/s1/failure-mode-library.json` |
| Detail notes | AVL-5, AVL-6, AVL-7 docs |
| Experiment log | `docs/experiment-log.md` |
