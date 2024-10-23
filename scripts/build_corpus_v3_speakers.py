#!/usr/bin/env python3
"""AVL-22 — build corpus v3 speaker reassignment and splits from v2."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from asr_srt_tools import Segment, segments_to_srt  # noqa: E402

# Proxy practice: only 2 active speakers. SPEAKER_02..09 reserved for Leo (~10).
SPEAKER_REGISTRY = [
    {
        "speaker_id": "SPEAKER_00",
        "display_name": "Lucas",
        "role": "narrateur_protagoniste",
        "status": "active_proxy",
    },
    {
        "speaker_id": "SPEAKER_01",
        "display_name": "Employe_banque",
        "role": "employe_guichet",
        "status": "active_proxy",
    },
    *[
        {
            "speaker_id": f"SPEAKER_{i:02d}",
            "display_name": None,
            "role": "reserved_leo_documentary",
            "status": "unassigned_proxy",
        }
        for i in range(2, 10)
    ],
]

# Manual split / reassignment (timings estimated for dialogue turns; v4 may refine).
V3_SEGMENTS = [
    {
        "id": "BLK_0001",
        "from": ["BLK_0001"],
        "start_s": 4.22,
        "end_s": 13.88,
        "speaker": "SPEAKER_00",
        "text": (
            "Bonjour. Ça va ? Je m'appelle Lucas et j'ai 25 ans. "
            "Ce matin, comme tous les matins, je"
        ),
        "action": "keep_reassign",
    },
    {
        "id": "BLK_0002",
        "from": ["BLK_0002"],
        "start_s": 13.88,
        "end_s": 20.64,
        "speaker": "SPEAKER_00",
        "text": (
            "regarde mon téléphone. Mais quelque chose est différent. "
            "Mon compte bancaire affiche"
        ),
        "action": "keep_reassign",
    },
    {
        "id": "BLK_0003",
        "from": ["BLK_0003"],
        "start_s": 20.64,
        "end_s": 30.36,
        "speaker": "SPEAKER_00",
        "text": (
            "1 050 euros au lieu de mes 50 euros habituels. "
            "1 000 euros sont apparus pendant la nuit. D'abord,"
        ),
        "action": "keep_reassign",
    },
    {
        "id": "BLK_0004",
        "from": ["BLK_0004"],
        "start_s": 30.52,
        "end_s": 38.56,
        "speaker": "SPEAKER_00",
        "text": (
            "je panique. Peut-être que c'est une erreur ? "
            "Je cours à la banque pour parler avec un employé."
        ),
        "action": "keep_reassign",
    },
    {
        "id": "BLK_0005",
        "from": ["BLK_0005"],
        "start_s": 39.66,
        "end_s": 46.80,
        "speaker": "SPEAKER_00",
        "text": "Excusez-moi, monsieur. Il y a un problème avec mon compte.",
        "action": "split_drop_stage_direction",
        "note": "Removed narrative 'je dis au banquier'; trimmed trailing 'Il vérifie sur'.",
    },
    {
        "id": "BLK_0006",
        "from": ["BLK_0005", "BLK_0006"],
        "start_s": 46.80,
        "end_s": 50.80,
        "speaker": "SPEAKER_00",
        "text": "Il vérifie sur son ordinateur.",
        "action": "merge_split_narration",
        "note": "Narration bridge formerly merged with employee dialogue.",
    },
    {
        "id": "BLK_0007",
        "from": ["BLK_0006"],
        "start_s": 50.80,
        "end_s": 56.60,
        "speaker": "SPEAKER_01",
        "text": (
            "Non, monsieur, tout est correct. "
            "Vous avez reçu un virement de 1 000 euros."
        ),
        "action": "split_reassign_employee",
        "note": "Bank employee turn extracted from merged BLK_0006.",
    },
    {
        "id": "BLK_0008",
        "from": ["BLK_0006", "BLK_0007"],
        "start_s": 56.60,
        "end_s": 59.74,
        "speaker": "SPEAKER_00",
        "text": "Un virement ? De qui ?",
        "action": "merge_split_lucas_question",
        "note": "Joined orphan 'Un' with following question.",
    },
]


def main() -> int:
    out_dir = ROOT / "corpus" / "v3_speaker_split_correction"
    segs: list[Segment] = []
    split_log = []
    for i, row in enumerate(V3_SEGMENTS, start=1):
        segs.append(
            Segment(
                id=row["id"],
                index=i,
                start_s=row["start_s"],
                end_s=row["end_s"],
                text=row["text"],
                speaker=row["speaker"],
                source="corpus/v3_speaker_split_correction",
            )
        )
        split_log.append(
            {
                "block_id": row["id"],
                "from_v2_blocks": row["from"],
                "action": row["action"],
                "speaker": row["speaker"],
                "note": row.get("note", ""),
            }
        )

    payload = {
        "version": "v3_speaker_split_correction",
        "promoted_from": "v2_language_correction",
        "ticket": "AVL-22",
        "segment_count": len(segs),
        "segments": [s.to_row() for s in segs],
    }
    (out_dir / "segments.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (out_dir / "fr.srt").write_text(segments_to_srt(segs), encoding="utf-8")

    speaker_table = {
        "version": "v3_speaker_split_correction",
        "ticket": "AVL-22",
        "date_recorded": "2024-10-23",
        "target_speaker_slots": 10,
        "active_on_proxy": 2,
        "scope_note": (
            "Proxy learner clip has two diegetic voices (Lucas + bank employee). "
            "SPEAKER_02–09 reserved for Leo Québécois documentary (~10 speakers)."
        ),
        "registry": SPEAKER_REGISTRY,
        "columns": ["block_id", "speaker_id", "display_name", "start_s", "end_s", "notes"],
        "rows": [
            {
                "block_id": s.id,
                "speaker_id": s.speaker,
                "display_name": next(
                    r["display_name"]
                    for r in SPEAKER_REGISTRY
                    if r["speaker_id"] == s.speaker
                ),
                "start_s": s.start_s,
                "end_s": s.end_s,
                "notes": next(
                    (x["note"] for x in split_log if x["block_id"] == s.id),
                    "",
                ),
            }
            for s in segs
        ],
    }
    (out_dir / "speaker_table.json").write_text(
        json.dumps(speaker_table, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (out_dir / "split_reassign_log.json").write_text(
        json.dumps(
            {"ticket": "AVL-22", "promoted_from": "v2_language_correction", "ops": split_log},
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    mapping_notes = """# Speaker mapping notes (AVL-22)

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
"""
    (out_dir / "speaker_mapping_notes.md").write_text(mapping_notes, encoding="utf-8")

    manifest = {
        "version": "v3_speaker_split_correction",
        "promoted_from": "v2_language_correction",
        "date_recorded": "2024-10-23",
        "purpose": "speaker/split correction",
        "ticket": "AVL-22",
        "owner": "Marie-Philippe Poulin Samson",
        "source_media": "assets/source/proxy_fr_youtube_short_story.mp4",
        "asr_model_or_tool": "human_speaker_pass",
        "segment_count": len(segs),
        "active_speakers": 2,
        "reserved_speaker_slots": 8,
        "status": "complete",
        "notes": (
            "Proxy: 2 active speakers of 10 reserved slots. "
            "Split boundaries provisional pending v4 timing pass."
        ),
    }
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"v3 written: {len(segs)} blocks; active speakers=2 / slots=10")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
