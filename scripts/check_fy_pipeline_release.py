#!/usr/bin/env python3
"""
AVL-64 — Verify FY pipeline Gitea release tag is recorded in evidence index.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAG_NAME = "fy2024-2025-pipeline-v1.0"
DOC = ROOT / "docs" / "closeout" / "fy-pipeline-gitea-release.md"
SNAP = ROOT / "corpus" / "closeout" / "fy_pipeline_release_latest.json"
DATED = ROOT / "corpus" / "closeout" / "fy_pipeline_release_2025-05-07.json"
IDX = ROOT / "corpus" / "evidence" / "gitea_commit_artifact_index_latest.json"
PRIOR_IDX = ROOT / "corpus" / "evidence" / "gitea_commit_artifact_index_2025-02-13.json"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    errors: list[str] = []

    for label, path in {
        "doc": DOC,
        "latest": SNAP,
        "dated": DATED,
        "index_latest": IDX,
        "index_avl48_freeze": PRIOR_IDX,
    }.items():
        if not path.exists():
            errors.append(f"missing {label}: {path.relative_to(ROOT).as_posix()}")

    try:
        tags = subprocess.check_output(
            ["git", "tag", "-l", TAG_NAME], cwd=str(ROOT), text=True
        ).strip()
    except subprocess.CalledProcessError as e:
        errors.append(f"git tag list failed: {e}")
        tags = ""
    if tags != TAG_NAME:
        errors.append(f"git tag {TAG_NAME!r} not found locally")

    if SNAP.exists():
        data = load_json(SNAP)
        if data.get("ticket") != "AVL-64":
            errors.append(f"release ticket is {data.get('ticket')!r}, expected AVL-64")
        rel = data.get("release") or {}
        if rel.get("tag") != TAG_NAME:
            errors.append(f"release.tag is {rel.get('tag')!r}, expected {TAG_NAME}")
        if not rel.get("tag_sha"):
            errors.append("release.tag_sha missing")
        gitea = data.get("gitea") or {}
        if gitea.get("tag_name") != TAG_NAME:
            errors.append("gitea.tag_name mismatch")
        if data.get("summary", {}).get("tag_recorded") is not True:
            errors.append("summary.tag_recorded must be true")
        missing = data.get("summary", {}).get("missing_paths") or []
        if missing:
            errors.append("release inventory has missing paths: " + ", ".join(missing))

    if IDX.exists():
        idx = load_json(IDX)
        fr = idx.get("fy_pipeline_release") or {}
        if fr.get("tag_name") != TAG_NAME:
            errors.append(
                f"evidence index fy_pipeline_release.tag_name is {fr.get('tag_name')!r}, "
                f"expected {TAG_NAME}"
            )
        if fr.get("ticket") != "AVL-64":
            errors.append("evidence index fy_pipeline_release.ticket must be AVL-64")

    if PRIOR_IDX.exists():
        prior = load_json(PRIOR_IDX)
        if prior.get("ticket") != "AVL-48":
            errors.append("AVL-48 dated index ticket mutated")
        if "fy_pipeline_release" in prior:
            errors.append("AVL-48 dated freeze must not contain fy_pipeline_release")

    if DOC.exists():
        text = DOC.read_text(encoding="utf-8", errors="replace")
        if TAG_NAME not in text:
            errors.append("release doc missing tag name")
        if "evidence index" not in text.lower():
            errors.append("release doc missing evidence index language")

    man = ROOT / "corpus" / "manifest.json"
    if man.exists():
        m = load_json(man)
        if m.get("fy_pipeline_release_tag") != TAG_NAME:
            errors.append("manifest.fy_pipeline_release_tag mismatch")

    if errors:
        print("FAIL - FY pipeline release not recorded", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print("OK - FY pipeline Gitea release recorded")
    print(f"  Tag {TAG_NAME} present; evidence index + manifest updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
