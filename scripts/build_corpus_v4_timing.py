#!/usr/bin/env python3
"""AVL-23 — build corpus v4 boundary/timing correction + TTS windows from v3."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from asr_srt_tools import (  # noqa: E402
    Segment,
    align_by_id,
    compute_drift_rows,
    parse_asr_json,
    seconds_to_srt,
    segments_to_srt,
    summarize_drift,
)

# Word-aligned refinements from AVL-15 primary word timestamps (proxy picture/audio).
V4_SEGMENTS = [
    {
        "id": "BLK_0001",
        "speaker": "SPEAKER_00",
        "start_s": 4.22,
        "end_s": 13.88,
        "text": (
            "Bonjour. Ça va ? Je m'appelle Lucas et j'ai 25 ans. "
            "Ce matin, comme tous les matins, je"
        ),
        "timing_note": "Keep primary ASR bounds.",
    },
    {
        "id": "BLK_0002",
        "speaker": "SPEAKER_00",
        "start_s": 13.88,
        "end_s": 20.64,
        "text": (
            "regarde mon téléphone. Mais quelque chose est différent. "
            "Mon compte bancaire affiche"
        ),
        "timing_note": "Keep primary ASR bounds.",
    },
    {
        "id": "BLK_0003",
        "speaker": "SPEAKER_00",
        "start_s": 20.64,
        "end_s": 30.36,
        "text": (
            "1 050 euros au lieu de mes 50 euros habituels. "
            "1 000 euros sont apparus pendant la nuit. D'abord,"
        ),
        "timing_note": "Keep primary ASR bounds.",
    },
    {
        "id": "BLK_0004",
        "speaker": "SPEAKER_00",
        "start_s": 30.52,
        "end_s": 38.56,
        "text": (
            "je panique. Peut-être que c'est une erreur ? "
            "Je cours à la banque pour parler avec un employé."
        ),
        "timing_note": "Keep primary ASR bounds; 160 ms gap after BLK_0003 retained.",
    },
    {
        "id": "BLK_0005",
        "speaker": "SPEAKER_00",
        "start_s": 39.66,
        "end_s": 46.92,
        "text": "Excusez-moi, monsieur. Il y a un problème avec mon compte.",
        "timing_note": "End at word 'compte.' (46.92); was provisional 46.80.",
    },
    {
        "id": "BLK_0006",
        "speaker": "SPEAKER_00",
        "start_s": 47.94,
        "end_s": 50.46,
        "text": "Il vérifie sur son ordinateur.",
        "timing_note": "Start at 'Il vérifie' (47.94); end at 'ordinateur.' (50.46).",
    },
    {
        "id": "BLK_0007",
        "speaker": "SPEAKER_01",
        "start_s": 51.02,
        "end_s": 56.32,
        "text": (
            "Non, monsieur, tout est correct. "
            "Vous avez reçu un virement de 1 000 euros."
        ),
        "timing_note": "Employee turn: 'Non,' (51.02) → 'euros.' (56.32).",
    },
    {
        "id": "BLK_0008",
        "speaker": "SPEAKER_00",
        "start_s": 57.06,
        "end_s": 59.74,
        "text": "Un virement ? De qui ?",
        "timing_note": "Start at word 'Un' (57.06); was provisional 56.60.",
    },
]


def main() -> int:
    out_dir = ROOT / "corpus" / "v4_timing_boundary_correction"
    out_dir.mkdir(parents=True, exist_ok=True)

    segs: list[Segment] = []
    timing_log = []
    for i, row in enumerate(V4_SEGMENTS, start=1):
        segs.append(
            Segment(
                id=row["id"],
                index=i,
                start_s=row["start_s"],
                end_s=row["end_s"],
                text=row["text"],
                speaker=row["speaker"],
                source="corpus/v4_timing_boundary_correction",
            )
        )
        timing_log.append(
            {
                "block_id": row["id"],
                "start_s": row["start_s"],
                "end_s": row["end_s"],
                "duration_s": round(row["end_s"] - row["start_s"], 3),
                "note": row["timing_note"],
            }
        )

    payload = {
        "version": "v4_timing_boundary_correction",
        "promoted_from": "v3_speaker_split_correction",
        "ticket": "AVL-23",
        "segment_count": len(segs),
        "segments": [s.to_row() for s in segs],
    }
    (out_dir / "segments.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (out_dir / "fr.srt").write_text(segments_to_srt(segs), encoding="utf-8")

    # TTS timing windows (downstream adaptive-rate input)
    windows = []
    for s in segs:
        dur_s = round(s.end_s - s.start_s, 3)
        dur_ms = int(round(dur_s * 1000))
        windows.append(
            {
                "block_id": s.id,
                "speaker_id": s.speaker,
                "text_fr": s.text,
                "start_s": s.start_s,
                "end_s": s.end_s,
                "start_srt": seconds_to_srt(s.start_s),
                "end_srt": seconds_to_srt(s.end_s),
                "duration_s": dur_s,
                "duration_ms": dur_ms,
                "tts_window_ms": dur_ms,
                "fit_policy": "adaptive_rate_within_window",
                "overflow_flag": False,
                "notes": "EN TTS must fit this FR picture window (U3).",
            }
        )
    tw = {
        "ticket": "AVL-23",
        "version": "v4_timing_boundary_correction",
        "date_recorded": "2024-10-24",
        "owner": "Emmanuel Campeau",
        "source_media": "assets/source/proxy_fr_youtube_short_story.mp4",
        "window_count": len(windows),
        "total_speech_ms": sum(w["duration_ms"] for w in windows),
        "windows": windows,
    }
    (out_dir / "timing_windows.json").write_text(
        json.dumps(tw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (out_dir / "timing_corrections.json").write_text(
        json.dumps(
            {
                "ticket": "AVL-23",
                "method": "word_timestamps_from_avl15_primary + manual boundary lock",
                "ops": timing_log,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    # Drift v3 (hyp provisional) vs v4 (ref corrected) for review export
    v3_path = ROOT / "corpus" / "v3_speaker_split_correction" / "segments.json"
    v3 = parse_asr_json(v3_path)
    pairs = align_by_id(segs, v3)  # ref=v4, hyp=v3
    rows = compute_drift_rows(pairs, drift_warn_ms=120.0, drift_fail_ms=400.0)
    summary = summarize_drift(rows)
    summary.update({"ref": "v4", "hyp": "v3", "align": "id"})
    drift_dir = out_dir / "drift_vs_v3"
    drift_dir.mkdir(exist_ok=True)
    (drift_dir / "drift_review.json").write_text(
        json.dumps({"summary": summary, "rows": rows}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    # CSV via export helper pattern
    import csv

    csv_path = drift_dir / "drift_review.csv"
    if rows:
        with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    manifest = {
        "version": "v4_timing_boundary_correction",
        "promoted_from": "v3_speaker_split_correction",
        "date_recorded": "2024-10-24",
        "purpose": "timing/boundary correction",
        "ticket": "AVL-23",
        "owner": "Emmanuel Campeau",
        "source_media": "assets/source/proxy_fr_youtube_short_story.mp4",
        "asr_model_or_tool": "human_timing_pass_word_aligned",
        "segment_count": len(segs),
        "status": "complete",
        "notes": (
            "Boundaries locked to AVL-15 word timestamps for dialogue splits. "
            "TTS windows in timing_windows.json. Mid-phrase narrative cuts in "
            "BLK_0001–0003 left as ASR blocks (content continuity for S4 proxy)."
        ),
        "drift_vs_v3_summary": summary,
    }
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    notes = f"""# Timing / boundary correction notes (AVL-23)

