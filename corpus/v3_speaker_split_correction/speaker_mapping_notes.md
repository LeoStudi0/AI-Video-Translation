# Speaker mapping notes (AVL-22)

**Date recorded:** 2024-10-23  
**Reviewer:** Marie-Philippe Poulin Samson  

## Validated table (proxy)

| speaker_id | Display name | Role | Proxy status |
|------------|--------------|------|--------------|
| SPEAKER_00 | Lucas | Narrateur / protagoniste | Active |
| SPEAKER_01 | Employe_banque | Employé au guichet | Active |
| SPEAKER_02–09 | — | Reserved for Leo ~10-speaker doc | Unassigned |

## Reassignment / splits

1. Extracted bank-employee dialogue from merged v2 `BLK_0006` → new `BLK_0007` (`SPEAKER_01`).
2. Narration bridge `Il vérifie sur son ordinateur.` → `BLK_0006` (`SPEAKER_00`).
3. Joined orphan `Un` + `virement ? De qui ?` → `BLK_0008` (`SPEAKER_00`).
4. Dropped stage-direction `je dis au banquier` from Lucas address turn.

## Honest limits

- Card text targets **ten speakers**; this proxy only supports **two** diegetic voices.
- Boundary times for splits are **manual estimates** — refine in **v4** with drift tools + picture.
- Do not TTS with unassigned SPEAKER_02–09.
