#!/usr/bin/env python3
"""
AVL-18 — Shared ASR/SRT parsing, ID/time normalization, and drift helpers.

Used by export_asr_review.py for S4 corpus-gate preparation.
"""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable


SRT_TIME = re.compile(
    r"(?P<h>\d{1,2}):(?P<m>\d{2}):(?P<s>\d{2})[,.](?P<ms>\d{1,3})"
)
BLOCK_ID_RE = re.compile(r"^(?:BLK[_-]?|BLOCK[_-]?|SEG[_-]?|#)?(\d+)$", re.I)


@dataclass
class Segment:
    id: str
    index: int
    start_s: float
    end_s: float
    text: str
    speaker: str | None = None
    source: str | None = None
    block_id: str | None = None

    @property
    def duration_s(self) -> float:
        return max(0.0, self.end_s - self.start_s)

    def to_row(self) -> dict[str, Any]:
        d = asdict(self)
        d["duration_s"] = round(self.duration_s, 3)
        d["start_srt"] = seconds_to_srt(self.start_s)
        d["end_srt"] = seconds_to_srt(self.end_s)
        if not d.get("block_id"):
            d["block_id"] = self.id
        return d


def seconds_to_srt(seconds: float) -> str:
    if seconds < 0:
        seconds = 0.0
    ms_total = int(round(seconds * 1000.0))
    h, rem = divmod(ms_total, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def srt_to_seconds(token: str) -> float:
    token = token.strip()
    if re.match(r"^\d{1,2}:\d{2}:\d{2}\.\d{1,3}$", token):
        token = token.replace(".", ",", 1)
    m = SRT_TIME.fullmatch(token)
    if not m:
        raise ValueError(f"Bad SRT timecode: {token!r}")
    ms = int(m.group("ms").ljust(3, "0")[:3])
    return (
        int(m.group("h")) * 3600
        + int(m.group("m")) * 60
        + int(m.group("s"))
        + ms / 1000.0
    )


def normalize_block_id(raw: Any, index: int) -> str:
    """Normalize to BLK_0001 style (1-based index fallback)."""
    if raw is None or str(raw).strip() == "":
        return f"BLK_{index:04d}"
    s = str(raw).strip()
    m = BLOCK_ID_RE.match(s)
    if m:
        return f"BLK_{int(m.group(1)):04d}"
    # Keep stable slug for non-numeric ids
    slug = re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_").upper()
    return slug or f"BLK_{index:04d}"


def _coerce_seconds(value: Any) -> float:
    if value is None:
        raise ValueError("missing time")
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip()
    if re.match(r"^\d+(\.\d+)?$", s):
        return float(s)
    return srt_to_seconds(s)


def parse_asr_json(path: Path) -> list[Segment]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        if "segments" in data and isinstance(data["segments"], list):
            raw_segs = data["segments"]
        elif "segment_preview" in data and isinstance(data["segment_preview"], list):
            # AVL-15 docs summary uses segment_preview (not full segments)
            raw_segs = data["segment_preview"]
        elif "clips" in data:
            raise ValueError(
                f"{path}: comparison summary has 'clips' but no segment list; "
                "use per-clip JSON under assets/s3/asr/whisper_large_v3_comparison/."
            )
        else:
            raise ValueError(f"{path}: expected list or object with 'segments'")
    elif isinstance(data, list):
        raw_segs = data
    else:
        raise ValueError(f"{path}: unsupported JSON root type")

    out: list[Segment] = []
    seen_ids: set[str] = set()
    for i, item in enumerate(raw_segs, start=1):
        if not isinstance(item, dict):
            continue
        start = _coerce_seconds(item.get("start", item.get("start_s")))
        end = _coerce_seconds(item.get("end", item.get("end_s")))
        if end < start:
            start, end = end, start
        text = str(item.get("text") or "").strip()
        speaker = item.get("speaker")
        seg_id = normalize_block_id(item.get("id", item.get("block_id")), i)
        if seg_id in seen_ids:
            # Keep unique IDs so align_by_id cannot silently drop rows
            seg_id = f"{seg_id}_{i:04d}"
        seen_ids.add(seg_id)
        out.append(
            Segment(
                id=seg_id,
                index=i,
                start_s=round(start, 3),
                end_s=round(end, 3),
                text=text,
                speaker=None if speaker is None else str(speaker),
                source=str(path),
                block_id=seg_id,
            )
        )
    return out


def parse_srt(path: Path) -> list[Segment]:
    text = path.read_text(encoding="utf-8-sig")
    chunks = re.split(r"\n\s*\n", text.strip(), flags=re.MULTILINE)
    out: list[Segment] = []
    seen_ids: set[str] = set()
    for i, chunk in enumerate(chunks, start=1):
        lines = [ln.rstrip() for ln in chunk.splitlines() if ln.strip() != ""]
        if len(lines) < 2:
            continue
        # Optional numeric index on first line
        if re.fullmatch(r"\d+", lines[0].strip()) and len(lines) >= 3:
            idx_line, time_line, *body = lines
            raw_id = idx_line.strip()
        else:
            time_line, *body = lines
            raw_id = str(i)
        if "-->" not in time_line:
            continue
        left, right = [p.strip() for p in time_line.split("-->", 1)]
        # Drop optional position cues after end time
        right = right.split(" ", 1)[0]
        start = srt_to_seconds(left)
        end = srt_to_seconds(right)
        if end < start:
            start, end = end, start
        body_text = " ".join(b.strip() for b in body).strip()
        # Optional tags: [SPEAKER_00] [BLK_0001] text   or  [SPEAKER_00|BLK_0001] text
        speaker = None
        block_from_tag = None
        # Combined speaker|block tag
        sp_blk = re.match(
            r"^\[(?P<sp>SPEAKER_[^\|\]]+)\|(?P<blk>BLK[_-]?\d+)\]\s*(?P<txt>.*)$",
            body_text,
            re.I,
        )
        if sp_blk:
            speaker = sp_blk.group("sp").strip()
            block_from_tag = sp_blk.group("blk").strip()
            body_text = sp_blk.group("txt").strip()
        else:
            sp = re.match(r"^\[(?P<sp>[^\]]+)\]\s*(?P<txt>.*)$", body_text)
            if sp:
                speaker = sp.group("sp").strip()
                body_text = sp.group("txt").strip()
            blk = re.match(
                r"^\[(?P<blk>BLK[_-]?\d+)\]\s*(?P<txt>.*)$", body_text, re.I
            )
            if blk:
                block_from_tag = blk.group("blk").strip()
                body_text = blk.group("txt").strip()

        seg_id = normalize_block_id(block_from_tag or raw_id, i)
        parent_block = normalize_block_id(block_from_tag, i) if block_from_tag else seg_id
        cue_id = seg_id
        if cue_id in seen_ids:
            cue_id = f"{parent_block}__{i:04d}"
        seen_ids.add(cue_id)
        out.append(
            Segment(
                id=cue_id,
                index=i,
                start_s=round(start, 3),
                end_s=round(end, 3),
                text=body_text,
                speaker=speaker,
                source=str(path),
                block_id=parent_block,
            )
        )
    return out


def segments_to_srt(segments: Iterable[Segment], include_speaker: bool = True) -> str:
    blocks: list[str] = []
    for i, seg in enumerate(segments, start=1):
        text = seg.text
        tags = []
        if include_speaker and seg.speaker:
            tags.append(seg.speaker)
        if seg.id:
            tags.append(seg.id)
        if tags:
            text = f"[{'|'.join(tags)}] {text}"
        blocks.append(
            f"{i}\n{seconds_to_srt(seg.start_s)} --> {seconds_to_srt(seg.end_s)}\n{text}\n"
        )
    return "\n".join(blocks).rstrip() + "\n"


def align_by_id(
    reference: list[Segment], hypothesis: list[Segment]
) -> list[tuple[Segment | None, Segment | None]]:
    ref_map = {s.id: s for s in reference}
    hyp_map = {s.id: s for s in hypothesis}
    # Stable: use ref order then leftover hyp
    ordered: list[str] = []
    seen: set[str] = set()
    for s in reference:
        ordered.append(s.id)
        seen.add(s.id)
    for s in hypothesis:
        if s.id not in seen:
            ordered.append(s.id)
    return [(ref_map.get(i), hyp_map.get(i)) for i in ordered]


def align_by_index(
    reference: list[Segment], hypothesis: list[Segment]
) -> list[tuple[Segment | None, Segment | None]]:
    n = max(len(reference), len(hypothesis))
    pairs: list[tuple[Segment | None, Segment | None]] = []
    for i in range(n):
        r = reference[i] if i < len(reference) else None
        h = hypothesis[i] if i < len(hypothesis) else None
        pairs.append((r, h))
    return pairs


def compute_drift_rows(
    pairs: list[tuple[Segment | None, Segment | None]],
    drift_warn_ms: float = 200.0,
    drift_fail_ms: float = 500.0,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for idx, (ref, hyp) in enumerate(pairs, start=1):
        block_id = (ref or hyp).id if (ref or hyp) else f"BLK_{idx:04d}"
        row: dict[str, Any] = {
            "row": idx,
            "block_id": block_id,
            "ref_id": None if ref is None else ref.id,
            "hyp_id": None if hyp is None else hyp.id,
            "ref_speaker": None if ref is None else ref.speaker,
            "hyp_speaker": None if hyp is None else hyp.speaker,
            "ref_start_s": None if ref is None else ref.start_s,
            "ref_end_s": None if ref is None else ref.end_s,
            "hyp_start_s": None if hyp is None else hyp.start_s,
            "hyp_end_s": None if hyp is None else hyp.end_s,
            "ref_start_srt": None if ref is None else seconds_to_srt(ref.start_s),
            "ref_end_srt": None if ref is None else seconds_to_srt(ref.end_s),
            "hyp_start_srt": None if hyp is None else seconds_to_srt(hyp.start_s),
            "hyp_end_srt": None if hyp is None else seconds_to_srt(hyp.end_s),
            "ref_text": None if ref is None else ref.text,
            "hyp_text": None if hyp is None else hyp.text,
            "start_drift_ms": None,
            "end_drift_ms": None,
            "duration_drift_ms": None,
            "abs_start_drift_ms": None,
            "abs_end_drift_ms": None,
            "speaker_match": None,
            "alignment_status": "ok",
            "drift_flag": "ok",
            "review_notes": "",
        }
        if ref is None:
            row["alignment_status"] = "hyp_only"
            row["drift_flag"] = "review"
            row["review_notes"] = "Hypothesis segment with no reference match"
        elif hyp is None:
            row["alignment_status"] = "ref_only"
            row["drift_flag"] = "review"
            row["review_notes"] = "Reference segment missing in hypothesis"
        else:
            start_drift = (hyp.start_s - ref.start_s) * 1000.0
            end_drift = (hyp.end_s - ref.end_s) * 1000.0
            dur_drift = (hyp.duration_s - ref.duration_s) * 1000.0
            row["start_drift_ms"] = round(start_drift, 1)
            row["end_drift_ms"] = round(end_drift, 1)
            row["duration_drift_ms"] = round(dur_drift, 1)
            row["abs_start_drift_ms"] = round(abs(start_drift), 1)
            row["abs_end_drift_ms"] = round(abs(end_drift), 1)
            if ref.speaker is not None or hyp.speaker is not None:
                row["speaker_match"] = ref.speaker == hyp.speaker
                if row["speaker_match"] is False:
                    row["review_notes"] = (
                        (row["review_notes"] + "; " if row["review_notes"] else "")
                        + "speaker mismatch"
                    )
            worst = max(abs(start_drift), abs(end_drift))
            if worst >= drift_fail_ms:
                row["drift_flag"] = "fail"
            elif worst >= drift_warn_ms:
                row["drift_flag"] = "warn"
            else:
                row["drift_flag"] = "ok"
        rows.append(row)
    return rows


def summarize_drift(rows: list[dict[str, Any]]) -> dict[str, Any]:
    paired = [
        r
        for r in rows
        if r["start_drift_ms"] is not None and r["end_drift_ms"] is not None
    ]
    def avg(key: str) -> float | None:
        if not paired:
            return None
        return round(sum(float(r[key]) for r in paired) / len(paired), 2)

    return {
        "row_count": len(rows),
        "paired_count": len(paired),
        "ref_only": sum(1 for r in rows if r["alignment_status"] == "ref_only"),
        "hyp_only": sum(1 for r in rows if r["alignment_status"] == "hyp_only"),
        "flag_ok": sum(1 for r in rows if r["drift_flag"] == "ok"),
        "flag_warn": sum(1 for r in rows if r["drift_flag"] == "warn"),
        "flag_fail": sum(1 for r in rows if r["drift_flag"] == "fail"),
        "flag_review": sum(1 for r in rows if r["drift_flag"] == "review"),
        "mean_abs_start_drift_ms": avg("abs_start_drift_ms"),
        "mean_abs_end_drift_ms": avg("abs_end_drift_ms"),
        "max_abs_start_drift_ms": None
        if not paired
        else max(float(r["abs_start_drift_ms"]) for r in paired),
        "max_abs_end_drift_ms": None
        if not paired
        else max(float(r["abs_end_drift_ms"]) for r in paired),
    }
