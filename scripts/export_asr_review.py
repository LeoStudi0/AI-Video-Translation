#!/usr/bin/env python3
"""
AVL-18 — Parse ASR/SRT, normalize IDs/times, compute drift, export review tables.

Examples:
  python scripts/export_asr_review.py asr-to-srt ^
    --asr assets/s3/asr/whisper_local_diarize/primary_pass_v1/segments.json ^
    --out assets/s3/asr/review/primary_pass_v1.srt

  python scripts/export_asr_review.py drift ^
    --ref assets/s3/asr/review/primary_pass_v1.srt ^
    --hyp assets/s3/asr/review/primary_pass_v1_shifted.srt ^
    --out-dir assets/s3/asr/review/drift_demo
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from asr_srt_tools import (  # noqa: E402
    Segment,
    align_by_id,
    align_by_index,
    compute_drift_rows,
    parse_asr_json,
    parse_srt,
    segments_to_srt,
    summarize_drift,
)


def load_segments(path: Path) -> list[Segment]:
    suf = path.suffix.lower()
    if suf == ".json":
        return parse_asr_json(path)
    if suf in {".srt", ".vtt"}:
        if suf == ".vtt":
            raise SystemExit("VTT not supported yet — convert to SRT first.")
        return parse_srt(path)
    raise SystemExit(f"Unsupported input type: {path}")


def write_csv(rows: list[dict], path: Path) -> None:
    import csv

    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8-sig")
        return
    fieldnames = list(rows[0].keys())
    # utf-8-sig so Excel on Windows opens French accents correctly
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def write_xlsx(rows: list[dict], summary: dict, path: Path) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill

    path.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = "review"
    if rows:
        headers = list(rows[0].keys())
        ws.append(headers)
        for cell in ws[1]:
            cell.font = Font(bold=True)
        fills = {
            "ok": PatternFill("solid", fgColor="C6EFCE"),
            "warn": PatternFill("solid", fgColor="FFEB9C"),
            "fail": PatternFill("solid", fgColor="FFC7CE"),
            "review": PatternFill("solid", fgColor="DDEBF7"),
        }
        flag_idx = headers.index("drift_flag") if "drift_flag" in headers else None
        for row in rows:
            ws.append([row.get(h) for h in headers])
            if flag_idx is not None:
                flag = row.get("drift_flag")
                fill = fills.get(str(flag))
                if fill:
                    ws.cell(ws.max_row, flag_idx + 1).fill = fill

    ws2 = wb.create_sheet("summary")
    ws2.append(["metric", "value"])
    for k, v in summary.items():
        ws2.append([k, v])
    wb.save(path)


def cmd_asr_to_srt(args: argparse.Namespace) -> int:
    segs = load_segments(args.asr)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(segments_to_srt(segs, include_speaker=not args.no_speaker), encoding="utf-8")
    # Also dump normalized JSON table beside the SRT
    norm_path = out.with_name(out.stem + ".normalized.json")
    norm_path.write_text(
        json.dumps([s.to_row() for s in segs], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Wrote {out} ({len(segs)} cues)")
    print(f"Wrote {norm_path}")
    return 0


def cmd_normalize(args: argparse.Namespace) -> int:
    segs = load_segments(args.input)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "source": str(args.input),
        "segment_count": len(segs),
        "segments": [s.to_row() for s in segs],
    }
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {out}")
    return 0


def cmd_drift(args: argparse.Namespace) -> int:
    ref = load_segments(Path(args.ref))
    hyp = load_segments(Path(args.hyp))
    if args.align == "id":
        pairs = align_by_id(ref, hyp)
    else:
        pairs = align_by_index(ref, hyp)
    rows = compute_drift_rows(
        pairs, drift_warn_ms=args.warn_ms, drift_fail_ms=args.fail_ms
    )
    summary = summarize_drift(rows)
    summary.update(
        {
            "ref": str(args.ref),
            "hyp": str(args.hyp),
            "align": args.align,
            "warn_ms": args.warn_ms,
            "fail_ms": args.fail_ms,
        }
    )

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "drift_review.csv"
    xlsx_path = out_dir / "drift_review.xlsx"
    json_path = out_dir / "drift_review.json"
    write_csv(rows, csv_path)
    write_xlsx(rows, summary, xlsx_path)
    json_path.write_text(
        json.dumps({"summary": summary, "rows": rows}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2))
    print(f"Wrote {csv_path}")
    print(f"Wrote {xlsx_path}")
    print(f"Wrote {json_path}")
    return 0


def cmd_make_shifted_demo(args: argparse.Namespace) -> int:
    """Create a slightly shifted SRT from reference for smoke-testing drift export."""
    segs = load_segments(Path(args.ref))
    shift = args.shift_ms / 1000.0
    shifted: list[Segment] = []
    for s in segs:
        shifted.append(
            Segment(
                id=s.id,
                index=s.index,
                start_s=round(max(0.0, s.start_s + shift), 3),
                end_s=round(max(0.0, s.end_s + shift), 3),
                text=s.text,
                speaker=s.speaker,
                source="shifted_demo",
            )
        )
    # Drop last segment on purpose to exercise ref_only/hyp alignment gaps
    if args.drop_last and shifted:
        shifted = shifted[:-1]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(segments_to_srt(shifted), encoding="utf-8")
    print(f"Wrote {out} (shift={args.shift_ms}ms, cues={len(shifted)})")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="AVL-18 ASR/SRT parse + drift review exports")
    sub = p.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("asr-to-srt", help="Convert ASR JSON (or SRT) to normalized SRT")
    p1.add_argument("--asr", required=True, type=Path)
    p1.add_argument("--out", required=True, type=Path)
    p1.add_argument("--no-speaker", action="store_true")
    p1.set_defaults(func=cmd_asr_to_srt)

    p2 = sub.add_parser("normalize", help="Normalize ASR/SRT to canonical JSON table")
    p2.add_argument("--input", required=True, type=Path)
    p2.add_argument("--out", required=True, type=Path)
    p2.set_defaults(func=cmd_normalize)

    p3 = sub.add_parser("drift", help="Compute start/end drift and export CSV/XLSX")
    p3.add_argument("--ref", required=True, help="Reference ASR JSON or SRT")
    p3.add_argument("--hyp", required=True, help="Hypothesis ASR JSON or SRT")
    p3.add_argument("--out-dir", required=True, type=Path)
    p3.add_argument("--align", choices=["id", "index"], default="id")
    p3.add_argument("--warn-ms", type=float, default=200.0)
    p3.add_argument("--fail-ms", type=float, default=500.0)
    p3.set_defaults(func=cmd_drift)

    p4 = sub.add_parser(
        "make-shifted-demo",
        help="Build a shifted SRT from a reference (smoke-test fixture)",
    )
    p4.add_argument("--ref", required=True)
    p4.add_argument("--out", required=True, type=Path)
    p4.add_argument("--shift-ms", type=float, default=350.0)
    p4.add_argument("--drop-last", action="store_true", default=True)
    p4.add_argument("--keep-last", action="store_true", help="Do not drop last cue")
    p4.set_defaults(func=cmd_make_shifted_demo)
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if getattr(args, "keep_last", False):
        args.drop_last = False
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
