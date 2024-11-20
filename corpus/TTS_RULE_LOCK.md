# TTS rule lock (AVL-26 + AVL-29)

**Status:** LOCKED  
**Date:** 2024-10-30 (pack); linguistic clause 2024-11-20  
**Approved by:** Olivier Gingras-Audet (Technical Direction)  
**Linguistic Reviewer:** Marie-Philippe Poulin Samson  
**Approved pack ID:** `corpus_pack_proxy_2024-10-30`

## Rule

**No bulk TTS** (and no bulk EN script lock) unless all of the following hold:

1. `corpus/manifest.json` → `approved_pack_id` equals `corpus_pack_proxy_2024-10-30` (or a later pack ID explicitly re-approved).
2. Generation inputs resolve to the selected pointers in that pack (v4 timing windows, FR SRT v2, validated speaker rows only).
3. Placeholder speaker-table rows (`validation_status=placeholder_leo_master`) are excluded.
4. **(AVL-29)** Linguistic Reviewer sign-off on English is `status=approved` for the selected EN script/SRT (`corpus/en/linguistic_signoff_*.json`). Placeholder Leo EN rows are not covered by that approval.

## Allowed without bulk approval

- Single-block / lab TTS experiments with a note citing ticket + non-approved inputs.
- Lab runs may use `python scripts/check_tts_gate.py --skip-linguistic` only when not generating bulk TTS.

## Change control

Any edit to selected SRT, speaker table validated rows, or timing windows requires a **new pack ID** and Technical Direction re-approval before bulk TTS resumes.

Any edit to approved EN script or EN SRT validated cues **revokes** linguistic sign-off until a new AVL-29 review is recorded.
