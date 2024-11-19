#!/usr/bin/env python3
"""
AVL-28 — Prepare English script + corrected English SRT (269 scaffold).

Produce/align English from approved French corpus pack
(corpus_pack_proxy_2024-10-30 → FR SRT v2 + v4 blocks).

Proxy practice: 20 EN cues / 8 EN blocks validated.
Leo documentary target: 269 EN SRT blocks (one less than FR ~270).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE = "2024-11-19"
LEO_TARGET_BLOCKS = 269
APPROVED_PACK = "corpus_pack_proxy_2024-10-30"
FR_SRT = ROOT / "corpus" / "srt" / "fr_v2_2024-10-25.srt"
V4 = ROOT / "corpus" / "v4_timing_boundary_correction" / "segments.json"
MANIFEST = ROOT / "corpus" / "manifest.json"
OUT_SRT = ROOT / "corpus" / "srt"
OUT_EN = ROOT / "corpus" / "en"

# Cue-aligned EN (same count/order as FR v2). Timecodes taken from FR SRT.
EN_CUES = [
    "Hello.",
    "How are you?",
    "My name is Lucas and I'm 25 years old.",
    "This morning, like every morning, I",
    "look at my phone.",
    "But something is different.",
    "My bank account shows",
    "1,050 euros instead of my usual\n50 euros.",
    "1,000 euros appeared overnight.",
    "At first,",
    "I panic.",
    "Maybe it's a mistake?",
    "I run to the bank to talk to an\nemployee.",
    "Excuse me, sir.",
    "There's a problem with my account.",
    "He checks on his computer.",
    "No, sir, everything is correct.",
    "You received a transfer of 1,000 euros.",
    "A transfer?",
    "From whom?",
]

# Block-level EN (one string per v4 block), for script / TTS planning.
EN_BLOCKS = {
    "BLK_0001": (
        "Hello. How are you? My name is Lucas and I'm 25 years old. "
        "This morning, like every morning, I"
    ),
    "BLK_0002": "look at my phone. But something is different. My bank account shows",
    "BLK_0003": (
        "1,050 euros instead of my usual 50 euros. "
        "1,000 euros appeared overnight. At first,"
    ),
    "BLK_0004": (
        "I panic. Maybe it's a mistake? "
        "I run to the bank to talk to an employee."
    ),
    "BLK_0005": "Excuse me, sir. There's a problem with my account.",
    "BLK_0006": "He checks on his computer.",
    "BLK_0007": "No, sir, everything is correct. You received a transfer of 1,000 euros.",
    "BLK_0008": "A transfer? From whom?",
}


def parse_fr_srt(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    chunks = re.split(r"\n\s*\n", text.strip())
    cues = []
    for chunk in chunks:
        lines = [ln for ln in chunk.splitlines() if ln.strip()]
        if len(lines) < 3:
            continue
        idx = int(lines[0].strip())
        start_s, end_s = lines[1].split("-->")
        start_s, end_s = start_s.strip(), end_s.strip()
        body = "\n".join(lines[2:])
        m = re.match(r"\[([^|\]]+)\|([^\]]+)\]\s*(.*)", body, re.S)
        if m:
            speaker, block_id, rest = m.group(1), m.group(2), m.group(3).strip()
        else:
            speaker, block_id, rest = None, None, body
        cues.append(
            {
                "index": idx,
                "start": start_s,
                "end": end_s,
                "speaker": speaker,
                "block_id": block_id,
                "fr_text": rest,
            }
        )
    return cues


def render_en_srt(cues: list[dict], en_texts: list[str]) -> str:
    blocks = []
    for c, en in zip(cues, en_texts):
        body = en
        tags = []
        if c.get("speaker"):
            tags.append(c["speaker"])
        if c.get("block_id"):
            tags.append(c["block_id"])
        if tags:
            tag = "[" + "|".join(tags) + "]"
            body = f"{tag} {body}" if "\n" not in body else f"{tag}\n{body}"
        blocks.append(f"{c['index']}\n{c['start']} --> {c['end']}\n{body}\n")
    return "\n".join(blocks).rstrip() + "\n"


def main() -> int:
    OUT_SRT.mkdir(parents=True, exist_ok=True)
    OUT_EN.mkdir(parents=True, exist_ok=True)

    fr_cues = parse_fr_srt(FR_SRT)
    if len(fr_cues) != len(EN_CUES):
        raise SystemExit(
            f"EN cue count {len(EN_CUES)} != FR v2 cue count {len(fr_cues)}"
        )

    en_srt = render_en_srt(fr_cues, EN_CUES)
    srt_name = f"en_v1_{DATE}.srt"
    srt_path = OUT_SRT / srt_name
    srt_path.write_text(en_srt, encoding="utf-8")
    (OUT_SRT / "en_v1_latest.srt").write_text(en_srt, encoding="utf-8")

    v4 = json.loads(V4.read_text(encoding="utf-8"))["segments"]
    script_blocks = []
    for s in v4:
        bid = s["id"]
        script_blocks.append(
            {
                "block_id": bid,
                "speaker": s.get("speaker"),
                "start_s": s["start_s"],
                "end_s": s["end_s"],
                "source_fr": s["text"],
                "en_text": EN_BLOCKS[bid],
                "validation_status": "validated_proxy",
            }
        )

    script = {
        "ticket": "AVL-28",
        "date_recorded": DATE,
        "owner": "Marie-Philippe Poulin Samson",
        "approved_pack_id": APPROVED_PACK,
        "source_fr_srt": str(FR_SRT.relative_to(ROOT)).replace("\\", "/"),
        "source_v4_segments": str(V4.relative_to(ROOT)).replace("\\", "/"),
        "leo_target_en_blocks": LEO_TARGET_BLOCKS,
        "proxy_validated_blocks": len(script_blocks),
        "proxy_validated_srt_cues": len(EN_CUES),
        "note": (
            "English produced from approved French corpus pack. "
            f"Proxy has {len(script_blocks)} blocks / {len(EN_CUES)} SRT cues; "
            f"Leo master target remains {LEO_TARGET_BLOCKS} EN SRT blocks."
        ),
        "blocks": script_blocks,
    }
    script_path = OUT_EN / f"en_script_v1_{DATE}.json"
    script_path.write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT_EN / "en_script_v1_latest.json").write_text(
        json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # 269-row SRT scaffold (cue-level for Leo target; proxy fills first N)
    scaffold_rows = []
    for i, (c, en) in enumerate(zip(fr_cues, EN_CUES), start=1):
        scaffold_rows.append(
            {
                "row": i,
                "cue_index": c["index"],
                "block_id": c["block_id"],
                "speaker": c["speaker"],
                "start": c["start"],
                "end": c["end"],
                "en_text": en.replace("\n", " "),
                "fr_text": c["fr_text"].replace("\n", " "),
                "validation_status": "validated_proxy",
                "source_pack_id": APPROVED_PACK,
            }
        )
    for i in range(len(scaffold_rows) + 1, LEO_TARGET_BLOCKS + 1):
        scaffold_rows.append(
            {
                "row": i,
                "cue_index": i,
                "block_id": None,
                "speaker": None,
                "start": None,
                "end": None,
                "en_text": None,
                "fr_text": None,
                "validation_status": "placeholder_leo_master",
                "source_pack_id": APPROVED_PACK,
            }
        )

    scaffold = {
        "ticket": "AVL-28",
        "date_recorded": DATE,
        "owner": "Marie-Philippe Poulin Samson",
        "approved_pack_id": APPROVED_PACK,
        "leo_target_en_blocks": LEO_TARGET_BLOCKS,
        "validated_count": len(EN_CUES),
        "placeholder_count": LEO_TARGET_BLOCKS - len(EN_CUES),
        "working_en_srt": str(srt_path.relative_to(ROOT)).replace("\\", "/"),
        "source_fr_srt": str(FR_SRT.relative_to(ROOT)).replace("\\", "/"),
        "note": (
            "269-row EN SRT scaffold linked to approved FR pack. "
            "Only validated_proxy rows are TTS-ready; placeholders excluded."
        ),
        "rows": scaffold_rows,
    }
    scaffold_path = OUT_EN / f"en_srt_269_{DATE}.json"
    scaffold_path.write_text(
        json.dumps(scaffold, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (OUT_EN / "en_srt_269_latest.json").write_text(
        json.dumps(scaffold, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Update SRT index if present
    index_path = OUT_SRT / "index.json"
    index = {}
    if index_path.exists():
        index = json.loads(index_path.read_text(encoding="utf-8"))
    index["en_v1"] = {
        "path": str(srt_path.relative_to(ROOT)).replace("\\", "/"),
        "date_recorded": DATE,
        "ticket": "AVL-28",
        "cue_count": len(EN_CUES),
        "aligned_to": str(FR_SRT.relative_to(ROOT)).replace("\\", "/"),
        "approved_pack_id": APPROVED_PACK,
        "leo_target_blocks": LEO_TARGET_BLOCKS,
    }
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Point manifest at EN artifacts (pack ID unchanged — EN derived from approved FR)
    if MANIFEST.exists():
        man = json.loads(MANIFEST.read_text(encoding="utf-8"))
        man["selected_en_srt"] = str(srt_path.relative_to(ROOT)).replace("\\", "/")
        man["selected_en_script"] = str(script_path.relative_to(ROOT)).replace("\\", "/")
        man["selected_en_srt_269"] = str(scaffold_path.relative_to(ROOT)).replace("\\", "/")
        man["en_leo_target_blocks"] = LEO_TARGET_BLOCKS
        man["en_proxy_validated_cues"] = len(EN_CUES)
        MANIFEST.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Wrote {srt_path.relative_to(ROOT)} ({len(EN_CUES)} cues)")
    print(f"Wrote {script_path.relative_to(ROOT)} ({len(script_blocks)} blocks)")
    print(
        f"Wrote {scaffold_path.relative_to(ROOT)} "
        f"({LEO_TARGET_BLOCKS} rows: {len(EN_CUES)} validated + "
        f"{LEO_TARGET_BLOCKS - len(EN_CUES)} placeholders)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
