# TTS rule lock (AVL-26)

**Status:** LOCKED  
**Date:** 2024-10-30  
**Approved by:** Olivier Gingras-Audet (Technical Direction)  
**Approved pack ID:** `corpus_pack_proxy_2024-10-30`

## Rule

**No bulk TTS** (and no bulk EN script lock) unless all of the following hold:

1. `corpus/manifest.json` → `approved_pack_id` equals `corpus_pack_proxy_2024-10-30` (or a later pack ID explicitly re-approved).
2. Generation inputs resolve to the selected pointers in that pack (v4 timing windows, FR SRT v2, validated speaker rows only).
3. Placeholder speaker-table rows (`validation_status=placeholder_leo_master`) are excluded.

## Allowed without bulk approval

- Single-block / lab TTS experiments with a note citing ticket + non-approved inputs.

## Change control

Any edit to selected SRT, speaker table validated rows, or timing windows requires a **new pack ID** and Technical Direction re-approval before bulk TTS resumes.
