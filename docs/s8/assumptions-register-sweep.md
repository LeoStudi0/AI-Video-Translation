# S8 — Assumptions Register sweep (A-xx)

**YouTrack:** AVL-47  
**Sprint:** S8 - Evidence Pack (10–21 Feb 2025)  
**Date recorded:** 2025-02-12  
**Owner:** Marie-Philippe Poulin Samson (`marie-philippe-leo-studio`) — linguistic / governance review  
**Status:** Complete — A-01…A-18 swept; placeholders remain labeled  
**Machine index:** `docs/s8/assumptions_register_sweep_2025-02-12.json`  
**Sources:** Sprint Plan v1.1 / Project Plan v1.0 / Test Plan v1.0 A-xx references + repo evidence trail

## Purpose

Review Assumptions Register items (**A-xx**). Mark each:

| Status | Meaning |
|--------|---------|
| **Validated** | Confirmed by dated experiment / gate; safe to cite as evidence-aligned |
| **Revised** | Original working value replaced by measured / locked alternative |
| **Removed** | Withdrawn; must not be used in freeze narrative |
| **Still working** | Placeholder or unvalidated — **do not treat as final** |

## Sweep rules

- Keep placeholders **labeled**.  
- Do **not** treat unvalidated values as final.  
- Labour-savings / costing % remain **Still working** unless separately reconstructed from timesheets.  
- Close-out may re-sweep; this is the **S8** control pass.

## Summary counts

| Status | Count |
|--------|-------|
| Validated | 8 |
| Revised | 5 |
| Removed | 0 |
| Still working | 5 |
| **Total** | **18** (A-01…A-18) |

---

## Register (swept)

| ID | Working assumption (as planned) | Sweep status | Evidence / disposition |
|----|----------------------------------|--------------|-------------------------|
| **A-01** | Stem/OTS tools can attenuate dialogue on mixed mono without destroying music/SFX bed (tool inventory to validate) | **Revised** | Hypothesis **falsified** on proxy (AVL-5/6/9/10). Rejected-tool register retained (AVL-13). Delivery path locked to **EN alternate track** (AVL-12). Tool paths indexed — do **not** cite “successful separation.” |
| **A-02** | Listening targets: residual dialogue ~−18 dB vs original vocal; music/SFX within ~3 dB broadband | **Still working** | Used as listening aids only. Formal numeric pass thresholds **not** locked. Tradeoff (residual FR vs bed damage) documented instead (AVL-10). **Placeholder — do not cite as final QC criteria.** |
| **A-03** | Whisper large-v3 is a meaningful comparison baseline vs primary ASR | **Validated** | Comparison run on C1–C4 (AVL-16). Results mixed (C1 large-v3 title hallucination); baseline **exists**. Does **not** validate “large-v3 always better.” |
| **A-04** | Placeholder ASR / correction-rate figures (e.g. working ~28–32% class) | **Still working** | Explicitly labeled in taxonomy (WA / A-04). **Not recalculated as final % on Leo master.** Do not cite as claim metric. |
| **A-05** | Speaker reassignment / split-merge correction counts (working) | **Still working** | v3 speaker/split process **Validated** on proxy (AVL-22). Leo-scale correction **counts** remain placeholder. Do not treat count figures as final. |
| **A-06** | Boundary / timing correction vs picture is required before TTS windows | **Validated** | v4 timing/boundary + `timing_windows.json` (AVL-23); corpus pack gate (AVL-26). |
| **A-07** | Initial overflow working figure **89/264** | **Revised** | **Do not cite 89.** Proxy measured overflow **2/8** (AVL-32). Evidence-aligned post-adaptive log: **251 within / 13 accepted overflow** (AVL-37). Working 89 remains unlabeled historical placeholder only. |
| **A-08** | Timing tolerance ≤150 ms late or ≤5% of window | **Still working** | Not locked as formal Evidence Gate criterion. System QC used other warns (spill 50 ms; cumulative residual 200 ms) (AVL-41). **Placeholder — validate before citing as pass/fail.** |
| **A-09** | Intelligibility / identity degrade above **1.25×**; keep 1.25× max automatic | **Validated** | Listening grid through 1.35×; rate cap lock (AVL-35). |
| **A-10** | Unresolved overflow blocks have documentable characteristics | **Validated** | Overflow fallback tests (AVL-36); 13-overflow log (AVL-37); QC spill findings (AVL-41). |
| **A-11** | ~**12** structured separation/reconstruction iterations | **Revised** | Indexed structured iterations **I01–I09** (9), not 12 (AVL-11). Cite **9** / iteration log, not “~12.” |
| **A-12** | Custom Python/FFmpeg orchestration bridges stages (not only manual tool chaining) | **Validated** | Scripts present across S1–S7 (`separation_orchestrate`, ASR/SRT, TTS, adaptive rate, assemble, QC, checklist). |
| **A-13** | Reference corpus uses four iteration purposes (raw → language → speaker/split → timing) | **Validated** | v1–v4 + corpus pack (AVL-21–26). |
| **A-14** | `rate = gen_dur / (window − 100 ms)`; clamp 1.0–1.25 | **Revised** | Implemented as `available = window × (1 − 0.02)` then clamp (AVL-34). Fixed **100 ms** margin **not** used. Cite proportional 2% margin + code. |
| **A-15** | Overflow fallbacks: shorter translation → split/combine → silence trim → alt voice/settings → flag | **Validated** | Overflow fallback tests (AVL-36); shorter_translation recommended for proxy overflow pair. |
| **A-16** | Voice map: MELINA→nova, FEMALE→sage, MALE→echo, SOURCE→original | **Validated** | Profiles + map locked (AVL-30). Proxy SPEAKER_00/01 → MALE→echo. |
| **A-17** | Personnel participation / SR&ED allocation narrative (costing %) | **Still working** | Indicative % in planning docs are **placeholders** until timesheet/commit reconstruction. **Not final** for claim filing. |
| **A-18** | Required compression **>25%** → rate adaptation unreliable | **Validated** | Timing pack Evidence Gate + compression rule lock (AVL-38). |

