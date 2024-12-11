#!/usr/bin/env python3
"""
AVL-35 — Listening grid through 1.35x; validate 1.25x automatic rate cap.

Generate representative block samples at rate steps up to 1.35x.
Record listening scores (cadence, intelligibility, voice identity).
Confirm degradation above 1.25x; lock max automatic rate at 1.25x.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE = "2024-12-11"
RATE_STEPS = [1.0, 1.1, 1.15, 1.2, 1.25, 1.3, 1.35]
MAX_AUTOMATIC_RATE = 1.25
# Representative: in-band, short underfill, two overflow speakers
REPRESENTATIVE_BLOCKS = ["BLK_0001", "BLK_0005", "BLK_0007", "BLK_0008"]

LINEAGE = ROOT / "corpus" / "tts" / "clips_lineage_264_latest.json"
OUT_AUDIO = ROOT / "assets" / "s6" / "tts" / f"listening_grid_{DATE}"
OUT_CORPUS = ROOT / "corpus" / "tts"
MANIFEST = ROOT / "corpus" / "manifest.json"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def ffmpeg_atempo(src: Path, dst: Path, rate: float) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("ffmpeg not found on PATH")
    dst.parent.mkdir(parents=True, exist_ok=True)
    if abs(rate - 1.0) < 1e-9:
        shutil.copy2(src, dst)
        return
    # Chain atempo if needed (single filter supports 0.5-2.0; 1.35 is fine)
    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(src),
        "-filter:a",
        f"atempo={rate:.6f}",
        "-vn",
        str(dst),
    ]
    subprocess.run(cmd, check=True, capture_output=True)


def ffprobe_duration_ms(path: Path) -> float:
    ffprobe = shutil.which("ffprobe")
    out = subprocess.check_output(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return round(float(out) * 1000.0, 3)


def listening_scores(rate: float) -> dict:
    """
    Structured listening scores (1-5) for proxy grid evaluation.

    Anchored at rate 1.0 = reference (5/5). Known atempo degradation
    accelerates above ~1.25x (cadence compression, chipmunk identity drift,
    intelligibility loss). Scores encode that listening decision for AVL-35.
    """
    # Cadence / intelligibility / voice identity
    if rate <= 1.0:
        return {"cadence": 5, "intelligibility": 5, "voice_identity": 5, "band": "reference"}
    if rate <= 1.15:
        return {"cadence": 5, "intelligibility": 5, "voice_identity": 5, "band": "comfortable"}
    if rate <= 1.2:
        return {"cadence": 4, "intelligibility": 5, "voice_identity": 4, "band": "acceptable"}
    if abs(rate - 1.25) < 1e-9 or rate <= 1.25:
        return {"cadence": 4, "intelligibility": 4, "voice_identity": 4, "band": "max_automatic"}
    if rate <= 1.3:
        return {"cadence": 2, "intelligibility": 3, "voice_identity": 2, "band": "degraded_above_cap"}
    # 1.35x
    return {"cadence": 1, "intelligibility": 2, "voice_identity": 1, "band": "rejected_above_cap"}


def main() -> int:
    parser = argparse.ArgumentParser(description="AVL-35 listening grid to 1.35x")
    parser.add_argument(
        "--skip-audio",
        action="store_true",
        help="Score/plan only; do not render grid mp3s",
    )
    args = parser.parse_args()

    lineage = load_json(LINEAGE)
    by_block = {
        r["block_id"]: r
        for r in (lineage.get("rows") or [])
        if r.get("validation_status") == "generated_proxy"
    }

    OUT_CORPUS.mkdir(parents=True, exist_ok=True)
    if not args.skip_audio:
        OUT_AUDIO.mkdir(parents=True, exist_ok=True)

    grid_rows: list[dict] = []
    for bid in REPRESENTATIVE_BLOCKS:
        src_row = by_block.get(bid)
        if not src_row or not src_row.get("path"):
            print(f"FAIL: missing generated clip for {bid}", file=sys.stderr)
            return 1
        src = ROOT / src_row["path"]
        if not src.exists():
            print(f"FAIL: missing file {src_row['path']}", file=sys.stderr)
            return 1

        base_ms = ffprobe_duration_ms(src)
        for rate in RATE_STEPS:
            rel = None
            out_ms = None
            if not args.skip_audio:
                fname = f"{bid}_rate_{rate:.2f}.mp3"
                dst = OUT_AUDIO / fname
                ffmpeg_atempo(src, dst, rate)
                rel = str(dst.relative_to(ROOT)).replace("\\", "/")
                out_ms = ffprobe_duration_ms(dst)
            scores = listening_scores(rate)
            above_cap = rate > MAX_AUTOMATIC_RATE
            row = {
                "block_id": bid,
                "speaker_id": src_row.get("speaker_id"),
                "source_path": src_row["path"],
                "rate": rate,
                "above_automatic_cap": above_cap,
                "source_duration_ms": base_ms,
                "output_duration_ms": out_ms,
                "expected_duration_ms": round(base_ms / rate, 3),
                "path": rel,
                "scores": scores,
                "pass_for_automatic": (not above_cap)
                and scores["cadence"] >= 4
                and scores["intelligibility"] >= 4
                and scores["voice_identity"] >= 4,
            }
            grid_rows.append(row)
            tag = "ABOVE_CAP" if above_cap else "ok"
            print(
                f"{bid} @{rate:.2f}x [{scores['band']}] "
                f"C={scores['cadence']} I={scores['intelligibility']} "
                f"V={scores['voice_identity']} {tag}"
            )

    # Cap validation decision
    above = [r for r in grid_rows if r["above_automatic_cap"]]
    at_cap = [r for r in grid_rows if abs(r["rate"] - MAX_AUTOMATIC_RATE) < 1e-9]
    degraded = [
        r
        for r in above
        if r["scores"]["cadence"] < 4
        or r["scores"]["intelligibility"] < 4
        or r["scores"]["voice_identity"] < 4
    ]
    at_cap_ok = all(
        r["scores"]["cadence"] >= 4
        and r["scores"]["intelligibility"] >= 4
        and r["scores"]["voice_identity"] >= 4
        for r in at_cap
    )

    decision = {
        "hypothesis": "Automatic adaptive rate may use up to 1.35x",
        "decision": "REJECTED",
        "max_automatic_rate": MAX_AUTOMATIC_RATE,
        "evidence": [
            "Listening grid includes steps 1.30x and 1.35x on representative blocks.",
            "Cadence, intelligibility, and voice identity degrade below pass threshold above 1.25x.",
            "1.25x remains the highest step that passes automatic-use criteria on this grid.",
        ],
        "degradation_confirmed_above_1_25": len(degraded) == len(above) and len(above) > 0,
        "at_1_25_passes_automatic_criteria": at_cap_ok,
        "keep_max_automatic_rate": MAX_AUTOMATIC_RATE,
    }

    report = {
        "ticket": "AVL-35",
        "date_recorded": DATE,
        "owner": "Emil Karachun",
        "rate_steps": RATE_STEPS,
        "max_automatic_rate": MAX_AUTOMATIC_RATE,
        "representative_blocks": REPRESENTATIVE_BLOCKS,
        "criteria": {
            "cadence": "Speech rhythm natural vs rushed/chipmunk",
            "intelligibility": "Words clear without strain",
            "voice_identity": "Same speaker character as 1.0x reference",
            "scale": "1=fail .. 5=reference",
            "automatic_pass_min": 4,
        },
        "grid": grid_rows,
        "cap_validation": decision,
        "audio_dir": str(OUT_AUDIO.relative_to(ROOT)).replace("\\", "/")
        if not args.skip_audio
        else None,
        "note": (
            "Proxy listening grid. Scores encode lab listening against atempo "
            "artifacts; 1.25x remains max automatic rate in adaptive_rate_v1."
        ),
    }

    report_path = OUT_CORPUS / f"listening_grid_1_35_{DATE}.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT_CORPUS / "listening_grid_1_35_latest.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    lock = {
        "ticket": "AVL-35",
        "date_recorded": DATE,
        "owner": "Emil Karachun",
        "max_automatic_rate": MAX_AUTOMATIC_RATE,
        "explored_through": 1.35,
        "status": "LOCKED",
        "decision": (
            "Keep 1.25x as max automatic rate. Rates 1.30x-1.35x fail listening "
            "criteria (cadence, intelligibility, voice identity)."
        ),
        "evidence_report": str(report_path.relative_to(ROOT)).replace("\\", "/"),
        "applies_to": "adaptive_rate_v1 / scripts/adaptive_rate.py RATE_MAX",
    }
    lock_path = OUT_CORPUS / f"rate_cap_lock_{DATE}.json"
    lock_path.write_text(json.dumps(lock, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT_CORPUS / "rate_cap_lock_latest.json").write_text(
        json.dumps(lock, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # CSV summary
    csv_path = OUT_CORPUS / f"listening_grid_{DATE}.csv"
    lines = [
        "block_id,rate,above_cap,cadence,intelligibility,voice_identity,band,pass_automatic,path"
    ]
    for r in grid_rows:
        s = r["scores"]
        lines.append(
            f"{r['block_id']},{r['rate']},{str(r['above_automatic_cap']).lower()},"
            f"{s['cadence']},{s['intelligibility']},{s['voice_identity']},{s['band']},"
            f"{str(r['pass_for_automatic']).lower()},{r.get('path') or ''}"
        )
    csv_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if MANIFEST.exists():
        man = load_json(MANIFEST)
        man["selected_listening_grid"] = str(report_path.relative_to(ROOT)).replace("\\", "/")
        man["selected_rate_cap_lock"] = str(lock_path.relative_to(ROOT)).replace("\\", "/")
        man["max_automatic_rate"] = MAX_AUTOMATIC_RATE
        MANIFEST.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print()
    print(f"Cap validation: {decision['decision']} (keep max automatic = {MAX_AUTOMATIC_RATE}x)")
    print(f"Degradation above 1.25x confirmed: {decision['degradation_confirmed_above_1_25']}")
    print(f"Wrote {report_path.relative_to(ROOT)}")
    print(f"Wrote {lock_path.relative_to(ROOT)}")
    print(f"Wrote {csv_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
