# Close-out — Assumptions Register status sheet (A-xx final)

**YouTrack:** AVL-65  
**Sprint:** Close-out (5 May – 30 Jun 2025)  
**Date recorded:** 2025-05-08  
**Owner / Compliance:** Daphne Messier (`daphne-leo-studio`)  
**Status:** **Final** — each A-xx = Validated / Revised / Removed / Still working  
**Prior sweep (immutable):** AVL-47 / `docs/s8/assumptions-register-sweep.md` (2025-02-12)  
**Machine snapshot:** `corpus/closeout/assumptions_register_final_2025-05-08.json`  
**Latest pointer:** `corpus/closeout/assumptions_register_final_latest.json`  
**Verify:** `python scripts/check_assumptions_register_final.py`  
**Close-out pack:** stored with freeze / checklist / FY tag evidence under `docs/closeout/` + `corpus/closeout/`

## Purpose

Finalize the Assumptions Register status sheet for the close-out pack. Every **A-xx** carries exactly one of:

| Status | Meaning |
|--------|---------|
| **Validated** | Confirmed by dated experiment / gate; safe to cite as evidence-aligned |
| **Revised** | Original working value replaced by measured / locked alternative |
| **Removed** | Withdrawn; must not be used in freeze narrative |
| **Still working** | Placeholder or unvalidated — **do not treat as final** |

## Finalization rules

- S8 sweep (AVL-47) remains the historical control pass; this sheet is the **Close-out final**.  
- S9/S10 continuity **reaffirms** Validated / Revised rows; it does **not** upgrade Still working rows without new locked evidence.  
- Placeholders stay **labeled**.  
- Labour-savings / costing % remain **Still working**.  
- **Removed** count remains **0** — no A-xx withdrawn; superseded figures live under **Revised**.

## Summary counts (final)

| Status | Count |
|--------|-------|
| Validated | 9 |
| Revised | 4 |
| Removed | 0 |
| Still working | 5 |
| **Total** | **18** (A-01…A-18) |

Note: S8 sweep text summarized 8/5; the enumerated A-xx rows were already **9 Validated / 4 Revised**. This final sheet uses the **enumerated** counts.

---

## Status sheet (final)

| ID | Working assumption (as planned) | Final status | Evidence / disposition (Close-out) |
|----|----------------------------------|--------------|-------------------------------------|
| **A-01** | Stem/OTS tools can attenuate dialogue on mixed mono without destroying music/SFX bed | **Revised** | Falsified on proxy (AVL-5/6/9/10). EN alternate track locked (AVL-12). S9 continuity retains U1 **Open**; mono gate preserved (AVL-55). Do **not** cite successful bed-replace. |
| **A-02** | Listening targets: residual dialogue ~−18 dB; music/SFX within ~3 dB broadband | **Still working** | Listening aids only. Formal numeric pass thresholds **not** locked (AVL-10; unchanged through Close-out). **Placeholder — not final QC criteria.** |
| **A-03** | Whisper large-v3 is a meaningful comparison baseline vs primary ASR | **Validated** | Comparison run (AVL-16). Baseline **exists**; not “always better.” |
| **A-04** | Placeholder ASR / correction-rate figures (e.g. working ~28–32% class) | **Still working** | Taxonomy WA / A-04. S10 embeddings/dialect aids (AVL-57) do **not** finalize Leo correction %. **Not final claim metric.** |
| **A-05** | Speaker reassignment / split-merge correction counts (working) | **Still working** | Proxy v3 process exists (AVL-22). Leo-scale **counts** remain placeholder. HITL retained (AVL-57 / AVL-61). |
| **A-06** | Boundary / timing correction vs picture is required before TTS windows | **Validated** | v4 + `timing_windows.json` (AVL-23); corpus pack (AVL-26). |
| **A-07** | Initial overflow working figure **89/264** | **Revised** | **Do not cite 89.** Proxy initial **2/8** (AVL-32); post-adaptive **251 within / 13 overflow** (AVL-37); S10 reaffirms typology (AVL-61). |
| **A-08** | Timing tolerance ≤150 ms late or ≤5% of window | **Still working** | Not locked as Evidence Gate criterion. QC uses other warns (AVL-41). **Placeholder.** |
| **A-09** | Intelligibility / identity degrade above **1.25×**; keep 1.25× max automatic | **Validated** | Listening grid + rate cap lock (AVL-35). **Reconfirmed** Close-out trail (AVL-60). |
| **A-10** | Unresolved overflow blocks have documentable characteristics | **Validated** | Fallbacks + 13-overflow log (AVL-36/37); QC spill (AVL-41); S10 duration-aware class (AVL-59); continuity report (AVL-61). |
| **A-11** | ~**12** structured separation/reconstruction iterations | **Revised** | Cite **I01–I09 (9)**, not ~12 (AVL-11). |
| **A-12** | Custom Python/FFmpeg orchestration bridges stages | **Validated** | Scripts across S1–S10 + Close-out gates; FY tag `fy2024-2025-pipeline-v1.0` (AVL-64). |
| **A-13** | Reference corpus uses four iteration purposes (raw → language → speaker/split → timing) | **Validated** | v1–v4 + corpus pack (AVL-21–26); S10 corpus method reaffirmed (AVL-61). |
| **A-14** | `rate = gen_dur / (window − 100 ms)`; clamp 1.0–1.25 | **Revised** | Implemented as `available = window × (1 − 0.02)` then clamp (AVL-34). Cite **2% margin**, not fixed 100 ms. |
| **A-15** | Overflow fallbacks: shorter translation → split/combine → silence trim → alt voice → flag | **Validated** | AVL-36 path; length-constrained EN (AVL-58); duration-aware TTS on overflow class (AVL-59). |
| **A-16** | Voice map: MELINA→nova, FEMALE→sage, MALE→echo, SOURCE→original | **Validated** | Profiles + map locked (AVL-30). |
| **A-17** | Personnel participation / SR&ED allocation narrative (costing %) | **Still working** | Planning placeholders until timesheet reconstruction. **Not final** for claim filing. |
| **A-18** | Required compression **>25%** → rate adaptation unreliable | **Validated** | Timing pack rule (AVL-38); S10 >25% stress fail-closed (AVL-59). |

