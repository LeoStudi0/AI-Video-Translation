# AVL-28 — English script and corrected English SRT (269)

**Date recorded:** 2024-11-19  
**Sprint:** S5 - TTS Linguistic (18–29 Nov 2024)  
**Owner:** Marie-Philippe Poulin Samson  
**Source pack:** `corpus_pack_proxy_2024-10-30` (AVL-26)

## Goal

Produce/align an English script from the approved French corpus. Create a corrected English SRT aligned by timecode. Keep version linkage to the approved source transcript. Target scaffold size: **269** EN blocks (Leo documentary).

## Inputs (approved pack)

| Artifact | Path |
|----------|------|
| FR SRT v2 | `corpus/srt/fr_v2_2024-10-25.srt` |
| v4 segments / windows | `corpus/v4_timing_boundary_correction/` |
| Pack ID | `corpus_pack_proxy_2024-10-30` |

## Outputs

| Artifact | Path | Count |
|----------|------|-------|
| Working EN SRT v1 | `corpus/srt/en_v1_2024-11-19.srt` | 20 cues (proxy) |
| EN block script | `corpus/en/en_script_v1_2024-11-19.json` | 8 blocks |
| EN SRT 269 scaffold | `corpus/en/en_srt_269_2024-11-19.json` | 20 validated + 249 placeholders |

## Alignment rules

1. **Timecodes** copied from FR SRT v2 (same start/end per cue index).
2. **Linkage tags** preserved: `[SPEAKER_xx|BLK_yyyy]` on each cue.
3. **EN text** is a human corrected translation of approved FR (not raw machine dump).
4. **Placeholders** (`validation_status=placeholder_leo_master`) are structural only — excluded from bulk TTS (same rule family as AVL-26).

## Honesty note

Proxy practice media yields **8** FR/EN blocks and **20** SRT cues. The **269** figure is the Leo master EN SRT target (one less than FR ~270). Full 269 corrected cues require Leo master corpus; until then only validated proxy rows are TTS-ready.

## Rebuild

```bash
python scripts/build_en_script_srt.py
```

## Version linkage

- `approved_pack_id` on script + scaffold + SRT index → `corpus_pack_proxy_2024-10-30`
- `corpus/manifest.json` → `selected_en_srt`, `selected_en_script`, `selected_en_srt_269`
