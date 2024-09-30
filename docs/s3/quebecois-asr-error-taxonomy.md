# S3 — Québécois ASR error taxonomy

**YouTrack:** AVL-17  
**Sprint:** S3 - ASR Diarization (23 Sep–4 Oct 2024)  
**Date recorded:** 2024-09-30  
**Owner:** Marie-Philippe Poulin Samson (`marie-philippe-leo-studio`) — Linguistic Review  
**Status:** Complete — taxonomy defined; proxy examples attached; Leo master validation still required  
**Depends on:** AVL-15 primary ASR archive, AVL-16 large-v3 comparison

## Purpose

Categorize ASR/diarization failures relevant to Québécois documentary material: joual vocabulary, contractions/elisions, rapid speech, overlaps, speech-over-music, speaker merge/misassign, timing drift. Document why raw automation is **unsafe for direct TTS**.

## Scope honesty

| Layer | What we have |
|-------|----------------|
| Evidence base | Proxy FR learner clip + C1–C4 (AVL-15/16) — **not** Leo Québécois master |
| Taxonomy | Designed for **Québécois / multi-speaker doc** risk (U2) |
| Proxy observed | Standard FR narration issues + model artifacts (hallucination, morphology, segmentation) |
| Leo expected | Joual, multi-speaker merge/misassign, true overlaps — **needs validation** on master |

Machine-readable copy: `docs/s3/asr/quebecois-asr-error-taxonomy.json`

---

## Error classes

### EC-JV — Joual / regional vocabulary

| Field | Content |
|-------|---------|
| Definition | Lexemes, calques, or spellings typical of Québec informal French (joual) mistranscribed as European FR near-neighbors or dropped. |
| Examples (expected on Leo) | *icitte*, *pantoute*, *asteure*, *fait que*, *char*, *magasiner*, anglicisms in FR phonology |
| Proxy observed | **Not evidenced** — proxy is learner / standard FR narration |
| TTS risk | Wrong EN translation seed; wrong speaker tone; invented meaning |
| Severity | High on Leo master |
| Validation | Tag in S4 human FR corpus pass |

### EC-CE — Contractions / elisions / clitics

| Field | Content |
|-------|---------|
| Definition | Reduced forms (`j'`, `t'`, `y'a`, `chu`, `tsé`) split, fused, or expanded incorrectly by ASR. |
| Proxy observed | Clitic splitting noise (`m` + `'appelle`); name instability **Luca** vs **Lucas** across small vs windowed primary; morphology **apparus** vs **apparues** (AVL-16 C3) |
| TTS risk | Broken EN phrasing; unnatural prosody if literal; gender/number errors propagate to translation |
| Severity | Medium–High |
| Validation | Diff primary vs large-v3 vs human FR SRT |

### EC-RS — Rapid speech

| Field | Content |
|-------|---------|
| Definition | Fast turns cause word drops, merges, or low-confidence tokens. |
| Proxy observed | Low word probability on openers (e.g. “Bonjour.” ~0.17 in AVL-15); long segments spanning multiple sentences |
| TTS risk | Missing content in EN block; under-timed or over-dense TTS |
| Severity | Medium |
| Validation | Flag segments with mean word prob &lt; 0.5 or long duration/token ratio |

### EC-OV — Overlaps / simultaneous speech

| Field | Content |
|-------|---------|
| Definition | Two+ speakers overlapping; ASR collapses to one stream or garbles both. |
| Proxy observed | **Weak** — C3 labeled “overlapping” but proxy is largely single-narrator (AVL-4 honesty note) |
| TTS risk | Wrong words attributed; impossible timing for one EN voice |
| Severity | High on Leo (~10 speakers) |
| Validation | Picture + headphone review on Leo overlap clips |

### EC-SM — Speech-over-music / bed bleed

| Field | Content |
|-------|---------|
| Definition | Music/SFX bias transcript (insertions, deletions) or truncate speech. |
| Proxy observed | C2 category weak on proxy; C4 orthography/number style diffs (`mille` vs `1000`) under “SFX” label |
| Linked finding | U1 open — bed cannot be cleaned without dialogue damage (S1–S2) |
| TTS risk | ASR errors + residual FR in bed if alternate-track not used → dual-language failure (AVL-2) |
| Severity | High in mix; Medium on clean proxy narration |
| Validation | Compare ASR on full mix vs vocal stem if ever available |

### EC-SP — Speaker merge / misassign

| Field | Content |
|-------|---------|
| Definition | Diarization merges two people into one label, splits one person, or swaps labels. |
| Proxy observed | Entire primary pass → **SPEAKER_00** only (expected for mono narrator; diarizer is MFCC clustering substitute, not production diarize) |
| Leo expected | Cross-talk among ~10 speakers; merge across cuts |
| TTS risk | **Wrong EN voice mapping** — catastrophic for dubbing |
| Severity | Critical |
| Validation | 270-row speaker table (S4); never TTS without approved speaker ID |

