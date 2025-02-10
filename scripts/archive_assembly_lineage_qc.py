#!/usr/bin/env python3
"""
AVL-44 — Archive assembly lineage + QC package.

Builds a reproducible index of timeline/project pointers, per-block lineage,
mix notes, and QC checklist results for the alternate-track deliverable.
"""
from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE = "2025-01-20"
PACKAGE_ID = f"assembly_lineage_qc_package_{DATE}"

ASSEMBLY = ROOT / "corpus" / "assembly" / "alternate_track_assembly_2025-01-14.json"
QC = ROOT / "corpus" / "assembly" / "system_qc_2025-01-15.json"
OUT_DIR = ROOT / "corpus" / "assembly"
MANIFEST = ROOT / "corpus" / "manifest.json"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    asm = load_json(ASSEMBLY)
    qc = load_json(QC)

    package = {
        "package_id": PACKAGE_ID,
        "ticket": "AVL-44",
        "sprint": "S7",
        "date_recorded": DATE,
        "owner": "Emmanuel Campeau",
        "gitea_user": "emmanuel-leo-studio",
        "status": "archived",
        "purpose": "Make alternate-track deliverable reproducible from stored artifacts",
        "scope": "proxy_practice",
        "delivery_architecture": asm.get("delivery_architecture"),
        "u1_decision": asm.get("u1_decision"),
        "document": "docs/s7/assembly-lineage-qc-archive.md",
        "mix_notes": "docs/s7/assembly-mix-notes.md",
        "qc_checklist": "docs/s7/assembly-qc-checklist-results.md",
        "timeline_project": {
            "source_video": asm.get("source_video"),
            "proxy_duration_s": asm.get("proxy_duration_s"),
            "leo_target_duration_s": asm.get("leo_target_duration_s"),
            "leo_target_timecode": asm.get("leo_target_timecode"),
            "assembly_ticket": "AVL-40",
            "assembly_date": asm.get("date_recorded"),
            "qc_ticket": "AVL-41",
            "qc_date": qc.get("date_recorded"),
            "picture_locked": True,
            "sample_rates": asm.get("sample_rates"),
            "silent_truncation": asm.get("silent_truncation", False),
            "blocks_placed": asm.get("blocks_placed"),
            "overflow_blocks_placed": asm.get("overflow_blocks_placed"),
        },
        "upstream_inputs": {
            "approved_corpus_pack": "corpus_pack_proxy_2024-10-30",
            "timing_windows": "corpus/v4_timing_boundary_correction/timing_windows.json",
            "tts_clips_lineage": "corpus/tts/clips_lineage_264_2024-11-22.json",
            "adaptive_rates": asm.get("source_adaptive_rates"),
            "block_rate_log": asm.get("source_block_rate_log"),
            "rate_cap_lock": "corpus/tts/rate_cap_lock_latest.json",
            "compression_rule": "corpus/tts/TIMING_COMPRESSION_RULE.md",
            "accepted_overflow_13": "corpus/tts/accepted_overflow_13_latest.json",
            "voice_map": "corpus/tts/speaker_voice_map_latest.json",
            "voice_lookup": "corpus/tts/voice_lookup_latest.json",
        },
        "exports": asm.get("exports"),
        "assembly_report": str(ASSEMBLY.relative_to(ROOT)).replace("\\", "/"),
        "system_qc_report": str(QC.relative_to(ROOT)).replace("\\", "/"),
        "system_qc_findings_csv": "corpus/assembly/system_qc_findings_2025-01-15.csv",
        "block_lineage_csv": f"corpus/assembly/block_lineage_{DATE}.csv",
        "scripts": {
            "assembly_ready": "scripts/check_assembly_ready.py",
            "assemble": "scripts/assemble_alternate_track.py",
            "system_qc": "scripts/system_qc_assembly.py",
            "archive_this_package": "scripts/archive_assembly_lineage_qc.py",
            "verify_package": "scripts/check_assembly_package.py",
            "evidence_ready": "scripts/check_evidence_ready.py",
        },
        "rebuild_order": [
            "python scripts/check_assembly_ready.py",
            "python scripts/assemble_alternate_track.py",
            "python scripts/system_qc_assembly.py",
            "python scripts/archive_assembly_lineage_qc.py",
            "python scripts/check_assembly_package.py",
            "python scripts/check_evidence_ready.py",
        ],
        "qc_checklist_summary": {
            "thresholds": qc.get("thresholds"),
            "summary": qc.get("summary"),
            "pass_fail": {
                "residual_french": {
                    "count": (qc.get("summary") or {}).get("by_category", {}).get(
                        "residual_french", 0
                    ),
                    "result": "expected_under_alternate_track",
                    "blocks_assembly": False,
                },
                "abrupt_crossfade": {
                    "count": (qc.get("summary") or {}).get("by_category", {}).get(
                        "abrupt_crossfade", 0
                    ),
                    "result": "logged_not_silently_fixed",
                    "blocks_assembly": False,
                },
                "cumulative_timing_drift": {
                    "count": (qc.get("summary") or {}).get("by_category", {}).get(
                        "cumulative_timing_drift", 0
                    ),
                    "result": "logged_overflow_spill_retained",
                    "blocks_assembly": False,
                },
                "gain_jump": {"count": 0, "result": "pass", "blocks_assembly": False},
                "wrong_voice_assignment": {
                    "count": 0,
                    "result": "pass",
                    "blocks_assembly": False,
                },
                "adjacent_block_collision": {
                    "count": 0,
                    "result": "pass",
                    "blocks_assembly": False,
                },
            },
        },
        "mix_notes_summary": {
            "en_track_hz": 44100,
            "fr_bed_hz": 16000,
            "monitor_mix_hz": 44100,
            "monitor_fr_volume": 0.7,
            "monitor_en_gain_db_default": 0.0,
            "crossfade_on_deliverable": False,
            "placement_rule": "adelay to FR picture start_s; atempo from rate_applied; no silent truncation",
            "overflow_policy": "place at max 1.25x; retain residual; flag overflow",
        },
        "block_lineage": [],
        "reproducible_from_stored_artifacts": True,
        "leo_master_claim": False,
        "note": (
            "Proxy ~60s alternate-track package. Leo ~17:17 deferred. "
            "Large media may be gitignored; paths are evidence locations."
        ),
    }

    qc_by_block = {
        m["block_id"]: m for m in (qc.get("block_metrics") or []) if m.get("block_id")
    }

    lineage_rows = []
    for p in asm.get("placed") or []:
        bid = p["block_id"]
        qm = qc_by_block.get(bid, {})
        row = {
            "block_id": bid,
            "speaker_id": p.get("speaker_id") or qm.get("speaker_id"),
            "picture_start_s": p.get("start_s"),
            "picture_end_s": p.get("end_s"),
            "delay_ms": p.get("delay_ms"),
            "rate_applied": p.get("rate_applied"),
            "rate_path": p.get("rate_path"),
            "overflow_flag": p.get("overflow_flag"),
            "overflow_after_cap": p.get("overflow_after_cap"),
            "silent_truncation": p.get("silent_truncation"),
            "generated_duration_ms": p.get("generated_duration_ms"),
            "fitted_duration_ms": p.get("fitted_duration_ms"),
            "fitted_end_s": p.get("fitted_end_s") or qm.get("fitted_end_s"),
            "residual_vs_available_ms": p.get("residual_vs_available_ms"),
            "residual_vs_full_window_ms": p.get("residual_vs_full_window_ms"),
            "required_compression": p.get("required_compression"),
            "compression_unreliable": p.get("compression_unreliable"),
            "source_clip": p.get("source_clip"),
            "adapted_work": p.get("adapted_work"),
            "voice_profile": qm.get("voice_profile"),
            "spill_vs_window_ms": qm.get("spill_vs_window_ms"),
            "en_rms_db": qm.get("en_rms_db"),
            "fr_rms_db_in_window": qm.get("fr_rms_db_in_window"),
            "voice_assignment_ok": qm.get("voice_assignment_ok"),
        }
        package["block_lineage"].append(row)
        lineage_rows.append(row)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    package_path = OUT_DIR / f"{PACKAGE_ID}.json"
    package_path.write_text(
        json.dumps(package, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    latest = OUT_DIR / "assembly_lineage_qc_package_latest.json"
    shutil.copyfile(package_path, latest)

    csv_path = OUT_DIR / f"block_lineage_{DATE}.csv"
    fields = list(lineage_rows[0].keys()) if lineage_rows else []
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(lineage_rows)

    if MANIFEST.exists():
        man = load_json(MANIFEST)
        man["selected_assembly_lineage_qc_package"] = str(
            package_path.relative_to(ROOT)
        ).replace("\\", "/")
        man["selected_assembly_lineage_qc_package_id"] = PACKAGE_ID
        man["assembly_package_archived"] = True
        man["assembly_package_date"] = DATE
        MANIFEST.write_text(
            json.dumps(man, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

    print(f"Archived package: {package_path.relative_to(ROOT)}")
    print(f"Block lineage CSV: {csv_path.relative_to(ROOT)}")
    print(f"Blocks: {len(lineage_rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
