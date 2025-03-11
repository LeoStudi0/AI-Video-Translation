# S9 — Higher-quality U1 test masters (stereo / stem-available)

**YouTrack:** AVL-52  
**Sprint:** S9 - U1 Continuity (10–21 Mar 2025)  
**Date recorded:** 2025-03-11  
**Owner / Technical Direction:** Olivier Gingras-Audet (`olivier-leo-studio`)  
**Status:** Complete — masters selected/prepared; source differences documented; rights labeled  
**Registry:** `corpus/u1_continuity/u1_test_masters_2025-03-11.json`  
**Rebuild:** `python scripts/prepare_u1_continuity_masters.py`  
**Gate:** Does **not** rewrite AVL-12 mono separation conclusion

## Purpose

Identify **stereo / multichannel or stem-available** test material (with rights notes) to compare against the **mono 16 kHz** baseline. Document source differences for H-U1-S9-01…03.

## Baseline (must preserve)

| Field | Value |
|-------|--------|
| Track A context | Leo documentary-shaped **mono 16 kHz**, no stems (AVL-1 / AVL-12) |
| U1 status | **Open** — alternate-track delivery locked for that class |
| Forbidden | Claiming mono bed-replace “solved” because stereo/stems look better |

---

## Selected masters (S9)

| Master ID | Class | Rate / ch | Stems | Path |
|-----------|-------|-----------|-------|------|
| **TM_BASE_MONO16** | Leo-shaped baseline | 16 kHz mono | No | `assets/s9/u1_masters/TM_BASE_MONO16/proxy_leo_shaped_mono_16k.wav` |
| **TM_STEREO_MIX** | Stereo mixed, no stems | 44.1 kHz stereo | No | `assets/s9/u1_masters/TM_STEREO_MIX/proxy_stereo_44100.wav` |
| **TM_STEM_AVAILABLE** | Stem-available (estimated) | 44.1 kHz stems | **Yes** | `assets/s9/u1_masters/TM_STEM_AVAILABLE/<clip>/` |

### Not selected this card

| Master ID | Reason |
|-----------|--------|
| **TM_LEO_DOC_DEFERRED** | True Leo ~17:17 documentary master not re-exported here; remains Track A context only |

---

## Rights

| Master | Rights status | Note |
|--------|---------------|------|
| TM_BASE_MONO16 | Project proxy derivative | Internal R&D; derived from S0 proxy MP4 |
| TM_STEREO_MIX | Project proxy practice | YouTube FR learner short — vault / R&D only; not a production license claim |
| TM_STEM_AVAILABLE | Algorithmic derivative | Demucs htdemucs estimates from same proxy — **not** production stems |
| TM_LEO_DOC_DEFERRED | Leo Studio owned (deferred) | Not packaged in this card |

All selected assets are **for internal project comparison**. Do not treat as cleared commercial stems.

---

## Source differences vs mono 16 kHz baseline

| Field | TM_BASE_MONO16 | TM_STEREO_MIX | TM_STEM_AVAILABLE |
|-------|----------------|---------------|-------------------|
| Channels | 1 | 2 | Stems + stereo remix |
| Sample rate | **16000 Hz** | **44100 Hz** | **44100 Hz** |
| Stems available | No | No | **Yes** (vocals + instrumental bed) |
| Spatial / centre cues | None (mono) | L/R possible | Explicit vocal vs bed |
| Origin | Proxy downmix+resample | Proxy native stereo extract | Demucs from S1 clips C1–C4 |
| Relation to Leo master | Shape-matched | Higher channel/rate class | Stem class (estimated) |

### Stem pack contents (C1–C4)

For each clip under `assets/s9/u1_masters/TM_STEM_AVAILABLE/`:

| File | Role |
|------|------|
| `stem_vocals.wav` | Estimated dialogue/vocals |
| `stem_instrumental_bed.wav` | Estimated bed (`no_vocals`) |
| `remix_stereo_from_stems.wav` | Remixed listen reference |

---

## How these feed S9 tests

| Hypothesis | Use |
|------------|-----|
| H-U1-S9-01 | Compare attenuation / bed damage on **TM_STEREO_MIX** and **TM_STEM_AVAILABLE** vs **TM_BASE_MONO16** |
| H-U1-S9-02 | Re-run best prior configs on selected higher-quality classes |
| H-U1-S9-03 | Any status move to Partial applies only to the **new material class** — mono gate stays |

Pre-test gate:

```bash
python scripts/check_u1_continuity_ready.py
python scripts/prepare_u1_continuity_masters.py
```

---

## Acceptance

| Role | Name | Decision | Date |
|------|------|----------|------|
| Technical Direction | Olivier Gingras-Audet | **Select** TM_BASE_MONO16 + TM_STEREO_MIX + TM_STEM_AVAILABLE for S9 U1 continuity | 2025-03-11 |

YouTrack: Comment `Selected: U1 continuity masters TM_BASE_MONO16 / TM_STEREO_MIX / TM_STEM_AVAILABLE — docs/s9/u1-higher-quality-test-masters.md` then Done.

## Record location

| Artifact | Path |
|----------|------|
| This note | `docs/s9/u1-higher-quality-test-masters.md` |
| Registry JSON | `corpus/u1_continuity/u1_test_masters_2025-03-11.json` |
| Media root | `assets/s9/u1_masters/` |
| Builder | `scripts/prepare_u1_continuity_masters.py` |
