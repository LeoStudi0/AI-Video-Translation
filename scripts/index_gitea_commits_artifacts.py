#!/usr/bin/env python3
"""
AVL-48 — Index Gitea commits, script tip versions, and artifact/vault paths.

Builds a traceability index from Sprint/Test IDs → YouTrack → commit → stored paths.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from evidence_io import write_dated_immutable  # noqa: E402

DATE = "2025-02-13"
GITEA = "https://gitea.personalsoftware.space/leo-studio/ai-video"
COMMIT_URL = GITEA + "/commit/{sha}"

# Sprint / Test Plan → YouTrack mapping (evidence trail)
TICKET_META: dict[str, dict] = {
    "AVL-2": {"sprint": "S0", "ts": ["TS-01"], "artifacts": ["docs/s0/ots-overlay-dual-language-failure.md"]},
    "AVL-3": {"sprint": "S0", "ts": [], "artifacts": ["docs/s0/u1-u3-uncertainty-statements.md"]},
    "AVL-4": {"sprint": "S1", "ts": ["TS-02"], "artifacts": ["assets/s1/clips/", "docs/s1/separation-clip-set.md"]},
    "AVL-5": {"sprint": "S1", "ts": ["TS-02"], "artifacts": ["assets/s1/demucs/htdemucs/", "docs/s1/demucs-htdemucs-vocal-attenuation.md"]},
    "AVL-6": {"sprint": "S1", "ts": ["TS-02"], "artifacts": ["assets/s1/uvr_mdx/", "docs/s1/uvr-mdx-vocal-isolation.md"]},
    "AVL-7": {"sprint": "S1", "ts": ["TS-02"], "artifacts": ["assets/s1/ab_exports/", "scripts/separation_orchestrate.py", "assets/s1/orchestration_manifest.json"]},
    "AVL-8": {"sprint": "S1", "ts": ["TS-02"], "artifacts": ["docs/s1/separation-failure-mode-library.md", "docs/s1/failure-mode-library.json"]},
    "AVL-9": {"sprint": "S2", "ts": ["TS-03"], "artifacts": ["assets/s2/recon/", "docs/s2/centre-channel-eq-gate-recombine.md"]},
    "AVL-10": {"sprint": "S2", "ts": ["TS-03"], "artifacts": ["assets/s2/avl10_ab/", "assets/s2/avl10_metrics.json", "docs/s2/bed-damage-vs-residual-french.md"]},
    "AVL-11": {"sprint": "S2", "ts": ["TS-03"], "artifacts": ["docs/s2/separation-iteration-log.md", "docs/s2/separation-iteration-log.json"]},
    "AVL-12": {"sprint": "S2", "ts": ["TS-03"], "artifacts": ["docs/s2/u1-decision-alternate-track.md"]},
    "AVL-13": {"sprint": "S2", "ts": ["TS-03"], "artifacts": ["docs/s2/separation-pack-evidence-gate.md", "docs/s2/separation-pack-index.json"]},
    "AVL-14": {"sprint": "S3", "ts": [], "artifacts": ["docs/s3/s1-s2-separation-bug-triage.md"]},
    "AVL-15": {"sprint": "S3", "ts": ["TS-04"], "artifacts": ["docs/s3/gpt4o-transcribe-diarize-primary-pass.md", "corpus/v1_raw_asr/"]},
    "AVL-16": {"sprint": "S3", "ts": ["TS-04"], "artifacts": ["docs/s3/whisper-large-v3-comparison.md", "docs/s3/asr/whisper_large_v3_comparison_summary.json"]},
    "AVL-17": {"sprint": "S3", "ts": ["TS-05"], "artifacts": ["docs/s3/quebecois-asr-error-taxonomy.md"]},
    "AVL-18": {"sprint": "S3", "ts": ["TS-04"], "artifacts": ["scripts/asr_srt_tools.py", "scripts/export_asr_review.py"]},
    "AVL-19": {"sprint": "S3", "ts": ["TS-06"], "artifacts": ["docs/s4/corpus-iteration-plan.md"]},
    "AVL-20": {"sprint": "S4", "ts": [], "artifacts": ["docs/s4/s3-asr-bug-triage.md"]},
    "AVL-21": {"sprint": "S4", "ts": ["TS-06"], "artifacts": ["corpus/v2_language_correction/"]},
    "AVL-22": {"sprint": "S4", "ts": ["TS-06"], "artifacts": ["corpus/v3_speaker_split_correction/"]},
    "AVL-23": {"sprint": "S4", "ts": ["TS-06"], "artifacts": ["corpus/v4_timing_boundary_correction/", "corpus/v4_timing_boundary_correction/timing_windows.json"]},
    "AVL-24": {"sprint": "S4", "ts": ["TS-06"], "artifacts": ["corpus/srt/fr_v1_2024-10-25.srt", "corpus/srt/fr_v2_2024-10-25.srt"]},
    "AVL-25": {"sprint": "S4", "ts": ["TS-07"], "artifacts": ["corpus/speaker_table/speaker_table_270_2024-10-28.json"]},
    "AVL-26": {"sprint": "S4", "ts": ["TS-06", "TS-07"], "artifacts": ["docs/s4/corpus-pack-evidence-gate.md", "corpus/TTS_RULE_LOCK.md", "docs/s4/corpus-pack-index.json"]},
    "AVL-27": {"sprint": "S5", "ts": [], "artifacts": ["docs/s5/s4-corpus-bug-triage.md"]},
    "AVL-28": {"sprint": "S5", "ts": ["TS-08a"], "artifacts": ["corpus/en/en_script_v1_2024-11-19.json", "corpus/srt/en_v1_2024-11-19.srt"]},
    "AVL-29": {"sprint": "S5", "ts": ["TS-08a"], "artifacts": ["corpus/en/linguistic_signoff_2024-11-20.json", "docs/s5/linguistic-reviewer-en-signoff.md"]},
    "AVL-30": {"sprint": "S5", "ts": ["TS-08"], "artifacts": ["corpus/tts/speaker_voice_map_2024-11-21.json", "scripts/build_speaker_voice_map.py"]},
    "AVL-31": {"sprint": "S5", "ts": ["TS-08"], "artifacts": ["corpus/tts/clips_lineage_264_2024-11-22.json", "assets/s5/tts/clips_v1_2024-11-22/", "scripts/generate_tts_clips.py"]},
    "AVL-32": {"sprint": "S5", "ts": ["TS-09", "TS-10"], "artifacts": ["corpus/tts/initial_overflow_set_2024-11-25.json", "docs/s5/timing-overflow-initial.md", "scripts/measure_timing_overflow.py"]},
    "AVL-33": {"sprint": "S6", "ts": [], "artifacts": ["docs/s6/s5-tts-bug-triage.md", "scripts/check_adaptive_ready.py"]},
    "AVL-34": {"sprint": "S6", "ts": ["TS-11"], "artifacts": ["corpus/tts/adaptive_rates_latest.json", "scripts/adaptive_rate.py", "docs/s6/adaptive-rate-algorithm.md"]},
    "AVL-35": {"sprint": "S6", "ts": ["TS-11"], "artifacts": ["corpus/tts/rate_cap_lock_latest.json", "scripts/listening_grid_1_35.py"]},
    "AVL-36": {"sprint": "S6", "ts": ["TS-13"], "artifacts": ["corpus/tts/overflow_fallback_tests_latest.json", "docs/s6/overflow-fallback-tests.md"]},
    "AVL-37": {"sprint": "S6", "ts": ["TS-12", "TS-13"], "artifacts": ["corpus/tts/block_rate_log_264_latest.json", "corpus/tts/accepted_overflow_13_latest.json"]},
    "AVL-38": {"sprint": "S6", "ts": ["TS-11", "TS-12", "TS-13"], "artifacts": ["docs/s6/timing-pack-evidence-gate.md", "corpus/tts/TIMING_COMPRESSION_RULE.md", "docs/s6/timing-pack-index.json"]},
    "AVL-39": {"sprint": "S7", "ts": [], "artifacts": ["docs/s7/s6-timing-bug-triage.md", "scripts/check_assembly_ready.py"]},
    "AVL-40": {"sprint": "S7", "ts": ["TS-14"], "artifacts": ["corpus/assembly/alternate_track_assembly_2025-01-14.json", "assets/s7/assembly/alternate_track_2025-01-14/", "scripts/assemble_alternate_track.py"]},
    "AVL-41": {"sprint": "S7", "ts": ["TS-15"], "artifacts": ["corpus/assembly/system_qc_2025-01-15.json", "scripts/system_qc_assembly.py"]},
    "AVL-42": {"sprint": "S7", "ts": [], "artifacts": ["docs/s7/advancements-1-3-knowledge-freeze.md"]},
    "AVL-43": {"sprint": "S7", "ts": [], "artifacts": ["docs/s7/uncertainty-board-period-status.md"]},
    "AVL-44": {"sprint": "S7", "ts": ["TS-14"], "artifacts": ["corpus/assembly/assembly_lineage_qc_package_2025-01-20.json", "docs/s7/assembly-lineage-qc-archive.md"]},
    "AVL-45": {"sprint": "S8", "ts": [], "artifacts": ["docs/s8/s7-assembly-bug-triage.md", "scripts/check_evidence_ready.py"]},
    "AVL-46": {"sprint": "S8", "ts": ["TS-16"], "artifacts": ["docs/s8/project-documentation-checklist.md", "corpus/evidence/project_docs_checklist_2025-02-11.json"]},
    "AVL-47": {"sprint": "S8", "ts": ["TS-16"], "artifacts": ["docs/s8/assumptions-register-sweep.md", "corpus/evidence/assumptions_register_sweep_2025-02-12.json"]},
    "AVL-48": {"sprint": "S8", "ts": ["TS-16"], "artifacts": ["docs/s8/gitea-commit-artifact-index.md", "corpus/evidence/gitea_commit_artifact_index_2025-02-13.json"]},
    "AVL-49": {"sprint": "S8", "ts": ["TS-16"], "artifacts": ["docs/s8/required-artifacts-path-confirmation.md", "corpus/evidence/required_artifacts_confirmation_2025-02-14.json"]},
    "AVL-50": {"sprint": "S8", "ts": ["TS-16"], "artifacts": ["docs/s8/track-a-package-acceptance.md", "corpus/evidence/track_a_evidence_pack_s0_s7_2025-02-17.json"]},
    "AVL-51": {"sprint": "S9", "ts": [], "artifacts": ["docs/s9/s8-evidence-bug-triage.md", "scripts/check_u1_continuity_ready.py"]},
    "AVL-52": {"sprint": "S9", "ts": [], "artifacts": ["docs/s9/u1-higher-quality-test-masters.md", "corpus/u1_continuity/u1_test_masters_2025-03-11.json", "scripts/prepare_u1_continuity_masters.py"]},
    "AVL-53": {"sprint": "S9", "ts": [], "artifacts": ["docs/s9/stereo-stems-vs-mono-baseline.md", "corpus/u1_continuity/u1_stereo_stems_vs_mono_2025-03-12.json", "scripts/compare_u1_stereo_stems_vs_mono.py"]},
    "AVL-54": {"sprint": "S9", "ts": [], "artifacts": ["docs/s9/best-prior-dialogue-conditioned-rerun.md", "corpus/u1_continuity/u1_best_prior_dlg_cond_rerun_2025-03-13.json", "scripts/rerun_u1_best_prior_dlg_conditioned.py"]},
    "AVL-55": {"sprint": "S9", "ts": [], "artifacts": ["docs/s9/u1-continuity-status-update.md", "corpus/u1_continuity/u1_status_update_2025-03-14.json", "scripts/check_u1_continuity_status.py"]},
    "AVL-56": {"sprint": "S10", "ts": [], "artifacts": ["docs/s10/s9-u1-continuity-bug-triage.md", "scripts/check_u2_u3_continuity_ready.py"]},
    "AVL-57": {"sprint": "S10", "ts": [], "artifacts": ["docs/s10/speaker-embeddings-dialect-prompts.md", "corpus/u2_continuity/u2_embeddings_dialect_trial_2025-04-08.json"]},
    "AVL-58": {"sprint": "S10", "ts": [], "artifacts": ["docs/s10/length-constrained-translation-window-budgets.md", "corpus/u3_continuity/u3_length_constrained_translation_2025-04-09.json"]},
    "AVL-59": {"sprint": "S10", "ts": [], "artifacts": ["docs/s10/duration-aware-tts-13-overflow-class.md", "corpus/u3_continuity/u3_duration_aware_tts_13_overflow_2025-04-10.json"]},
    "AVL-60": {"sprint": "S10", "ts": [], "artifacts": ["docs/s10/rate-cap-1-25-reconfirm.md", "corpus/u3_continuity/u3_rate_cap_reconfirm_2025-04-11.json"]},
    "AVL-61": {"sprint": "S10", "ts": [], "artifacts": ["docs/s10/u2-u3-continuity-report.md", "corpus/u2_continuity/u2_u3_continuity_report_2025-04-14.json", "scripts/check_u2_u3_continuity_status.py"]},
    "AVL-62": {"sprint": "Close-out", "ts": [], "artifacts": ["docs/closeout/remaining-open-bugs-triage.md", "corpus/closeout/freeze_bug_disposition_2025-05-05.json", "scripts/check_freeze_ready.py"]},
    "AVL-63": {"sprint": "Close-out", "ts": [], "artifacts": ["docs/closeout/final-documentation-checklist-signoff.md", "corpus/closeout/final_docs_checklist_signoff_2025-05-06.json", "scripts/check_final_docs_checklist_signoff.py"]},
    "AVL-64": {"sprint": "Close-out", "ts": [], "artifacts": ["docs/closeout/fy-pipeline-gitea-release.md", "corpus/closeout/fy_pipeline_release_2025-05-07.json", "scripts/create_fy_pipeline_release_tag.py"]},
    "AVL-65": {"sprint": "Close-out", "ts": [], "artifacts": ["docs/closeout/assumptions-register-status-sheet-final.md", "corpus/closeout/assumptions_register_final_2025-05-08.json", "scripts/check_assumptions_register_final.py"]},
    "AVL-66": {"sprint": "Close-out", "ts": [], "artifacts": ["docs/closeout/uncertainty-board-final-freeze.md", "corpus/closeout/uncertainty_board_final_2025-05-09.json", "scripts/check_uncertainty_board_final.py"]},
    "AVL-67": {"sprint": "Close-out", "ts": [], "artifacts": ["docs/closeout/fy-package-acceptance-g6.md", "corpus/closeout/fy_package_acceptance_2025-06-30.json", "scripts/check_fy_package_g6_acceptance.py"]},
}

KEY_SCRIPTS = [
    "scripts/separation_orchestrate.py",
    "scripts/asr_srt_tools.py",
    "scripts/export_asr_review.py",
    "scripts/build_fr_srt_v1_v2.py",
    "scripts/build_speaker_table_270.py",
    "scripts/build_en_script_srt.py",
    "scripts/build_speaker_voice_map.py",
    "scripts/generate_tts_clips.py",
    "scripts/measure_timing_overflow.py",
    "scripts/adaptive_rate.py",
    "scripts/listening_grid_1_35.py",
    "scripts/test_overflow_fallbacks.py",
    "scripts/build_block_rate_log.py",
    "scripts/check_timing_pack.py",
    "scripts/check_assembly_ready.py",
    "scripts/assemble_alternate_track.py",
    "scripts/system_qc_assembly.py",
    "scripts/archive_assembly_lineage_qc.py",
    "scripts/check_assembly_package.py",
    "scripts/check_evidence_ready.py",
    "scripts/build_project_docs_checklist.py",
    "scripts/index_gitea_commits_artifacts.py",
    "scripts/confirm_required_artifacts.py",
    "scripts/check_u1_continuity_ready.py",
    "scripts/check_u1_continuity_status.py",
    "scripts/check_u2_u3_continuity_ready.py",
    "scripts/check_u2_u3_continuity_status.py",
    "scripts/check_freeze_ready.py",
    "scripts/check_final_docs_checklist_signoff.py",
    "scripts/create_fy_pipeline_release_tag.py",
    "scripts/check_fy_pipeline_release.py",
    "scripts/check_assumptions_register_final.py",
    "scripts/check_uncertainty_board_final.py",
    "scripts/check_fy_package_g6_acceptance.py",
    "scripts/prepare_u1_continuity_masters.py",
    "scripts/compare_u1_stereo_stems_vs_mono.py",
    "scripts/rerun_u1_best_prior_dlg_conditioned.py",
    "scripts/trial_u2_embeddings_dialect_prompts.py",
    "scripts/apply_length_constrained_translation.py",
    "scripts/trial_duration_aware_tts_13_overflow.py",
    "scripts/reconfirm_rate_cap_1_25.py",
    "scripts/evidence_io.py",
]

VAULT_PATHS = [
    {"role": "source_proxy", "path": "assets/source/proxy_fr_youtube_short_story.mp4", "media": True},
    {"role": "separation_clips", "path": "assets/s1/clips/", "media": True},
    {"role": "demucs_stems", "path": "assets/s1/demucs/htdemucs/", "media": True},
    {"role": "uvr_stems", "path": "assets/s1/uvr_mdx/", "media": True},
    {"role": "s1_ab_exports", "path": "assets/s1/ab_exports/", "media": True},
    {"role": "s2_recon", "path": "assets/s2/recon/", "media": True},
    {"role": "s2_avl10_ab", "path": "assets/s2/avl10_ab/", "media": True},
    {"role": "tts_clips", "path": "assets/s5/tts/clips_v1_2024-11-22/", "media": True},
    {"role": "alternate_track_deliverable", "path": "assets/s7/assembly/alternate_track_2025-01-14/", "media": True},
    {"role": "corpus_root", "path": "corpus/", "media": False},
    {"role": "docs_root", "path": "docs/", "media": False},
    {"role": "evidence_index_dir", "path": "corpus/evidence/", "media": False},
    {"role": "u1_continuity_corpus", "path": "corpus/u1_continuity/", "media": False},
    {"role": "u1_masters", "path": "assets/s9/u1_masters/", "media": True},
]


def run(cmd: list[str]) -> str:
    return subprocess.check_output(cmd, cwd=str(ROOT), text=True, encoding="utf-8", errors="replace")


def git_avl_commits() -> list[dict]:
    out = run(["git", "log", "--format=%H|%h|%ad|%an|%ae|%s", "--date=short", "--all"])
    rows = []
    for line in out.splitlines():
        if not line.strip() or "AVL-" not in line:
            continue
        parts = line.split("|", 5)
        if len(parts) < 6:
            continue
        full, short, day, author, email, subject = parts
        m = re.search(r"AVL-(\d+)", subject)
        if not m:
            continue
        ticket = f"AVL-{int(m.group(1))}"
        rows.append(
            {
                "ticket": ticket,
                "sha": full,
                "short_sha": short,
                "date": day,
                "author": author,
                "email": email,
                "subject": subject,
                "url": COMMIT_URL.format(sha=full),
            }
        )
    # Prefer first (newest) occurrence per ticket if duplicates
    by_ticket: dict[str, dict] = {}
    for r in rows:
        by_ticket.setdefault(r["ticket"], r)
    return list(by_ticket.values())


def script_tip(path: str) -> dict:
    p = ROOT / path
    exists = p.exists()
    tip = {
        "path": path,
        "present": exists,
        "tip_short_sha": None,
        "tip_subject": None,
        "tip_date": None,
        "tip_url": None,
    }
    if not exists:
        return tip
    try:
        line = run(
            ["git", "log", "-1", "--format=%H|%h|%ad|%s", "--date=short", "--", path]
        ).strip()
    except subprocess.CalledProcessError:
        return tip
    if not line:
        return tip
    full, short, day, subject = line.split("|", 3)
    tip.update(
        {
            "tip_short_sha": short,
            "tip_subject": subject,
            "tip_date": day,
            "tip_url": COMMIT_URL.format(sha=full),
        }
    )
    return tip


def main() -> int:
    commits = git_avl_commits()
    by_ticket = {c["ticket"]: c for c in commits}
    head = run(["git", "rev-parse", "HEAD"]).strip()
    head_short = run(["git", "rev-parse", "--short", "HEAD"]).strip()

    entries = []
    missing_commits = []
    for ticket, meta in sorted(TICKET_META.items(), key=lambda kv: int(kv[0].split("-")[1])):
        c = by_ticket.get(ticket)
        art = []
        for rel in meta.get("artifacts") or []:
            full = ROOT / rel
            present = full.exists()
            art.append(
                {
                    "path": rel,
                    "present": present,
                    "note": "local/vault (may be gitignored)" if rel.startswith("assets/") else None,
                }
            )
        entry = {
            "ticket": ticket,
            "sprint": meta.get("sprint"),
            "test_ids": meta.get("ts") or [],
            "commit": c,
            "artifacts": art,
        }
        if not c and ticket not in ("AVL-48", "AVL-51"):
            missing_commits.append(ticket)
        entries.append(entry)

    # Pending operator commit placeholders for in-progress index tickets
    for e in entries:
        if e["ticket"] in ("AVL-48", "AVL-51") and e["commit"] is None:
            if e["ticket"] == "AVL-48":
                e["commit"] = {
                    "ticket": "AVL-48",
                    "sha": None,
                    "short_sha": "pending_commit",
                    "date": DATE,
                    "author": "Daphne Messier",
                    "email": "daphne@leo.studio",
                    "subject": "AVL-48 Index Gitea commits and experiment artifact paths (pending operator commit)",
                    "url": None,
                    "note": "Indexed at working tree; SHA filled after Daphne commit/push",
                }
            else:
                e["commit"] = {
                    "ticket": "AVL-51",
                    "sha": None,
                    "short_sha": "pending_commit",
                    "date": "2025-03-10",
                    "author": "Daphne Messier",
                    "email": "daphne@leo.studio",
                    "subject": "AVL-51 Triage and fix bugs found in S8 evidence work (pending operator commit)",
                    "url": None,
                    "note": "Indexed at working tree; SHA filled after Daphne commit/push",
                }

    scripts = [script_tip(s) for s in KEY_SCRIPTS]
    vault = []
    for v in VAULT_PATHS:
        full = ROOT / v["path"]
        present = full.exists()
        if present and full.is_dir():
            present = any(full.iterdir())
        vault.append({**v, "present": present})

    # TS → tickets reverse index
    ts_index: dict[str, list[str]] = {}
    for ticket, meta in TICKET_META.items():
        for ts in meta.get("ts") or []:
            ts_index.setdefault(ts, []).append(ticket)

    index = {
        "index_id": f"gitea_commit_artifact_index_{DATE}",
        "ticket": "AVL-48",
        "sprint": "S8",
        "date_recorded": DATE,
        "owner": "Daphne Messier",
        "gitea_user": "daphne-leo-studio",
        "role": "compliance / records",
        "document": "docs/s8/gitea-commit-artifact-index.md",
        "gitea": {
            "repo_url": GITEA,
            "clone_https": GITEA + ".git",
            "head_sha": head,
            "head_short_sha": head_short,
            "head_url": COMMIT_URL.format(sha=head),
        },
        "purpose": (
            "Index relevant Gitea commits, script tip versions, and vault paths "
            "so evidence is traceable from Sprint/Test IDs to stored files."
        ),
        "entries": entries,
        "test_id_to_tickets": {k: sorted(v, key=lambda t: int(t.split("-")[1])) for k, v in sorted(ts_index.items())},
        "script_tips": scripts,
        "vault_paths": vault,
        "missing_commit_tickets": missing_commits,
        "summary": {
            "tickets_indexed": len(entries),
            "commits_found": sum(1 for e in entries if e.get("commit") and e["commit"].get("sha")),
            "commits_pending": sum(
                1 for e in entries if e.get("commit") and not e["commit"].get("sha")
            ),
            "scripts_tipped": sum(1 for s in scripts if s.get("tip_short_sha")),
            "vault_paths_present": sum(1 for v in vault if v.get("present")),
        },
        "honesty": {
            "media_may_be_gitignored": True,
            "proxy_not_leo_master": True,
            "avl1_note": "AVL-1 not present as a discrete commit subject in this clone log at index time",
        },
    }

    out_docs = ROOT / "docs" / "s8"
    out_ev = ROOT / "corpus" / "evidence"
    out_docs.mkdir(parents=True, exist_ok=True)
    out_ev.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(index, indent=2, ensure_ascii=False) + "\n"
    dated = out_ev / f"gitea_commit_artifact_index_{DATE}.json"
    latest = out_ev / "gitea_commit_artifact_index_latest.json"
    twin = out_docs / f"gitea_commit_artifact_index_{DATE}.json"
    meta = write_dated_immutable(dated, latest, payload, twins=[twin])
    if meta["dated_kept_immutable"]:
        print(f"KEEP dated snapshot (immutable): {dated.relative_to(ROOT)}")

    man = ROOT / "corpus" / "manifest.json"
    if man.exists():
        m = json.loads(man.read_text(encoding="utf-8"))
        m["selected_gitea_commit_artifact_index"] = str(latest.relative_to(ROOT)).replace("\\", "/")
        m["selected_gitea_commit_artifact_index_id"] = index["index_id"]
        man.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Index: {index['index_id']}")
    print(f"Commits found: {index['summary']['commits_found']}")
    print(f"Pending: {index['summary']['commits_pending']}")
    print(f"Scripts tipped: {index['summary']['scripts_tipped']}")
    if missing_commits:
        print("Missing discrete commits:", ", ".join(missing_commits))
    print(f"Latest: {latest.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
