# v2 language correction — review notes (AVL-21)

**Date recorded:** 2024-10-22  
**Reviewer:** Marie-Philippe Poulin Samson  
**Source:** `corpus/v1_raw_asr/` (seeded from AVL-15 primary pass)

## Scope

Correct Québécois wording, contractions, punctuation, and obvious omissions from raw ASR → produce **versioned transcript iteration 2**.

**Honesty:** Proxy media is standard FR learner narration, **not** authentic Québécois joual. EC-JV (joual vocabulary) had **no hits** on this pass; class remains open for Leo master.

## Corrections applied

| Block | Class | Change |
|-------|-------|--------|
| BLK_0001 | EC-CE | `Luca` → `Lucas` |
| BLK_0003 | EC-CE | `habituelles` → `habituels` |
| BLK_0003 | EC-OR | `1050` / `1000` → `1 050` / `1 000` |
| BLK_0005 | EC-CE | `aux banquiers` → `au banquier` |
| BLK_0006 | EC-OR | `1000` → `1 000` |

Machine log: `language_corrections.json`

## Explicitly deferred

| Item | Defer to |
|------|----------|
| Mid-phrase block cuts (`…je` / `affiche` / `Un` / `virement`) | **v4** timing/boundary |
| Speaker labels (all `SPEAKER_00`) | **v3** (expected on mono proxy) |
| True joual / multi-speaker Québécois lexicon | Leo master re-run |
| Hallucination check vs large-v3 C1 title string | Already rejected by using v1/`small` baseline |

## Exit criteria (AVL-19)

- [x] FR text linguistically acceptable for this proxy  
- [x] Glossary / change log filed  
- [ ] Promote to v3 only after speaker/split review  