---

## Placeholders that must stay labeled

| ID | Label to retain |
|----|-----------------|
| A-02 | Listening targets −18 dB / ±3 dB — working aids only |
| A-04 | ASR correction % — working only |
| A-05 | Leo-scale correction counts — working only |
| A-08 | 150 ms / 5% timing tolerance — working only |
| A-17 | Costing / participation % — working only |
| A-07 (legacy) | Historical “89/264” — **superseded**; do not cite |

## Forbidden after this sweep

- Citing **A-07 = 89/264** as project outcome  
- Citing **A-11 = ~12 iterations** (use I01–I09)  
- Citing **A-14 = fixed 100 ms** safety (use 2% margin)  
- Citing **A-01** as successful bed replace  
- Treating **Still working** rows as freeze-ready facts  

## Linked evidence packs

| Pack | Path |
|------|------|
| Docs checklist (AVL-46) | `docs/s8/project-documentation-checklist.md` |
| Separation pack | `docs/s2/separation-pack-evidence-gate.md` |
| Corpus pack | `docs/s4/corpus-pack-evidence-gate.md` |
| Timing pack | `docs/s6/timing-pack-evidence-gate.md` |
| Advancements freeze | `docs/s7/advancements-1-3-knowledge-freeze.md` |

## Acceptance

| Role | Name | Decision | Date |
|------|------|----------|------|
| Linguistic / governance sweep | Marie-Philippe Poulin Samson | **Complete** — A-xx statuses recorded; placeholders labeled | 2025-02-12 |

YouTrack: Comment `Swept: Assumptions Register A-01..A-18 — docs/s8/assumptions-register-sweep.md` then Done.

## Record location

| Artifact | Path |
|----------|------|
| This sweep | `docs/s8/assumptions-register-sweep.md` |
| Machine JSON | `docs/s8/assumptions_register_sweep_2025-02-12.json` |
| Latest pointer | `corpus/evidence/assumptions_register_sweep_latest.json` |
