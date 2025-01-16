# S7 — Freeze: Advancements 1–3 transferable knowledge statements

**YouTrack:** AVL-42  
**Sprint:** S7 - Assembly (13–24 Jan 2025)  
**Date recorded:** 2025-01-16  
**Owner / Technical Direction:** Olivier Gingras-Audet (`olivier-leo-studio`)  
**Status:** **Frozen** — transferable knowledge statements locked for evidence pack / close-out  
**Scope:** Statements grounded in the proxy practice trail (and Leo-aligned logs where noted). Not a claim that Leo master end-to-end is closed.

## Purpose

Write and **freeze** transferable knowledge for:

1. **Advancement 1** — Separation limits (U1)  
2. **Advancement 2** — Corpus / validation method (U2)  
3. **Advancement 3** — Adaptive timing bounds (U3)

Include **negative findings**. Do **not** invent labour-savings, cost-reduction, or productivity % claims.

## Freeze rules

| Allowed | Forbidden |
|---------|-----------|
| Technical limits, methods, caps, reject registers, partial-resolution status | Labour-hours saved / FTE replaced / “X% faster dubbing” |
| Honest negative results (failed tools, residual speech, overflows) | Claiming U1/U2/U3 Closed on this freeze alone |
| Proxy vs Leo scope labels | Rewriting prior Evidence Gates (AVL-12/13/26/38) |

Machine lock: `docs/s7/advancements_1_3_freeze_2025-01-16.json`

---

## Advancement 1 — Separation limits (transferable)

**Knowledge statement (frozen)**

> On a mixed mono / dual-mono documentary-style master (dialogue + music + SFX, **no stems**), **acceptable automatic dialogue removal was not achieved** without **material music/SFX bed damage**. Stem separators and centre/EQ/gate reconstruction trade **residual French intelligibility** against an **empty or destroyed bed**. The transferable delivery architecture is therefore **English as an alternate audio track over the original French mix**, not French-bed replace. **U1 remains Open.**

### Positive / transferable method

| Item | Frozen content |
|------|----------------|
| Failure-mode catalog | FM-RF, FM-MP, FM-ML, FM-SX, FM-EB, FM-BL (`docs/s1/separation-failure-mode-library.md`) |
| Decision architecture | Alternate EN track over original mix (AVL-12) |
| Evidence discipline | Retain rejected configs; never claim “clean separation” without usable bed |

### Negative findings (retained)

| ID | Finding | Evidence |
|----|---------|----------|
| N1.1 | OTS overlay leaves French audible under EN (dual-language) | AVL-2 |
| N1.2 | Demucs htdemucs `no_vocals` → empty/unusable bed | AVL-5 |
| N1.3 | UVR Inst_HQ_3 Instrumental → bed destroyed | AVL-6 |
| N1.4 | Kim_Vocal_2 Instrumental → residual speech / bleed | AVL-6 |
| N1.5 | Centre-sub / EQ / gate recombine → empty bed **or** residual FR | AVL-9/10 |
| N1.6 | Tradeoff: low residual FR ↔ unusable bed (no accepted config) | AVL-10 |
| N1.7 | System QC still hears residual FR under EN windows (expected under alternate-track) | AVL-41 |

### Status after freeze

| Field | Value |
|-------|--------|
| U1 | **Open** (continuity S9) |
| Separation “solved” claim | **Forbidden** |

---

## Advancement 2 — Corpus / validation method (transferable)

**Knowledge statement (frozen)**

> Reliable block-level dubbing corpus for informal / Québécois-adjacent French is obtained by a **versioned human-in-the-loop path**: raw ASR → language correction → speaker/split correction → timing/boundary correction → FR SRT + speaker table, with an **Evidence Gate** that **locks one approved corpus pack** before bulk TTS. **Automation alone is unsafe** for bulk generation. **U2 remains Partially resolved** (proxy path demonstrated; Leo ~270-block / ~10-speaker reliability still open).

### Positive / transferable method

| Step | Frozen practice |
|------|-----------------|
| Iteration ladder | v1 raw ASR → v2 language → v3 speaker/split → v4 timing/boundary |
| FR SRT | Prefer finalized line-break / cue version (proxy: FR SRT v2) |
| Speaker table | TTS mapping only from `validation_status=validated_*` rows |
| Gate lock | Pack ID + pointers; **no bulk TTS** until approved (`corpus_pack_proxy_2024-10-30`) |
| Re-approval | Corpus file changes require a new pack / re-sign-off (no silent swap) |

### Negative findings (retained)

