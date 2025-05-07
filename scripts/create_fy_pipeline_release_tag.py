#!/usr/bin/env python3
"""
AVL-64 — Create Gitea FY pipeline release tag and evidence record.

Tags the pipeline scripts/configs used across the project span
(1 Jul 2024 – 30 Jun 2025) in leo-studio/ai-video. Records tag name
in the evidence index (latest pointer; AVL-48 dated freeze kept).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from evidence_io import write_dated_immutable  # noqa: E402

DATE = "2025-05-07"
TICKET = "AVL-64"
TAG_NAME = "fy2024-2025-pipeline-v1.0"
GITEA = "https://gitea.personalsoftware.space/leo-studio/ai-video"

# Pipeline scripts used during FY (S0–S10 + Close-out gates through AVL-63)
PIPELINE_SCRIPTS = sorted(
    p.relative_to(ROOT).as_posix()
    for p in (ROOT / "scripts").glob("*.py")
)

PIPELINE_CONFIGS = [
    ".env.example",
    "requirements-asr.txt",
    "requirements-separation.txt",
    "corpus/manifest.json",
    "corpus/TTS_RULE_LOCK.md",
    "corpus/tts/TIMING_COMPRESSION_RULE.md",
    "corpus/tts/speaker_voice_map_latest.json",
    "corpus/tts/voice_lookup_latest.json",
    "corpus/tts/rate_cap_lock_latest.json",
    "corpus/tts/adaptive_rates_latest.json",
    "corpus/tts/block_rate_log_264_latest.json",
    "corpus/tts/accepted_overflow_13_latest.json",
]


def run(args: list[str]) -> str:
    return subprocess.check_output(args, cwd=str(ROOT), text=True).strip()


def ensure_tag(head: str) -> dict:
    existing = run(["git", "tag", "-l", TAG_NAME])
    if existing == TAG_NAME:
        pointed = run(["git", "rev-list", "-n", "1", TAG_NAME])
        return {
            "created": False,
            "already_existed": True,
            "tag": TAG_NAME,
            "tag_sha": pointed,
            "matches_head": pointed == head,
        }

    message = (
        f"{TICKET} FY pipeline release {TAG_NAME}\n\n"
        "Pipeline scripts and configs used during project span "
        "1 Jul 2024 – 30 Jun 2025 (leo-studio/ai-video).\n"
        "Proxy practice trail; does not claim Leo master automation."
    )
    subprocess.check_call(
        ["git", "tag", "-a", TAG_NAME, "-m", message, head],
        cwd=str(ROOT),
    )
    return {
        "created": True,
        "already_existed": False,
        "tag": TAG_NAME,
        "tag_sha": head,
        "matches_head": True,
    }


def main() -> int:
    head = run(["git", "rev-parse", "HEAD"])
    head_short = run(["git", "rev-parse", "--short", "HEAD"])
    head_subject = run(["git", "log", "-1", "--format=%s"])

    tag_meta = ensure_tag(head)
    tag_sha = tag_meta["tag_sha"]
    tag_short = tag_sha[:7]

    scripts = []
    for rel in PIPELINE_SCRIPTS:
        full = ROOT / rel
        scripts.append({"path": rel, "present": full.exists()})

    configs = []
    for rel in PIPELINE_CONFIGS:
        full = ROOT / rel
        configs.append({"path": rel, "present": full.exists()})

    missing = [x["path"] for x in scripts + configs if not x["present"]]

    release = {
        "ticket": TICKET,
        "sprint": "Close-out",
        "date_recorded": DATE,
        "owner": "Emil Karachun",
        "gitea_user": "emil-leo-studio",
        "document": "docs/closeout/fy-pipeline-gitea-release.md",
        "purpose": (
            "Tag/release pipeline scripts and configs used during the FY "
            "project span; record tag name in evidence index."
        ),
        "gitea": {
            "repo_url": GITEA,
            "clone_https": GITEA + ".git",
            "tag_name": TAG_NAME,
            "tag_url": f"{GITEA}/releases/tag/{TAG_NAME}",
            "tag_commit_url": f"{GITEA}/src/tag/{TAG_NAME}",
            "annotated": True,
        },
        "release": {
            "tag": TAG_NAME,
            "tag_sha": tag_sha,
            "tag_short_sha": tag_short,
            "head_at_tag_create": head,
            "head_short_sha": head_short,
            "head_subject": head_subject,
            "tag_create_meta": tag_meta,
            "project_span": "2024-07-01 .. 2025-06-30",
            "scope": "pipeline_scripts_and_configs_proxy_practice",
        },
        "pipeline_scripts": scripts,
        "pipeline_configs": configs,
        "summary": {
            "scripts_total": len(scripts),
            "scripts_present": sum(1 for s in scripts if s["present"]),
            "configs_total": len(configs),
            "configs_present": sum(1 for c in configs if c["present"]),
            "missing_paths": missing,
            "tag_recorded": True,
        },
        "push_note": (
            f"After committing AVL-64 docs, push tag with: "
            f"git push origin {TAG_NAME}"
        ),
        "honesty": {
            "proxy_not_leo_master": True,
            "tag_points_at_avl63_exit_before_avl64_docs_commit": True,
            "avl64_docs_may_land_in_later_commit": True,
        },
        "acceptance": {
            "role": "AI Developer",
            "name": "Emil Karachun",
            "decision": f"Record FY pipeline tag {TAG_NAME} in evidence index",
            "date": DATE,
        },
    }

    out_docs = ROOT / "docs" / "closeout"
    out_corp = ROOT / "corpus" / "closeout"
    out_docs.mkdir(parents=True, exist_ok=True)
    out_corp.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(release, indent=2, ensure_ascii=False) + "\n"
    dated = out_corp / f"fy_pipeline_release_{DATE}.json"
    latest = out_corp / "fy_pipeline_release_latest.json"
    twin = out_docs / f"fy_pipeline_release_{DATE}.json"
    meta = write_dated_immutable(dated, latest, payload, twins=[twin])
    if meta["dated_kept_immutable"]:
        print(f"KEEP dated snapshot (immutable): {dated.relative_to(ROOT)}")

    # Record tag name on living Gitea evidence index (do not rewrite AVL-48 dated freeze)
    idx_latest = ROOT / "corpus" / "evidence" / "gitea_commit_artifact_index_latest.json"
    if idx_latest.exists():
        idx = json.loads(idx_latest.read_text(encoding="utf-8"))
        idx["fy_pipeline_release"] = {
            "ticket": TICKET,
            "date_recorded": DATE,
            "tag_name": TAG_NAME,
            "tag_sha": tag_sha,
            "tag_short_sha": tag_short,
            "tag_url": f"{GITEA}/releases/tag/{TAG_NAME}",
            "evidence": str(dated.relative_to(ROOT)).replace("\\", "/"),
            "document": "docs/closeout/fy-pipeline-gitea-release.md",
        }
        idx_latest.write_text(json.dumps(idx, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Updated evidence index latest with tag {TAG_NAME}")

    man = ROOT / "corpus" / "manifest.json"
    if man.exists():
        m = json.loads(man.read_text(encoding="utf-8"))
        m["selected_fy_pipeline_release"] = str(dated.relative_to(ROOT)).replace("\\", "/")
        m["selected_fy_pipeline_release_id"] = f"fy_pipeline_release_{DATE}"
        m["fy_pipeline_release_tag"] = TAG_NAME
        man.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Markdown release record
    lines = [
        "# Close-out — Gitea FY pipeline tag release",
        "",
        f"**YouTrack:** {TICKET}",
        "**Sprint:** Close-out (5 May – 30 Jun 2025)",
        f"**Date recorded:** {DATE}",
        "**Owner:** Emil Karachun (`emil-leo-studio`)",
        f"**Status:** Complete — tag `{TAG_NAME}` recorded in evidence index",
        f"**Machine snapshot:** `corpus/closeout/fy_pipeline_release_{DATE}.json`",
        "**Latest pointer:** `corpus/closeout/fy_pipeline_release_latest.json`",
        "**Verify:** `python scripts/check_fy_pipeline_release.py`",
        "",
        "## Purpose",
        "",
        "Tag/release the **pipeline scripts and configs** used during the project span "
        "(1 Jul 2024 – 30 Jun 2025) in `leo-studio/ai-video`. Record the **tag name** in the evidence index.",
        "",
        "## Release tag",
        "",
        "| Field | Value |",
        "|-------|--------|",
        f"| **Tag name** | `{TAG_NAME}` |",
        f"| **Annotated** | Yes |",
        f"| **Target SHA** | `{tag_sha}` (`{tag_short}`) |",
        f"| **HEAD subject at tag** | {head_subject} |",
        f"| **Gitea tag URL** | {GITEA}/releases/tag/{TAG_NAME} |",
        f"| **Repo** | {GITEA} |",
        f"| **Project span** | 1 Jul 2024 – 30 Jun 2025 |",
        "",
        "### Create / verify (local)",
        "",
        "```bash",
        f"python scripts/create_fy_pipeline_release_tag.py   # idempotent; creates {TAG_NAME} if missing",
        f"git show {TAG_NAME}",
        f"git push origin {TAG_NAME}   # after AVL-64 docs commit, when ready",
        "```",
        "",
        "### Evidence index record",
        "",
        "Living pointer `corpus/evidence/gitea_commit_artifact_index_latest.json` includes:",
        "",
        "```json",
        f'  "fy_pipeline_release": {{ "tag_name": "{TAG_NAME}", "ticket": "{TICKET}" }}',
        "```",
        "",
        "AVL-48 dated freeze `gitea_commit_artifact_index_2025-02-13.json` is **not** rewritten.",
        "",
        "## Pipeline scripts inventory",
        "",
        f"**Count:** {len(scripts)} present under `scripts/*.py`",
        "",
        "| Path | Present |",
        "|------|---------|",
    ]
    for s in scripts:
        lines.append(f"| `{s['path']}` | {s['present']} |")
    lines.extend(
        [
            "",
            "## Pipeline configs inventory",
            "",
            "| Path | Present |",
            "|------|---------|",
        ]
    )
    for c in configs:
        lines.append(f"| `{c['path']}` | {c['present']} |")
    lines.extend(
        [
            "",
            "## Honesty",
            "",
            "- Tag freezes the **proxy practice** pipeline trail through AVL-63 checklist exit.",
            "- Does **not** claim Leo ~270-block / 10-speaker master automation.",
            "- AVL-64 documentation commit may land **after** the tagged SHA; tag still names the FY script freeze.",
            "",
            "## Acceptance",
            "",
            "| Role | Name | Decision | Date |",
            "|------|------|----------|------|",
            f"| AI Developer | Emil Karachun | **Record** tag `{TAG_NAME}` in evidence index | {DATE} |",
            "",
            "## Record location",
            "",
            "| Artifact | Path |",
            "|----------|------|",
            "| This note | `docs/closeout/fy-pipeline-gitea-release.md` |",
            f"| Snapshot | `corpus/closeout/fy_pipeline_release_{DATE}.json` |",
            "| Evidence index (latest) | `corpus/evidence/gitea_commit_artifact_index_latest.json` |",
            "| Tag creator | `scripts/create_fy_pipeline_release_tag.py` |",
            "",
        ]
    )
    doc = out_docs / "fy-pipeline-gitea-release.md"
    doc.write_text("\n".join(lines), encoding="utf-8")

    print(f"Tag: {TAG_NAME} -> {tag_short} ({'created' if tag_meta['created'] else 'exists'})")
    print(f"Scripts: {release['summary']['scripts_present']}/{release['summary']['scripts_total']}")
    print(f"Configs: {release['summary']['configs_present']}/{release['summary']['configs_total']}")
    if missing:
        print("MISSING:", ", ".join(missing))
        return 1
    print(f"Doc: {doc.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