### EC-TD — Timing drift / boundary error

| Field | Content |
|-------|---------|
| Definition | Segment start/end wrong vs picture/audio; mid-phrase cuts; window misalignment when slicing full-file ASR into clips. |
| Proxy observed | AVL-16: primary-window vs clip-native large-v3 mean seq ratio **0.65** (boundaries cross clip cuts); C1 large-v3 collapsed to 1 bad segment |
| TTS risk | EN block does not fit FR window → overflow / gaps (U3) |
| Severity | High |
| Validation | Drift tables (upcoming measurement scripts); S4 timecode correction |

### EC-HA — Hallucination / meta-insertion (cross-cutting)

| Field | Content |
|-------|---------|
| Definition | Model invents text not in audio (titles, channel slogans, language-course framing). |
| Proxy observed | AVL-16 **C1 large-v3**: “Une petite histoire française pour les débutants.” vs story opening on `small` |
| TTS risk | Entire EN block fabricated |
| Severity | Critical when present |
| Validation | Listening spot-check every model upgrade |

### EC-OR — Orthography / numeral / punctuation style

| Field | Content |
|-------|---------|
| Definition | Semantically near-equivalent but different surface form (`1000`/`mille`, quotes, capitalization). |
| Proxy observed | AVL-16 C4: banquier(s), 1000 vs mille, dialogue quoting |
| TTS risk | Usually low for meaning; can affect number reading and pause behavior in TTS |
| Severity | Low–Medium |
| Validation | Normalize before EN translation lock |

---

## Why raw ASR output is unsafe for direct TTS

Raw automation must **not** feed TTS without human corpus gates. Reasons:

1. **Wrong words → wrong English** — Joual/CE/RS/OV/HA errors become EN script errors; TTS will confidently speak them.
2. **Wrong speaker → wrong voice** — EC-SP: speaker merge/misassign maps the wrong voice identity to a block (unrecoverable in assembly without re-gen).
3. **Wrong timing → fit failure** — EC-TD: EN duration targeting uses FR windows; bad boundaries create overflow/gap cascades (U3).
4. **Hallucinations** — EC-HA: models may invent entire phrases (C1 large-v3); TTS would publish fiction.
5. **Mix context** — EC-SM + open U1: residual FR on bed or dual-language overlay if assembly ignores alternate-track decision.
6. **No linguistic sign-off** — Québécois tone/register needs reviewer approval (this role) before EN lock.
7. **Metric gap** — Placeholder correction-rate figures (project A-04) are **working labels only** until measured on validated corpus — do not treat raw WER as “good enough for TTS.”

**Rule:** TTS only from an **approved corpus version** (S4 gate): corrected FR text + speaker IDs + timecodes.

---

## Observed instance log (proxy practice)

| ID | Class | Source | Note |
|----|-------|--------|------|
| OBS-01 | EC-HA | AVL-16 C1 large-v3 | Title/meta hallucination vs story text on small |
| OBS-02 | EC-CE | AVL-16 C3 | apparus / apparues |
| OBS-03 | EC-OR | AVL-16 C4 | mille / 1000; banquier(s); quote insertion |
| OBS-04 | EC-CE | AVL-15 seg1 | Luca vs Lucas naming instability across runs/windows |
| OBS-05 | EC-TD | AVL-16 summary | Primary-window vs clip-native disagreement (mean seq 0.65) |
| OBS-06 | EC-SP | AVL-15 | Single SPEAKER_00 — no multi-speaker stress tested |
| OBS-07 | EC-JV | — | **Not observed** on proxy; keep class for Leo |
| OBS-08 | EC-OV | C3 label | Category placeholder; true overlap not confirmed on proxy |

---

## Review checklist (linguistic)

- [ ] On Leo master: tag ≥1 example per EC-JV, EC-OV, EC-SP  
- [ ] Reject any TTS batch whose FR source ≠ approved corpus version  
- [ ] Prefer human FR over large-v3 when EC-HA suspected  
- [ ] Record corrected tokens for joual glossary feed-forward  

## Artifacts

| Artifact | Path |
|----------|------|
| This note | `docs/s3/quebecois-asr-error-taxonomy.md` |
| JSON taxonomy | `docs/s3/asr/quebecois-asr-error-taxonomy.json` |
| Primary ASR | AVL-15 archive / `docs/s3/asr/primary_pass_summary.json` |
| Model comparison | AVL-16 / `docs/s3/whisper-large-v3-comparison.md` |
