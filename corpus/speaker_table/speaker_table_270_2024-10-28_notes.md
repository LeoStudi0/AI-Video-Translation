# Validated speaker table notes (AVL-25)

**Date recorded:** 2024-10-28  
**Owner:** Marie-Philippe Poulin Samson  

## Deliverable shape

| Requirement | This pack |
|-------------|-----------|
| 270 rows | **Yes** (8 validated + 262 Leo placeholders) |
| Ten speakers | **Yes** (registry SPEAKER_00–09) |
| Fully validated 270 attributions | **No** — proxy only has 2 diegetic voices / 8 blocks |

## Validated proxy speakers

| speaker_id | Display name | Blocks |
|------------|--------------|--------|
| SPEAKER_00 | Lucas | BLK_0001–0006, BLK_0008 |
| SPEAKER_01 | Employe_banque | BLK_0007 |
| SPEAKER_02–09 | — | Reserved / unassigned |

## Correction notes (misattributes / splits)

See `correction_notes` in JSON and CN-01…CN-05 above (from AVL-22/23).

## Rule

Placeholder rows (`validation_status=placeholder_leo_master`) must **not** feed TTS or EN script lock.
