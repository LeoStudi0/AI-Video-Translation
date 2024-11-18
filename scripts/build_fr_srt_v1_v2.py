#!/usr/bin/env python3
"""
AVL-24 — Produce dated French SRT v1 and v2 from corrected corpus (v4).

v1: one cue per validated corpus block (consolidated corrected transcript).
v2: finalize line breaks / sub-cue timecodes within each block window for TTS/readability.

Leo documentary target remains ~270 blocks; proxy practice yields far fewer cues.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from asr_srt_tools import seconds_to_srt  # noqa: E402

DATE = "2024-10-25"
LEO_TARGET_BLOCKS = 270
OUT = ROOT / "corpus" / "srt"
V4_SEGMENTS = ROOT / "corpus" / "v4_timing_boundary_correction" / "segments.json"


def split_sentences(text: str) -> list[str]:
    text = text.strip()
    if not text:
        return []
    # Split on sentence end punctuation; keep abbreviations simple for this proxy
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if p.strip()]


def wrap_lines(text: str, max_chars: int = 42, max_lines: int = 2) -> str:
    words = text.split()
    if not words:
        return text
    lines: list[str] = []
    cur: list[str] = []
    for w in words:
        trial = (" ".join(cur + [w])).strip()
        if cur and len(trial) > max_chars and len(lines) < max_lines - 1:
            lines.append(" ".join(cur))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(" ".join(cur))
    if len(lines) > max_lines:
        head = lines[: max_lines - 1]
        tail = " ".join(lines[max_lines - 1 :])
        lines = head + [tail]
    return "\n".join(lines)


def render_srt(cues: list[dict], include_speaker: bool) -> str:
    blocks = []
    for i, c in enumerate(cues, start=1):
        body = c["text"]
        tags = []
        if include_speaker and c.get("speaker"):
            tags.append(c["speaker"])
        if c.get("block_id"):
            tags.append(c["block_id"])
        if tags:
            tag = "[" + "|".join(tags) + "]"
            body = f"{tag} {body}" if "\n" not in body else f"{tag}\n{body}"
        blocks.append(
            f"{i}\n{seconds_to_srt(c['start_s'])} --> {seconds_to_srt(c['end_s'])}\n{body}\n"
        )
    return "\n".join(blocks).rstrip() + "\n"


def build_v1(segments: list[dict]) -> list[dict]:
    cues = []
    for s in segments:
        cues.append(
            {
                "cue_id": s["id"],
                "block_id": s["id"],
                "speaker": s.get("speaker"),
                "start_s": s["start_s"],
                "end_s": s["end_s"],
                "text": s["text"],
                "line_break_mode": "block",
            }
        )
    return cues


def build_v2(segments: list[dict]) -> list[dict]:
    """Finalize: sentence sub-cues with proportional times inside each block window."""
    cues = []
    n = 0
    for s in segments:
        sentences = split_sentences(s["text"])
        if not sentences:
            sentences = [s["text"]]
        start = float(s["start_s"])
        end = float(s["end_s"])
        dur = max(0.001, end - start)
        weights = [max(1, len(x)) for x in sentences]
        total_w = sum(weights)
        t0 = start
        for i, sent in enumerate(sentences):
            frac = weights[i] / total_w
            t1 = end if i == len(sentences) - 1 else t0 + dur * frac
            n += 1
            cues.append(
                {
                    "cue_id": f"CUE_{n:04d}",
                    "block_id": s["id"],
                    "speaker": s.get("speaker"),
                    "start_s": round(t0, 3),
                    "end_s": round(t1, 3),
                    "text": wrap_lines(sent),
                    "line_break_mode": "sentence_wrap_42x2",
                }
            )
            t0 = t1
    return cues


def main() -> int:
    data = json.loads(V4_SEGMENTS.read_text(encoding="utf-8"))
    segments = data["segments"]
    OUT.mkdir(parents=True, exist_ok=True)

    v1_cues = build_v1(segments)
    v2_cues = build_v2(segments)

    v1_name = f"fr_v1_{DATE}.srt"
    v2_name = f"fr_v2_{DATE}.srt"
    v1_path = OUT / v1_name
    v2_path = OUT / v2_name
    v1_path.write_text(render_srt(v1_cues, include_speaker=True), encoding="utf-8")
    v2_path.write_text(render_srt(v2_cues, include_speaker=True), encoding="utf-8")

    # Also store undated "latest" pointers for tooling convenience
    (OUT / "fr_v1_latest.srt").write_text(v1_path.read_text(encoding="utf-8"), encoding="utf-8")
    (OUT / "fr_v2_latest.srt").write_text(v2_path.read_text(encoding="utf-8"), encoding="utf-8")

    def manifest(version: str, path: Path, cues: list[dict]) -> dict:
        return {
            "ticket": "AVL-24",
            "version": version,
            "date_recorded": DATE,
            "owner": "Emil Karachun",
            "file": str(path.relative_to(ROOT)).replace("\\", "/"),
            "source_corpus": "corpus/v4_timing_boundary_correction",
            "cue_count": len(cues),
            "unique_block_ids": sorted({c["block_id"] for c in cues}),
            "leo_target_blocks": LEO_TARGET_BLOCKS,
            "meets_leo_target": len(cues) == LEO_TARGET_BLOCKS,
            "scope": "proxy_practice",
            "notes": (
                f"Proxy FR SRT {version}: {len(cues)} cues from "
                f"{len(segments)} validated corpus blocks. "
                f"Leo documentary target remains ~{LEO_TARGET_BLOCKS} blocks — "
                "re-run consolidation when master corpus is available."
            ),
            "cues": cues,
        }

    m1 = manifest("fr_v1", v1_path, v1_cues)
    m2 = manifest("fr_v2", v2_path, v2_cues)
    (OUT / f"fr_v1_{DATE}.manifest.json").write_text(
        json.dumps(m1, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / f"fr_v2_{DATE}.manifest.json").write_text(
        json.dumps(m2, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    index = {
        "ticket": "AVL-24",
        "date_recorded": DATE,
        "leo_target_blocks": LEO_TARGET_BLOCKS,
        "versions": [
            {
                "id": "fr_v1",
                "purpose": "consolidated corrected transcript (block-level)",
                "dated_file": v1_name,
                "cue_count": len(v1_cues),
            },
            {
                "id": "fr_v2",
                "purpose": "finalized timecodes and line breaks (sentence wrap)",
                "dated_file": v2_name,
                "cue_count": len(v2_cues),
            },
        ],
        "proxy_block_count": len(segments),
        "status": "complete_proxy",
    }
    (OUT / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(f"Wrote {v1_path} ({len(v1_cues)} cues)")
    print(f"Wrote {v2_path} ({len(v2_cues)} cues)")
    print(f"Leo target {LEO_TARGET_BLOCKS}; meets={len(v1_cues) == LEO_TARGET_BLOCKS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
