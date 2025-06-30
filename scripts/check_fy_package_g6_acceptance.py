#!/usr/bin/env python3
"""
AVL-67 — Verify GATE G6 / Sprint Close FY package acceptance.

Requires evidence pack, assembly, uncertainty board, and checklist
pointers Accepted under Technical Direction (Olivier).
Does not close U1/U2/U3 or rewrite AVL-12 / Track A.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "closeout" / "fy-package-acceptance-g6.md"
SNAP = ROOT / "corpus" / "closeout" / "fy_package_acceptance_latest.json"
DATED = ROOT / "corpus" / "closeout" / "fy_package_acceptance_2025-06-30.json"

REQUIRED_GATES = (
    "check_evidence_ready.py",
    "check_freeze_ready.py",
    "check_final_docs_checklist_signoff.py",
    "check_assumptions_register_final.py",
    "check_uncertainty_board_final.py",
)

REQUIRED_PATHS = {
    "track_a": ROOT / "docs" / "s8" / "track-a-package-acceptance.md",
    "assembly_pkg": ROOT
    / "corpus"
    / "assembly"
    / "assembly_lineage_qc_package_latest.json",
    "uncertainty_final": ROOT / "docs" / "closeout" / "uncertainty-board-final-freeze.md",
    "checklist_final": ROOT
    / "docs"
    / "closeout"
    / "final-documentation-checklist-signoff.md",
    "u1_continuity": ROOT / "docs" / "s9" / "u1-continuity-status-update.md",
    "u2u3_continuity": ROOT / "docs" / "s10" / "u2-u3-continuity-report.md",
    "avl12": ROOT / "docs" / "s2" / "u1-decision-alternate-track.md",
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    errors: list[str] = []

    for script in REQUIRED_GATES:
        r = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / script)],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        if r.stdout:
            print(r.stdout.rstrip())
        if r.returncode != 0:
            errors.append(f"{script} failed")
            if r.stderr:
                print(r.stderr.rstrip(), file=sys.stderr)

    for label, path in {
        "g6_doc": DOC,
        "latest": SNAP,
        "dated": DATED,
        **REQUIRED_PATHS,
    }.items():
        if not path.exists():
            errors.append(f"missing {label}: {path.relative_to(ROOT).as_posix()}")

    if SNAP.exists():
        data = load_json(SNAP)
        if data.get("ticket") != "AVL-67":
            errors.append(f"ticket is {data.get('ticket')!r}, expected AVL-67")
        if data.get("decision") != "Accepted":
            errors.append(f"decision is {data.get('decision')!r}, expected Accepted")
        if data.get("gate_id") != "G6":
            errors.append(f"gate_id is {data.get('gate_id')!r}, expected G6")
        if data.get("sprint_close") is not True:
            errors.append("sprint_close must be true")
        if data.get("span_end") != "2025-06-30":
            errors.append("span_end must be 2025-06-30")

        pillars = data.get("pillars") or {}
        for key in ("evidence_pack", "assembly", "uncertainty_board", "checklist"):
            if key not in pillars:
                errors.append(f"missing pillars.{key}")

        board = (pillars.get("uncertainty_board") or {}).get("statuses") or {}
        if board.get("U1") != "Open":
            errors.append("U1 must remain Open after G6")
        if board.get("U2") != "Partially resolved":
            errors.append("U2 must remain Partially resolved after G6")
        if board.get("U3") != "Partially resolved":
            errors.append("U3 must remain Partially resolved after G6")

        sig = data.get("signature") or {}
        if sig.get("name") != "Olivier Gingras-Audet":
            errors.append("signature.name must be Olivier Gingras-Audet")
        if sig.get("decision") != "Accepted":
            errors.append("signature.decision must be Accepted")
        if sig.get("date") != "2025-06-30":
            errors.append("signature.date must be 2025-06-30")

        for claim in (
            "labour_savings",
            "u1_closed",
            "u2_closed",
            "u3_closed",
            "rewrite_avl12",
            "rewrite_track_a",
        ):
            if claim not in (data.get("forbidden_claims") or []):
                errors.append(f"forbidden_claims missing {claim}")

    if DOC.exists():
        text = DOC.read_text(encoding="utf-8", errors="replace")
        lowered = text.lower()
        if "gate g6" not in lowered and "g6" not in lowered:
            errors.append("acceptance doc missing GATE G6")
        if "sprint close" not in lowered:
            errors.append("acceptance doc missing Sprint Close")
        if "olivier gingras-audet" not in lowered:
            errors.append("acceptance doc missing Olivier signature")
        if "**accepted**" not in lowered and "| **accepted** |" not in lowered:
            if "accepted" not in lowered:
                errors.append("acceptance doc missing Accepted decision")

    if errors:
        print("FAIL - GATE G6 FY package acceptance invalid", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print("OK - GATE G6 / Sprint Close accepted")
    print("  FY package Accepted by Olivier; U1 Open; U2/U3 Partial unchanged")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
