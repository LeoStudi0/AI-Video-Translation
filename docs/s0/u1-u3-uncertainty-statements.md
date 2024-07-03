# S0 — U1–U3 technological uncertainty statements

**YouTrack:** AVL-3  
**Sprint:** S0 - OTS Baseline  
**Owner:** Emil Karachun (draft)  
**Technical Direction:** Olivier Gingras-Audet (acceptance)  
**Status:** Draft complete — pending Technical Direction acceptance in YouTrack

## Purpose

Lock the three technological uncertainties that govern experimental work for AI-Driven Video Translation & Dubbing Pipeline (AVL). Aligns with Project Plan / Sprint Plan / Test Plan.

## Scope boundary

| In scope | Out of scope |
|----------|----------------|
| French → English translation and dubbing pipeline | **Character generation** (avatars, lip-sync character animation, generative characters) |
| Mixed-audio handling, ASR/diarization, TTS + timing, assembly | Routine editing polish unrelated to U1–U3 |
| System integration of those stages | Claiming OTS tools alone solve the mixed master |

**Confirmed:** Character generation is **out of scope** for this project.

---

## U1 — Mixed-audio separation / reconstruction

**Uncertainty statement**  
Can we attenuate or remove **dialogue** from a **mixed mono documentary master** (dialogue + music + SFX, no stems) while **preserving** music/SFX at acceptable quality for English replace?

**Why uncertain**  
OTS and stem-oriented tools assume clean vocals or dual-track/M&E. Overlay leaves French audible (see AVL-2). Mono 16 kHz (Leo baseline) / mixed beds lack centre-channel or stem cues.

**Primary sprints**  
S0–S2, continued S9  

**Working status (project baseline)**  
**Open** — acceptable automatic dialogue removal not achieved on the Leo mono master; delivery path = English **alternate track** over original mix.

**Success / fail signals**  
- Success: French dialogue attenuated enough for clean EN bed without destroying music/SFX  
- Fail (recorded): residual French, bed damage, metallic/phase artifacts → keep U1 open + alternate-track decision  

---

## U2 — Québécois ASR, diarization, and time alignment

**Uncertainty statement**  
Can we obtain **reliable transcription, speaker diarization, and time alignment** for **Québécois / informal French** across **~ten speakers**, good enough to drive block-level dubbing (not raw ASR → TTS)?

**Why uncertain**  
Models trained mainly on standard/European French degrade on joual, contractions, overlap, speech-over-music, and merges. Raw diarization misassigns speakers and timings.

**Primary sprints**  
S3–S4, continued S10  

**Working status (project baseline)**  
**Partially resolved** — primary ASR pass + multi-iteration corpus (target path: 254 → validated ~270 FR blocks, speaker table) with human-in-the-loop; not fully automatic.

**Success / fail signals**  
- Success: stable reference corpus + speaker table usable for TTS without unsafe raw dump  
- Fail: uncorrected ASR/diarization fed to TTS → wrong voice, bad windows, compounding errors  

---

## U3 — Cross-lingual TTS within fixed timing windows (+ system integration)

**Uncertainty statement**  
Can we generate **English TTS** that fits **fixed French timing windows** (speech flow / lip-sync timing knock-on) using **per-block adaptive control**, and integrate stages so end-to-end assembly does not silently fail?

**Why uncertain**  
EN duration rarely matches FR windows. Global speed changes are inadequate. System errors (drift, gain, collisions, wrong voice) compound at assembly.

**Primary sprints**  
S5–S6 (TTS + adaptive timing), S7 (system assembly), continued S10  

**Working status (project baseline)**  
**Partially resolved** — adaptive rate ~1.0×–1.25× path (e.g. 251/264 in tolerance, 13 accepted overflow on Leo evidence baseline); system failures documented at assembly.

**Success / fail signals**  
- Success: most blocks within tolerance; overflows flagged, not truncated silently  
- Fail: global-rate-only; unlogged overflow; assembly without lineage  

---

## System integration (cross-cutting)

Not a fourth numbered uncertainty, but explicit in AVL-3: stage errors **compound** at end-to-end assembly (S7). U1–U3 reductions must still be validated on a full alternate-track deliverable.

---

## Prioritization

Uncertainty reduction order: **U1 → U2 → U3 → system integration → evidence pack**.

---

## Technical Direction acceptance

| Role | Name | Decision | Date / evidence |
|------|------|----------|-----------------|
| Technical Direction (CEO / Architect) | Olivier Gingras-Audet | Accept / Reject | Record in YouTrack AVL-3 comment or move card to Done after Accept |
| Draft author | Emil Karachun | Ready for review | This document |

**Acceptance means:** U1–U3 wording above is agreed; character generation remains out of scope; sprint experiments map to these uncertainties.

### YouTrack action for Olivier

Comment on **AVL-3**: `Accepted: U1-U3 as in docs/s0/u1-u3-uncertainty-statements.md` then move card **To Verify → Done**.

---

## Record location

| Artifact | Path |
|----------|------|
| This statement | `docs/s0/u1-u3-uncertainty-statements.md` |
| Experiment log | `docs/experiment-log.md` |
| Related | AVL-1 characterization; AVL-2 OTS dual-language failure |