| ID | Finding | Evidence |
|----|---------|----------|
| N2.1 | Raw ASR (v1) is not TTS-ready | S3/S4 corpus trail |
| N2.2 | Unvalidated / placeholder speaker rows must not drive voice map | AVL-25 / TTS lock |
| N2.3 | Diarization / merge / speech-over-music errors require human correction | U2 statement; S3 path |
| N2.4 | Claiming full Québécois 270×10 automation is forbidden on this evidence | AVL-26 |

### Status after freeze

| Field | Value |
|-------|--------|
| U2 | **Partially resolved** |
| Approved pack (proxy) | `corpus_pack_proxy_2024-10-30` |
| Bulk TTS without approved pack | **Forbidden** |

---

## Advancement 3 — Adaptive timing bounds (transferable)

**Knowledge statement (frozen)**

> English TTS does **not** reliably fit fixed French timing windows under a **global fixed rate**. Transferable control is **per-block adaptive rate** in **[1.0×, 1.25×]** with a listening-locked automatic ceiling of **1.25×**. When **required compression > 25%**, rate adaptation alone is **unreliable** — use overflow fallbacks (shorter translation / split-combine / alt settings) and retain an **overflow flag**; **never silent-truncate**. Evidence-aligned log: **251 within / 13 accepted overflow / 0 silent truncation** (264 rows). **U3 remains Partially resolved.**

### Positive / transferable bounds

| Bound | Frozen value | Source |
|-------|--------------|--------|
| Automatic rate band | 1.0×–1.25× | AVL-34/35 |
| Max automatic rate | **1.25×** (listening grid through 1.35× showed degradation above 1.25×) | AVL-35 |
| Compression reliability | `required_compression ≤ 0.25` may attempt rate; **>0.25 unreliable** | AVL-38 |
| Safety margin | `available_window_ms = tts_window_ms × (1 − 0.02)` | AVL-34 |
| Overflow discipline | Flag + residual retained; no silent truncation | AVL-36/37 |
| Rate log snapshot | 251 within / 13 overflow | AVL-37 |

### Negative findings (retained)

| ID | Finding | Evidence |
|----|---------|----------|
| N3.1 | Global fixed rate rejected as insufficient | AVL-32 |
| N3.2 | Rates above 1.25× degrade cadence / intelligibility / identity | AVL-35 |
| N3.3 | Some blocks still overflow after 1.25× (proxy BLK_0007/0008; 13 in 264-row log) | AVL-36/37 |
| N3.4 | Shorter translation is preferred overflow path but needs linguistic re-sign-off before bulk | AVL-36 |
| N3.5 | Assembly QC: overflow spill past window remains audible as timing spill (not a silent fix) | AVL-41 |

### Status after freeze

| Field | Value |
|-------|--------|
| U3 | **Partially resolved** |
| Automatic rate > 1.25× as production default | **Forbidden** |
| Silent truncation | **Forbidden** |
| “Timing solved / zero overflow on Leo” | **Forbidden** |

---

## Cross-advancement summary (frozen)

| Advancement | Topic | Working status | Core transferable bound / method |
|-------------|-------|----------------|----------------------------------|
| **A1** | Separation limits | U1 **Open** | Alternate EN track; no clean bed replace |
| **A2** | Corpus / validation | U2 **Partial** | Versioned HITL + approved pack before bulk TTS |
| **A3** | Adaptive timing | U3 **Partial** | ≤1.25× auto; >25% compression → overflow path |

## Explicit non-claims (labour / commercial)

This freeze **does not** assert:

- Hours saved vs traditional dubbing  
- Headcount or cost reduction  
- Commercial readiness of a full Leo ~17 min / ~270-block product path  
- Closure of U1, U2, or U3

Those topics, if needed later, require separate quantified evidence — not these statements.

## Acceptance

| Role | Name | Decision | Date |
|------|------|----------|------|
| Technical Direction | Olivier Gingras-Audet | **Freeze / Accept** Advancements 1–3 as written | 2025-01-16 |

YouTrack: Comment `Frozen: Advancements 1-3 knowledge statements as in docs/s7/advancements-1-3-knowledge-freeze.md` then Done.

## Record location

| Artifact | Path |
|----------|------|
| This freeze | `docs/s7/advancements-1-3-knowledge-freeze.md` |
| Machine lock | `docs/s7/advancements_1_3_freeze_2025-01-16.json` |
| Upstream gates | AVL-12, AVL-13, AVL-26, AVL-38 |
| U1–U3 statements | `docs/s0/u1-u3-uncertainty-statements.md` |
