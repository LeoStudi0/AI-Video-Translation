#!/usr/bin/env python3
"""AVL-21 — build corpus v2 language correction from seeded v1."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from asr_srt_tools import Segment, segments_to_srt  # noqa: E402

CORRECTIONS = {
    "BLK_0001": (
        "Bonjour. Ça va ? Je m'appelle Lucas et j'ai 25 ans. "
        "Ce matin, comme tous les matins, je"
    ),
    "BLK_0002": (
        "regarde mon téléphone. Mais quelque chose est différent. "
        "Mon compte bancaire affiche"
    ),
    "BLK_0003": (
        "1 050 euros au lieu de mes 50 euros habituels. "
        "1 000 euros sont apparus pendant la nuit. D'abord,"
    ),
    "BLK_0004": (
        "je panique. Peut-être que c'est une erreur ? "
        "Je cours à la banque pour parler avec un employé."
    ),
    "BLK_0005": (
        "Excusez-moi, monsieur, je dis au banquier. "
        "Il y a un problème avec mon compte. Il vérifie sur"
    ),
    "BLK_0006": (
        "son ordinateur. Non, monsieur, tout est correct. "
        "Vous avez reçu un virement de 1 000 euros. Un"
    ),
    "BLK_0007": "virement ? De qui ?",
}

CHANGE_LOG = [
    {
        "block_id": "BLK_0001",
        "class": "EC-CE",
        "before": "Luca",
        "after": "Lucas",
        "note": "Proper name stabilization (OBS-04 / AVL-16 C1).",
    },
    {
        "block_id": "BLK_0003",
        "class": "EC-CE",
        "before": "habituelles",
        "after": "habituels",
        "note": "Agreement with euros (masculine).",
    },
    {
        "block_id": "BLK_0003",
        "class": "EC-OR",
        "before": "1050 / 1000",
        "after": "1 050 / 1 000",
        "note": "French numeral spacing.",
    },
    {
        "block_id": "BLK_0005",
        "class": "EC-CE",
        "before": "aux banquiers",
        "after": "au banquier",
        "note": "Singular teller (AVL-16 C4 preference).",
    },
    {
        "block_id": "BLK_0006",
        "class": "EC-OR",
        "before": "1000",
        "after": "1 000",
        "note": "Consistent numeral spacing.",
    },
]


def main() -> int:
    v1 = json.loads(
        (ROOT / "corpus" / "v1_raw_asr" / "segments.json").read_text(encoding="utf-8")
    )
    raw = v1["segments"]
    out_segs: list[Segment] = []
    for s in raw:
        bid = s["id"]
        out_segs.append(
            Segment(
                id=bid,
                index=s["index"],
                start_s=s["start_s"],
                end_s=s["end_s"],
                text=CORRECTIONS.get(bid, s["text"]),
                speaker=s.get("speaker"),
                source="corpus/v2_language_correction",
            )
        )

    v2_dir = ROOT / "corpus" / "v2_language_correction"
    payload = {
        "version": "v2_language_correction",
        "promoted_from": "v1_raw_asr",
        "segment_count": len(out_segs),
        "segments": [x.to_row() for x in out_segs],
    }
    (v2_dir / "segments.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (v2_dir / "fr.srt").write_text(segments_to_srt(out_segs), encoding="utf-8")
    (v2_dir / "language_corrections.json").write_text(
        json.dumps({"ticket": "AVL-21", "changes": CHANGE_LOG}, ensure_ascii=False, indent=2)
        + "\n",
        encoding="utf-8",
    )
    manifest = {
        "version": "v2_language_correction",
        "promoted_from": "v1_raw_asr",
        "date_recorded": "2024-10-22",
        "purpose": "language correction",
        "ticket": "AVL-21",
        "owner": "Marie-Philippe Poulin Samson",
        "source_media": "assets/source/proxy_fr_youtube_short_story.mp4",
        "asr_model_or_tool": "human_language_pass",
        "segment_count": len(out_segs),
        "status": "complete",
        "notes": (
            "Proxy FR learner narration — not true Québécois joual. "
            "Speaker/timing passes deferred to v3/v4. Mid-phrase cuts left for v4."
        ),
    }
    (v2_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"v2 written: {len(out_segs)} blocks, {len(CHANGE_LOG)} logged changes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
