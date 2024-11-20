# AVL-29 — Linguistic Reviewer sign-off (English)

**Date recorded:** 2024-11-20  
**Sprint:** S5 - TTS Linguistic (18–29 Nov 2024)  
**Reviewer:** Marie-Philippe Poulin Samson (Linguistic Review)  
**Ticket:** AVL-29  
**Reviewed artifacts:** `corpus/en/en_script_v1_2024-11-19.json`, `corpus/srt/en_v1_2024-11-19.srt`  
**Source pack:** `corpus_pack_proxy_2024-10-30`  
**Source FR:** `corpus/srt/fr_v2_2024-10-25.srt` / v4 blocks

## Scope

Québécois-to-English review of **validated proxy dialogue blocks** only (8 blocks / 20 SRT cues). Placeholder Leo rows (249) are **out of scope** and remain excluded from bulk TTS.

Criteria: **accuracy**, **tone**, **cultural fit**.

## Block review

| Block | Speaker | Accuracy | Tone | Cultural fit | Decision | Notes |
|-------|---------|----------|------|--------------|----------|-------|
| BLK_0001 | SPEAKER_00 (Lucas) | Pass | Pass | Pass | **Approve** | « Ça va ? » → “How are you?” fits learner EN; greeting register OK. |
| BLK_0002 | SPEAKER_00 | Pass | Pass | Pass | **Approve** | Phone / account reveal; present tense retained for timing. |
| BLK_0003 | SPEAKER_00 | Pass | Pass | Pass | **Approve** | Numerals 1,050 / 1,000; **euros kept** (source currency; not CAD localization). |
| BLK_0004 | SPEAKER_00 | Pass | Pass | Pass | **Approve** | “I panic” mirrors « je panique »; bank-run beat clear. |
| BLK_0005 | SPEAKER_00 | Pass | Pass | Pass | **Approve** | « monsieur » → “sir” appropriate for bank address. |
| BLK_0006 | SPEAKER_00 (narration) | Pass | Pass | Pass | **Approve** | Third-person bridge retained; not spoken bank dialogue. |
| BLK_0007 | SPEAKER_01 (bank) | Pass | Pass | Pass | **Approve** | « virement » → “transfer” (bank wire sense); formal employee tone OK. |
| BLK_0008 | SPEAKER_00 | Pass | Pass | Pass | **Approve** | Short reaction cues; “From whom?” matches « De qui ? ». |

## Cue-level spot checks (EN SRT v1)

- Tags `[SPEAKER_xx|BLK_yyyy]` preserved; timecodes unchanged vs FR v2.
- No Joual calques or false friends in the 20 cues.
- No EN that would invent plot beyond approved FR.

## Sign-off

| Field | Value |
|-------|-------|
| Status | **APPROVED** |
| Applies to | Validated proxy EN script + EN SRT v1 cues linked to pack `corpus_pack_proxy_2024-10-30` |
| Does **not** approve | Placeholder Leo EN rows; any EN not linked to this pack / script version |
| Machine record | `corpus/en/linguistic_signoff_2024-11-20.json` |
| Gate | Bulk TTS blocked unless this sign-off is `approved` (`scripts/check_tts_gate.py`) |

**Signed:** Marie-Philippe Poulin Samson — 2024-11-20

## Change control

Any edit to approved EN script or EN SRT v1 validated cues **revokes** this sign-off until a new AVL-29-class review is recorded. Pack Technical Direction lock (AVL-26) still applies independently.
