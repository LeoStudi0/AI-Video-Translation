#!/usr/bin/env python3
"""
AVL-63 — Verify final documentation checklist sign-off (Daphne).

Fail closed if freeze gate fails, any required path is Missing, or
sign-off is not Complete by Daphne Messier.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "closeout" / "final-documentation-checklist-signoff.md"
SNAP = ROOT / "corpus" / "closeout" / "final_docs_checklist_signoff_latest.json"
EVIDENCE_LATEST = ROOT / "corpus" / "evidence" / "project_docs_checklist_latest.json"
DATED = ROOT / "corpus" / "evidence" / "project_docs_checklist_2025-05-06.json"
PRIOR = ROOT / "corpus" / "evidence" / "project_docs_checklist_2025-02-11.json"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    errors: list[str] = []

    r = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_freeze_ready.py")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    if r.stdout:
        print(r.stdout.rstrip())
    if r.returncode != 0:
        errors.append("check_freeze_ready.py failed")
        if r.stderr:
            print(r.stderr.rstrip(), file=sys.stderr)

    for label, path in {
        "signoff_doc": DOC,
        "closeout_latest": SNAP,
        "evidence_latest": EVIDENCE_LATEST,
        "dated_2025_05_06": DATED,
        "prior_avl46_immutable": PRIOR,
    }.items():
        if not path.exists():
            errors.append(f"missing {label}: {path.relative_to(ROOT).as_posix()}")

    for snap_path in (SNAP, EVIDENCE_LATEST):
        if not snap_path.exists():
            continue
        data = load_json(snap_path)
        if data.get("ticket") != "AVL-63":
            errors.append(f"{snap_path.name}: ticket is {data.get('ticket')!r}, expected AVL-63")
        summary = data.get("summary") or {}
        if summary.get("missing") != 0:
            errors.append(f"{snap_path.name}: missing={summary.get('missing')}, expected 0")
        if summary.get("all_required_present") is not True:
            errors.append(f"{snap_path.name}: all_required_present must be true")
        sign = data.get("sign_off") or {}
        if sign.get("name") != "Daphne Messier":
            errors.append(f"{snap_path.name}: sign_off.name must be Daphne Messier")
        if sign.get("decision") != "Complete":
            errors.append(f"{snap_path.name}: sign_off.decision must be Complete")
        if sign.get("checklist_complete") is not True:
            errors.append(f"{snap_path.name}: sign_off.checklist_complete must be true")
        if sign.get("date") != "2025-05-06":
            errors.append(f"{snap_path.name}: sign_off.date must be 2025-05-06")

        for sec in data.get("sections") or []:
            for item in sec.get("items") or []:
                if item.get("status") == "Missing":
                    errors.append(f"Missing item {item.get('id')}: {item.get('path')}")
                if item.get("status") == "Present" and not item.get("location"):
                    errors.append(f"{item.get('id')} Present but location empty")

    if DOC.exists():
        text = DOC.read_text(encoding="utf-8", errors="replace")
        lowered = text.lower()
        if "daphne messier" not in lowered:
            errors.append("sign-off doc missing Daphne Messier")
        if "complete" not in lowered:
            errors.append("sign-off doc missing Complete decision")
        if "present" not in lowered or "missing" not in lowered or "location" not in lowered:
            errors.append("sign-off doc missing Present/Missing/Location pass language")

    if PRIOR.exists() and DATED.exists():
        # Prior AVL-46 freeze must remain on disk (immutability)
        prior = load_json(PRIOR)
        if prior.get("ticket") != "AVL-46":
            errors.append("AVL-46 prior checklist ticket mutated")
        if prior.get("date_recorded") != "2025-02-11":
            errors.append("AVL-46 prior checklist date mutated")

    if errors:
        print("FAIL - final documentation checklist sign-off invalid", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print("OK - final documentation checklist signed off")
    print("  Daphne Messier Complete; all required paths Present with Location")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
