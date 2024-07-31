# S1 — UVR / MDX-Net vocal isolation configs (proxy practice)

**YouTrack:** AVL-6  
**Sprint:** S1 - Separation A (29 Jul–9 Aug 2024)  
**Date recorded:** 2024-07-31  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — proxy practice on C1–C4

## Purpose

Run UVR/MDX-Net configurations on the same clip set as AVL-4/5. Compare isolation vs bed damage. Record rejected settings as negative findings.

## Tooling

| Item | Value |
|------|--------|
| Runner | Python `audio-separator` (UVR/MDX ONNX models) |
| Device | CPU |
| Inputs | AVL-4 clips C1–C4 |
| Output root | `assets/s1/uvr_mdx/` |
| Helper | `scripts/run_uvr_mdx.py` |

## Configs tested

| ID | Model file | Intent |
|----|------------|--------|
| M1 | `UVR-MDX-NET-Inst_HQ_3.onnx` | Instrumental / bed preservation focus |
| M2 | `Kim_Vocal_2.onnx` | Vocal isolation focus |

## Before / after layout

```text
assets/s1/uvr_mdx/
  UVR-MDX-NET-Inst_HQ_3/<clip>/*_(Vocals)_*.wav
  UVR-MDX-NET-Inst_HQ_3/<clip>/*_(Instrumental)_*.wav
  Kim_Vocal_2/<clip>/*_(Vocals)_*.wav
  Kim_Vocal_2/<clip>/*_(Instrumental)_*.wav
```

## Isolation vs bed damage (RMS vs original)

| Model | Clip | vocals/orig | instrumental/orig |
|-------|------|-------------|-------------------|
| M1 Inst_HQ_3 | C1–C4 (avg) | ~1.000 | ~0.003 |
| M2 Kim_Vocal_2 | C1–C4 (avg) | ~0.55 | ~0.55 |

### Interpretation (proxy, speech-heavy)

| Config | Isolation (speech out of bed) | Bed damage | Usable for EN replace bed? |
|--------|-------------------------------|------------|----------------------------|
| M1 UVR-MDX-NET-Inst_HQ_3 | Strong (almost all energy in Vocals) | **Severe** — Instrumental near silence | **No** |
| M2 Kim_Vocal_2 | Weak/partial (energy split ~50/50) | **High** residual speech likely in Instrumental | **No** |

## Negative findings (rejected settings)

1. **Rejected: UVR-MDX-NET-Inst_HQ_3 as deliverable bed path** — removes speech but destroys music/SFX bed on this proxy (same class of failure as Demucs `no_vocals` in AVL-5).  
2. **Rejected: Kim_Vocal_2 as clean isolation path** — does not produce a clean speech-free instrumental with usable bed; energy split indicates residual speech and/or bed bleed.  
3. **Rejected: relying on UVR/MDX alone for mixed documentary-style masters without stems** — neither config yields acceptable isolation **and** bed preservation on C1–C4 proxy.

## Comparison to AVL-5 (Demucs htdemucs)

| Approach | Speech attenuation in bed | Usable bed |
|----------|---------------------------|------------|
| Demucs htdemucs `no_vocals` | Strong (~2% residual energy) | No |
| UVR-MDX-NET-Inst_HQ_3 Instrumental | Strong (~0.3% residual energy) | No |
| Kim_Vocal_2 Instrumental | Weak/partial | No |

**U1 implication:** Separation series A negative findings accumulate — automatic vocal removal without usable bed on this material.

## Listen checklist

1. Play original → Instrumental for each model — residual French?  
2. Play Instrumental alone — music/SFX present or empty/damaged?  
3. Note metallic/phase artifacts on Vocals.

## Record location

| Artifact | Path |
|----------|------|
| This note | `docs/s1/uvr-mdx-vocal-isolation.md` |
| Samples | `assets/s1/uvr_mdx/` (gitignored) |
| Experiment log | `docs/experiment-log.md` |
