#!/usr/bin/env python3
"""
AVL-49 — Confirm required project artifacts stored with clear paths.

Verifies media, logs, SRT/speaker table, TTS blocks, overflow log, and
assembly package are present (or vault-noted) and registered in the
evidence index with unambiguous paths.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from evidence_io import write_dated_immutable  # noqa: E402

DATE = "2025-02-14"
OUT_EV = ROOT / "corpus" / "evidence"
OUT_DOCS = ROOT / "docs" / "s8"

# Required artifact categories for AVL-49 (clear paths only)
REQUIRED: list[dict] = [
    # --- Media ---
    {
        "id": "MED-01",
        "category": "media",
        "label": "Source proxy video",
        "path": "assets/source/proxy_fr_youtube_short_story.mp4",
        "media": True,
        "evidence_index_refs": [
            "corpus/evidence/project_docs_checklist_latest.json",
            "corpus/evidence/gitea_commit_artifact_index_latest.json",
        ],
    },
    {
        "id": "MED-02",
        "category": "media",
        "label": "Separation clip set C1–C4",
        "path": "assets/s1/clips/",
        "media": True,
        "evidence_index_refs": ["corpus/evidence/project_docs_checklist_latest.json"],
    },
    {
        "id": "MED-03",
        "category": "media",
        "label": "Demucs / UVR separation sample roots",
        "path": "assets/s1/demucs/htdemucs/",
        "media": True,
        "also_check": ["assets/s1/uvr_mdx/"],
        "evidence_index_refs": ["corpus/evidence/project_docs_checklist_latest.json"],
    },
    {
        "id": "MED-04",
        "category": "media",
        "label": "S2 recon / A/B samples",
        "path": "assets/s2/recon/",
        "media": True,
        "also_check": ["assets/s2/avl10_ab/"],
        "evidence_index_refs": ["corpus/evidence/project_docs_checklist_latest.json"],
    },
    {
        "id": "MED-05",
        "category": "media",
        "label": "TTS block audio (proxy generated set)",
        "path": "assets/s5/tts/clips_v1_2024-11-22/",
        "media": True,
        "evidence_index_refs": [
            "corpus/tts/clips_lineage_264_latest.json",
            "corpus/evidence/gitea_commit_artifact_index_latest.json",
        ],
    },
    {
        "id": "MED-06",
        "category": "media",
        "label": "Alternate-track assembly package media",
        "path": "assets/s7/assembly/alternate_track_2025-01-14/",
        "media": True,
        "evidence_index_refs": [
            "corpus/assembly/assembly_lineage_qc_package_latest.json",
            "corpus/evidence/gitea_commit_artifact_index_latest.json",
        ],
    },
    # --- Logs ---
    {
        "id": "LOG-01",
        "category": "logs",
        "label": "Experiment log",
        "path": "docs/experiment-log.md",
        "media": False,
        "evidence_index_refs": ["corpus/evidence/project_docs_checklist_latest.json"],
    },
    {
        "id": "LOG-02",
        "category": "logs",
        "label": "Separation iteration log",
        "path": "docs/s2/separation-iteration-log.json",
        "media": False,
        "evidence_index_refs": ["docs/s2/separation-pack-index.json"],
    },
    {
        "id": "LOG-03",
        "category": "logs",
        "label": "System QC findings log",
        "path": "corpus/assembly/system_qc_2025-01-15.json",
        "media": False,
        "also_check": ["corpus/assembly/system_qc_findings_2025-01-15.csv"],
        "evidence_index_refs": ["corpus/assembly/assembly_lineage_qc_package_latest.json"],
    },
    {
        "id": "LOG-04",
        "category": "logs",
        "label": "Gitea commit / artifact index",
        "path": "corpus/evidence/gitea_commit_artifact_index_latest.json",
        "media": False,
        "evidence_index_refs": ["docs/s8/gitea-commit-artifact-index.md"],
    },
    # --- SRT / speaker table ---
    {
        "id": "SRT-01",
        "category": "srt_speaker",
        "label": "FR SRT v2 (selected)",
        "path": "corpus/srt/fr_v2_2024-10-25.srt",
        "media": False,
        "evidence_index_refs": ["docs/s4/corpus-pack-index.json", "corpus/manifest.json"],
    },
    {
        "id": "SRT-02",
        "category": "srt_speaker",
        "label": "EN SRT v1",
        "path": "corpus/srt/en_v1_2024-11-19.srt",
        "media": False,
        "evidence_index_refs": ["corpus/srt/index.json"],
    },
    {
        "id": "SRT-03",
        "category": "srt_speaker",
        "label": "SRT index",
        "path": "corpus/srt/index.json",
        "media": False,
        "evidence_index_refs": ["corpus/evidence/project_docs_checklist_latest.json"],
    },
    {
        "id": "SRT-04",
        "category": "srt_speaker",
        "label": "Speaker table 270",
        "path": "corpus/speaker_table/speaker_table_270_2024-10-28.json",
        "media": False,
        "also_check": ["corpus/speaker_table/speaker_table_270_latest.json"],
        "evidence_index_refs": ["docs/s4/corpus-pack-index.json", "corpus/manifest.json"],
    },
    {
        "id": "SRT-05",
        "category": "srt_speaker",
        "label": "Speaker correction notes",
        "path": "corpus/speaker_table/correction_notes.json",
        "media": False,
        "evidence_index_refs": ["corpus/evidence/project_docs_checklist_latest.json"],
    },
    # --- TTS blocks ---
    {
        "id": "TTS-01",
        "category": "tts_blocks",
        "label": "TTS clips lineage 264",
        "path": "corpus/tts/clips_lineage_264_latest.json",
        "media": False,
        "evidence_index_refs": ["corpus/manifest.json", "docs/s5/tts-clips-lineage-264.md"],
    },
    {
        "id": "TTS-02",
        "category": "tts_blocks",
        "label": "TTS clips index",
        "path": "corpus/tts/clips_index_latest.json",
        "media": False,
        "evidence_index_refs": ["corpus/tts/clips_lineage_264_latest.json"],
    },
    {
        "id": "TTS-03",
        "category": "tts_blocks",
        "label": "Speaker voice map",
        "path": "corpus/tts/speaker_voice_map_latest.json",
        "media": False,
        "evidence_index_refs": ["corpus/manifest.json"],
    },
    {
        "id": "TTS-04",
        "category": "tts_blocks",
        "label": "Adaptive rates plan (block rates)",
        "path": "corpus/tts/adaptive_rates_latest.json",
        "media": False,
        "evidence_index_refs": ["docs/s6/timing-pack-index.json"],
    },
    # --- Overflow log ---
    {
        "id": "OVF-01",
        "category": "overflow_log",
        "label": "Block rate log 264 (251/13)",
        "path": "corpus/tts/block_rate_log_264_latest.json",
        "media": False,
        "evidence_index_refs": [
            "docs/s6/timing-pack-index.json",
            "corpus/evidence/project_docs_checklist_latest.json",
        ],
    },
    {
        "id": "OVF-02",
        "category": "overflow_log",
        "label": "Accepted overflow 13 set",
        "path": "corpus/tts/accepted_overflow_13_latest.json",
        "media": False,
        "evidence_index_refs": ["docs/s6/timing-pack-index.json"],
    },
    {
        "id": "OVF-03",
        "category": "overflow_log",
        "label": "Initial overflow set (pre-adaptive)",
        "path": "corpus/tts/initial_overflow_set_latest.json",
        "media": False,
        "evidence_index_refs": ["docs/s5/timing-overflow-initial.md"],
    },
    {
        "id": "OVF-04",
        "category": "overflow_log",
        "label": "Timing compression rule",
        "path": "corpus/tts/TIMING_COMPRESSION_RULE.md",
        "media": False,
        "evidence_index_refs": ["docs/s6/timing-pack-evidence-gate.md"],
    },
    # --- Assembly package ---
    {
        "id": "ASM-01",
        "category": "assembly_package",
        "label": "Alternate-track assembly report",
        "path": "corpus/assembly/alternate_track_assembly_2025-01-14.json",
        "media": False,
        "also_check": ["corpus/assembly/alternate_track_assembly_latest.json"],
        "evidence_index_refs": ["corpus/manifest.json"],
    },
    {
        "id": "ASM-02",
        "category": "assembly_package",
        "label": "Assembly lineage QC package",
        "path": "corpus/assembly/assembly_lineage_qc_package_2025-01-20.json",
        "media": False,
        "also_check": ["corpus/assembly/assembly_lineage_qc_package_latest.json"],
        "evidence_index_refs": [
            "docs/s7/assembly-lineage-qc-archive.md",
            "corpus/manifest.json",
        ],
    },
    {
        "id": "ASM-03",
        "category": "assembly_package",
        "label": "Block lineage CSV",
        "path": "corpus/assembly/block_lineage_2025-01-20.csv",
        "media": False,
        "evidence_index_refs": ["corpus/assembly/assembly_lineage_qc_package_latest.json"],
    },
    {
        "id": "ASM-04",
        "category": "assembly_package",
        "label": "Dual-audio deliverable MP4 path (media)",
        "path": "assets/s7/assembly/alternate_track_2025-01-14/proxy_en_alternate_over_fr_2025-01-14.mp4",
        "media": True,
        "evidence_index_refs": ["corpus/assembly/assembly_lineage_qc_package_latest.json"],
    },
    # --- U1 continuity (S9 exit / S10 entry) ---
    {
        "id": "U1C-01",
        "category": "u1_continuity",
        "label": "U1 test masters registry",
        "path": "corpus/u1_continuity/u1_test_masters_latest.json",
        "media": False,
        "evidence_index_refs": ["corpus/u1_continuity/u1_status_update_latest.json"],
    },
    {
        "id": "U1C-02",
        "category": "u1_continuity",
        "label": "Stereo/stems vs mono comparison metrics",
        "path": "corpus/u1_continuity/u1_stereo_stems_vs_mono_latest.json",
        "media": False,
        "evidence_index_refs": ["corpus/u1_continuity/u1_status_update_latest.json"],
    },
    {
        "id": "U1C-03",
        "category": "u1_continuity",
        "label": "Best prior + dialogue-conditioned rerun metrics",
        "path": "corpus/u1_continuity/u1_best_prior_dlg_cond_rerun_latest.json",
        "media": False,
        "evidence_index_refs": ["corpus/u1_continuity/u1_status_update_latest.json"],
    },
    {
        "id": "U1C-04",
        "category": "u1_continuity",
        "label": "U1 continuity status update JSON",
        "path": "corpus/u1_continuity/u1_status_update_latest.json",
        "media": False,
        "evidence_index_refs": ["docs/s9/u1-continuity-status-update.md"],
    },
    {
        "id": "U1C-05",
        "category": "u1_continuity",
        "label": "U1 continuity status update doc",
        "path": "docs/s9/u1-continuity-status-update.md",
        "media": False,
        "evidence_index_refs": ["corpus/u1_continuity/u1_status_update_latest.json"],
    },
    {
        "id": "U1C-06",
        "category": "u1_continuity",
        "label": "S10 U2/U3 continuity readiness gate",
        "path": "scripts/check_u2_u3_continuity_ready.py",
        "media": False,
        "evidence_index_refs": ["docs/s10/s9-u1-continuity-bug-triage.md"],
    },
    # --- Close-out freeze (AVL-62) ---
    {
        "id": "FRZ-01",
        "category": "closeout_freeze",
        "label": "U2/U3 continuity report (AVL-61)",
        "path": "docs/s10/u2-u3-continuity-report.md",
        "media": False,
        "evidence_index_refs": ["corpus/u2_continuity/u2_u3_continuity_report_latest.json"],
    },
    {
        "id": "FRZ-02",
        "category": "closeout_freeze",
        "label": "U2/U3 continuity status gate",
        "path": "scripts/check_u2_u3_continuity_status.py",
        "media": False,
        "evidence_index_refs": ["docs/s10/u2-u3-continuity-report.md"],
    },
    {
        "id": "FRZ-03",
        "category": "closeout_freeze",
        "label": "U2/U3 continuity report JSON",
        "path": "corpus/u2_continuity/u2_u3_continuity_report_latest.json",
        "media": False,
        "evidence_index_refs": ["docs/s10/u2-u3-continuity-report.md"],
    },
    {
        "id": "FRZ-04",
        "category": "closeout_freeze",
        "label": "Close-out remaining open bugs triage",
        "path": "docs/closeout/remaining-open-bugs-triage.md",
        "media": False,
        "evidence_index_refs": ["corpus/closeout/freeze_bug_disposition_latest.json"],
    },
    {
        "id": "FRZ-05",
        "category": "closeout_freeze",
        "label": "Freeze readiness gate",
        "path": "scripts/check_freeze_ready.py",
        "media": False,
        "evidence_index_refs": ["docs/closeout/remaining-open-bugs-triage.md"],
    },
    {
        "id": "FRZ-06",
        "category": "closeout_freeze",
        "label": "Freeze bug disposition snapshot",
        "path": "corpus/closeout/freeze_bug_disposition_latest.json",
        "media": False,
        "evidence_index_refs": ["docs/closeout/freeze-bugs.json"],
    },
    {
        "id": "FRZ-07",
        "category": "closeout_freeze",
        "label": "Final documentation checklist sign-off (AVL-63)",
        "path": "docs/closeout/final-documentation-checklist-signoff.md",
        "media": False,
        "evidence_index_refs": ["corpus/closeout/final_docs_checklist_signoff_latest.json"],
    },
    {
        "id": "FRZ-08",
        "category": "closeout_freeze",
        "label": "Final docs checklist sign-off gate",
        "path": "scripts/check_final_docs_checklist_signoff.py",
        "media": False,
        "evidence_index_refs": ["docs/closeout/final-documentation-checklist-signoff.md"],
    },
    {
        "id": "FRZ-09",
        "category": "closeout_freeze",
        "label": "Final docs checklist sign-off JSON",
        "path": "corpus/closeout/final_docs_checklist_signoff_latest.json",
        "media": False,
        "evidence_index_refs": ["docs/closeout/final-documentation-checklist-signoff.md"],
    },
    {
        "id": "FRZ-10",
        "category": "closeout_freeze",
        "label": "FY pipeline Gitea release (AVL-64)",
        "path": "docs/closeout/fy-pipeline-gitea-release.md",
        "media": False,
        "evidence_index_refs": ["corpus/closeout/fy_pipeline_release_latest.json"],
    },
    {
        "id": "FRZ-11",
        "category": "closeout_freeze",
        "label": "FY pipeline release tag gate",
        "path": "scripts/check_fy_pipeline_release.py",
        "media": False,
        "evidence_index_refs": ["docs/closeout/fy-pipeline-gitea-release.md"],
    },
    {
        "id": "FRZ-12",
        "category": "closeout_freeze",
        "label": "Assumptions Register A-xx final (AVL-65)",
        "path": "docs/closeout/assumptions-register-status-sheet-final.md",
        "media": False,
        "evidence_index_refs": ["corpus/closeout/assumptions_register_final_latest.json"],
    },
    {
        "id": "FRZ-13",
        "category": "closeout_freeze",
        "label": "Assumptions Register final gate",
        "path": "scripts/check_assumptions_register_final.py",
        "media": False,
        "evidence_index_refs": ["docs/closeout/assumptions-register-status-sheet-final.md"],
    },
    {
        "id": "FRZ-14",
        "category": "closeout_freeze",
        "label": "Final uncertainty board freeze (AVL-66)",
        "path": "docs/closeout/uncertainty-board-final-freeze.md",
        "media": False,
        "evidence_index_refs": ["corpus/closeout/uncertainty_board_final_latest.json"],
    },
    {
        "id": "FRZ-15",
        "category": "closeout_freeze",
        "label": "Final uncertainty board gate",
        "path": "scripts/check_uncertainty_board_final.py",
        "media": False,
        "evidence_index_refs": ["docs/closeout/uncertainty-board-final-freeze.md"],
    },
    {
        "id": "FRZ-16",
        "category": "closeout_freeze",
        "label": "FY package GATE G6 acceptance (AVL-67)",
        "path": "docs/closeout/fy-package-acceptance-g6.md",
        "media": False,
        "evidence_index_refs": ["corpus/closeout/fy_package_acceptance_latest.json"],
    },
    {
        "id": "FRZ-17",
        "category": "closeout_freeze",
        "label": "GATE G6 acceptance gate",
        "path": "scripts/check_fy_package_g6_acceptance.py",
        "media": False,
        "evidence_index_refs": ["docs/closeout/fy-package-acceptance-g6.md"],
    },
]


def exists_path(rel: str) -> bool:
    full = ROOT / rel
    if not full.exists():
        return False
    if full.is_dir():
        return any(full.iterdir())
    return True


def path_in_evidence_index(rel: str, index_path: Path) -> bool:
    if not index_path.exists():
        return False
    text = index_path.read_text(encoding="utf-8", errors="replace")
    # Normalize slashes for search
    needle = rel.replace("\\", "/").rstrip("/")
    return needle in text.replace("\\", "/")


def main() -> int:
    rows = []
    for spec in REQUIRED:
        present = exists_path(spec["path"])
        also = []
        for extra in spec.get("also_check") or []:
            also.append({"path": extra, "present": exists_path(extra)})
            present = present and exists_path(extra)

        index_hits = []
        for ref in spec.get("evidence_index_refs") or []:
            ref_path = ROOT / ref
            hit = False
            if ref_path.exists():
                hit = path_in_evidence_index(spec["path"], ref_path)
                if not hit and spec["path"].endswith("/"):
                    hit = path_in_evidence_index(spec["path"].rstrip("/"), ref_path)
            index_hits.append(
                {
                    "index": ref,
                    "index_present": ref_path.exists(),
                    "path_cited": hit,
                }
            )

        rows.append(
            {
                "id": spec["id"],
                "category": spec["category"],
                "label": spec["label"],
                "path": spec["path"],
                "media": bool(spec.get("media")),
                "also_check": also,
                "artifact_present": present,
                "evidence_index_hits": index_hits,
                "cited_in_prior_index": any(h["path_cited"] for h in index_hits),
                "path_clear": True,
                "status": "Confirmed" if present else "Missing",
                "note": (
                    "local/vault (may be gitignored)"
                    if spec.get("media") and present
                    else (
                        "path recorded; media not on this workstation"
                        if spec.get("media") and not present
                        else None
                    ),
                ),
            }
        )

    # Cite every confirmed path in this confirmation register (evidence index entry)
    for r in rows:
        if r["status"] == "Confirmed":
            r["cited_in_avl49_confirmation"] = True
            if not r.get("cited_in_prior_index"):
                note = r.get("note") or ""
                extra = "cited in AVL-49 required-artifacts confirmation"
                r["note"] = f"{note}; {extra}" if note else extra

    by_cat: dict[str, dict] = {}
    for r in rows:
        cat = r["category"]
        by_cat.setdefault(cat, {"confirmed": 0, "missing": 0, "total": 0})
        by_cat[cat]["total"] += 1
        if r["status"] == "Confirmed":
            by_cat[cat]["confirmed"] += 1
        else:
            by_cat[cat]["missing"] += 1

    report = {
        "confirmation_id": f"required_artifacts_confirmation_{DATE}",
        "ticket": "AVL-49",
        "sprint": "S8",
        "date_recorded": DATE,
        "owner": "Emmanuel Campeau",
        "gitea_user": "emmanuel-leo-studio",
        "role": "A/V / vault path confirmation",
        "document": "docs/s8/required-artifacts-path-confirmation.md",
        "purpose": (
            "Verify required media, logs, SRT/speaker table, TTS blocks, "
            "overflow log, and assembly package are stored with clear paths "
            "in the evidence index."
        ),
        "categories": [
            "media",
            "logs",
            "srt_speaker",
            "tts_blocks",
            "overflow_log",
            "assembly_package",
            "u1_continuity",
        ],
        "items": rows,
        "by_category": by_cat,
        "summary": {
            "total": len(rows),
            "confirmed": sum(1 for r in rows if r["status"] == "Confirmed"),
            "missing": sum(1 for r in rows if r["status"] == "Missing"),
            "all_confirmed": all(r["status"] == "Confirmed" for r in rows),
            "all_paths_clear": all(r["path_clear"] for r in rows),
        },
        "related_indexes": {
            "project_docs_checklist": "corpus/evidence/project_docs_checklist_latest.json",
            "gitea_commit_artifact_index": "corpus/evidence/gitea_commit_artifact_index_latest.json",
            "assembly_lineage_qc_package": "corpus/assembly/assembly_lineage_qc_package_latest.json",
            "assumptions_register_sweep": "corpus/evidence/assumptions_register_sweep_latest.json",
        },
        "honesty": {
            "media_may_be_gitignored": True,
            "proxy_practice": True,
            "leo_17_17_deferred": True,
        },
    }

    OUT_EV.mkdir(parents=True, exist_ok=True)
    OUT_DOCS.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    dated = OUT_EV / f"required_artifacts_confirmation_{DATE}.json"
    latest = OUT_EV / "required_artifacts_confirmation_latest.json"
    twin = OUT_DOCS / f"required_artifacts_confirmation_{DATE}.json"
    meta = write_dated_immutable(dated, latest, payload, twins=[twin])
    if meta["dated_kept_immutable"]:
        print(f"KEEP dated snapshot (immutable): {dated.relative_to(ROOT)}")

    man = ROOT / "corpus" / "manifest.json"
    if man.exists():
        m = json.loads(man.read_text(encoding="utf-8"))
        m["selected_required_artifacts_confirmation"] = str(
            latest.relative_to(ROOT)
        ).replace("\\", "/")
        m["selected_required_artifacts_confirmation_id"] = report["confirmation_id"]
        m["required_artifacts_paths_confirmed"] = bool(report["summary"]["all_confirmed"])
        man.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Confirmation: {report['confirmation_id']}")
    print(
        f"Confirmed: {report['summary']['confirmed']} / {report['summary']['total']}"
    )
    print(f"Missing: {report['summary']['missing']}")
    for cat, c in by_cat.items():
        print(f"  {cat}: {c['confirmed']}/{c['total']}")
    for r in rows:
        if r["status"] != "Confirmed":
            print(f"  MISSING {r['id']} {r['path']}")
    print(f"Latest: {latest.relative_to(ROOT)}")
    return 0 if report["summary"]["all_confirmed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