---

## Placeholders that must stay labeled (final)

| ID | Label to retain |
|----|-----------------|
| A-02 | Listening targets −18 dB / ±3 dB — working aids only |
| A-04 | ASR correction % — working only |
| A-05 | Leo-scale correction counts — working only |
| A-08 | 150 ms / 5% timing tolerance — working only |
| A-17 | Costing / participation % — working only |
| A-07 (legacy) | Historical “89/264” — **superseded** (Revised); do not cite |

## Forbidden after this final sheet

- Citing **A-07 = 89/264** as project outcome  
- Citing **A-11 = ~12 iterations** (use I01–I09)  
- Citing **A-14 = fixed 100 ms** safety (use 2% margin)  
- Citing **A-01** as successful bed replace  
- Treating **Still working** rows as freeze-ready facts  
- Claiming any A-xx was **Removed** when status is Revised/Still working  

## Delta vs S8 sweep (AVL-47)

| Change type | Detail |
|-------------|--------|
| Status flips | **None** — each A-xx status unchanged vs AVL-47 enumerated rows |
| Count correction | Summary table corrected to **9 / 4 / 0 / 5** (was miscounted 8 / 5 in S8 header) |
| Evidence refresh | A-01, A-04, A-05, A-07, A-09, A-10, A-12, A-13, A-15, A-18 cite S9/S10 / Close-out tickets |
| Pack location | Final sheet stored under **close-out pack** (`docs/closeout/`, `corpus/closeout/`) |

## Linked close-out pack

| Artifact | Path |
|----------|------|
| Freeze bug triage (AVL-62) | `docs/closeout/remaining-open-bugs-triage.md` |
| Final docs checklist (AVL-63) | `docs/closeout/final-documentation-checklist-signoff.md` |
| FY pipeline tag (AVL-64) | `docs/closeout/fy-pipeline-gitea-release.md` |
| This status sheet (AVL-65) | `docs/closeout/assumptions-register-status-sheet-final.md` |
| S8 prior sweep | `docs/s8/assumptions-register-sweep.md` |

## Acceptance

| Role | Name | Decision | Date |
|------|------|----------|------|
| Compliance / records | Daphne Messier | **Final** — A-01…A-18 status sheet complete; stored with close-out pack | 2025-05-08 |

YouTrack: Comment `Finalized: Assumptions Register A-01..A-18 status sheet — docs/closeout/assumptions-register-status-sheet-final.md` then Done.

## Record location

| Artifact | Path |
|----------|------|
| This final sheet | `docs/closeout/assumptions-register-status-sheet-final.md` |
| Machine JSON | `corpus/closeout/assumptions_register_final_2025-05-08.json` |
| Latest pointer | `corpus/closeout/assumptions_register_final_latest.json` |
| Prior S8 sweep | `docs/s8/assumptions-register-sweep.md` |