**Date recorded:** 2024-10-24  
**Owner:** Emmanuel Campeau  

## Method

Aligned split boundaries to **AVL-15 primary word timestamps** on the proxy picture/audio:

| Block | v3 provisional | v4 locked |
|-------|----------------|-----------|
| BLK_0005 end | 46.80 | **46.92** (`compte.`) |
| BLK_0006 | 46.80–50.80 | **47.94–50.46** (`Il vérifie` → `ordinateur.`) |
| BLK_0007 | 50.80–56.60 | **51.02–56.32** (`Non,` → `euros.`) |
| BLK_0008 start | 56.60 | **57.06** (`Un`) |

## TTS windows

See `timing_windows.json`: each block has `tts_window_ms` = FR picture duration.  
Downstream EN TTS must fit with adaptive rate (U3); `overflow_flag` starts false until measured.

## Drift vs v3

Mean abs start drift: {summary.get('mean_abs_start_drift_ms')} ms;  
mean abs end drift: {summary.get('mean_abs_end_drift_ms')} ms.  
Details: `drift_vs_v3/`.

## Remaining (honest)

Narrative blocks BLK_0001–0003 still end mid-phrase (ASR segmentation). Full sentence re-blocking can wait for Leo master / denser corpus; proxy S4 gate can proceed with these windows.
"""
    (out_dir / "timing_notes.md").write_text(notes, encoding="utf-8")

    print(f"v4 written: {len(segs)} blocks; total_speech_ms={tw['total_speech_ms']}")
    print("drift_vs_v3:", json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
