#!/usr/bin/env python3
"""
AVL-66 — Verify final uncertainty board freeze (U1 Open; U2/U3 Partial).

Requires continuity report links and forbids Closed claims.
Does not rewrite AVL-12 or mutate S7 period board dated freeze.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "closeout" / "uncertainty-board-final-freeze.md"
SNAP = ROOT / "corpus" / "closeout" / "uncertainty_board_final_latest.json"
DATED = ROOT / "corpus" / "closeout" / "uncertainty_board_final_2025-05-09.json"
PRIOR = ROOT / "docs" / "s7" / "uncertainty-board-period-status.md"
U1_DOC = ROOT / "docs" / "s9" / "u1-continuity-status-update.md"
U2U3_DOC = ROOT / "docs" / "s10" / "u2-u3-continuity-report.md"
U1_JSON = ROOT / "corpus" / "u1_continuity" / "u1_status_update_latest.json"
U2U3_JSON = ROOT / "corpus" / "u2_continuity" / "u2_u3_continuity_report_latest.json"
AVL12 = ROOT / "docs" / "s2" / "u1-decision-alternate-track.md"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    errors: list[str] = []

    r = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_u1_continuity_status.py")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    if r.stdout:
        print(r.stdout.rstrip())
    if r.returncode != 0:
        errors.append("check_u1_continuity_status.py failed")
        if r.stderr:
            print(r.stderr.rstrip(), file=sys.stderr)

    r2 = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_u2_u3_continuity_status.py")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    if r2.stdout:
        print(r2.stdout.rstrip())
    if r2.returncode != 0:
        errors.append("check_u2_u3_continuity_status.py failed")
        if r2.stderr:
            print(r2.stderr.rstrip(), file=sys.stderr)

    for label, path in {
        "freeze_doc": DOC,
        "latest": SNAP,
        "dated": DATED,
        "prior_s7": PRIOR,
        "u1_report": U1_DOC,
        "u2u3_report": U2U3_DOC,
        "u1_json": U1_JSON,
        "u2u3_json": U2U3_JSON,
        "avl12": AVL12,
    }.items():
        if not path.exists():
            errors.append(f"missing {label}: {path.relative_to(ROOT).as_posix()}")

    if SNAP.exists():
        data = load_json(SNAP)
        if data.get("ticket") != "AVL-66":
            errors.append(f"ticket is {data.get('ticket')!r}, expected AVL-66")
        if data.get("frozen") is not True:
            errors.append("frozen must be true")

        board = data.get("board") or {}
        if board.get("U1") != "Open":
            errors.append(f"U1 is {board.get('U1')!r}, expected Open")
        if board.get("U2") != "Partially resolved":
            errors.append(f"U2 is {board.get('U2')!r}, expected Partially resolved")
        if board.get("U3") != "Partially resolved":
            errors.append(f"U3 is {board.get('U3')!r}, expected Partially resolved")

        links = data.get("continuity_report_links") or {}
        if links.get("U1") != "docs/s9/u1-continuity-status-update.md":
            errors.append("continuity_report_links.U1 missing/wrong")
        if links.get("U2_U3") != "docs/s10/u2-u3-continuity-report.md":
            errors.append("continuity_report_links.U2_U3 missing/wrong")

        if data.get("avl12_rewrite_forbidden") is not True:
            errors.append("avl12_rewrite_forbidden must be true")
        if data.get("u1_partial_granted") is not False:
            errors.append("u1_partial_granted must be false")
        if data.get("any_uncertainty_closed") is not False:
            errors.append("any_uncertainty_closed must be false")

        acc = data.get("acceptance") or {}
        if acc.get("name") != "Olivier Gingras-Audet":
            errors.append("acceptance.name must be Olivier Gingras-Audet")

    if U1_JSON.exists():
        u1 = load_json(U1_JSON)
        if u1.get("u1_status") != "Open":
            errors.append("U1 continuity snapshot is not Open")

    if U2U3_JSON.exists():
        u23 = load_json(U2U3_JSON)
        if u23.get("u2_status") != "Partially resolved":
            errors.append("U2 continuity snapshot is not Partially resolved")
        if u23.get("u3_status") != "Partially resolved":
            errors.append("U3 continuity snapshot is not Partially resolved")

    if DOC.exists():
        text = DOC.read_text(encoding="utf-8", errors="replace")
        lowered = text.lower()
        if "u1" in lowered and "**open**" not in lowered and "| **open** |" not in lowered:
            if "open" not in lowered:
                errors.append("freeze doc missing U1 Open")
        if "partially resolved" not in lowered:
            errors.append("freeze doc missing Partially resolved")
        if "u1-continuity-status-update" not in lowered.replace("\\", "/"):
            errors.append("freeze doc missing U1 continuity report link")
        if "u2-u3-continuity-report" not in lowered.replace("\\", "/"):
            errors.append("freeze doc missing U2/U3 continuity report link")
        if "| **u1** |" in lowered and "| **closed** |" in lowered:
            # crude: forbid Closed as U1/U2/U3 status cells
            if "**u1** | **closed**" in lowered or "**u2** | **closed**" in lowered:
                errors.append("freeze doc records Closed uncertainty status")

    if errors:
        print("FAIL - final uncertainty board freeze invalid", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print("OK - final uncertainty board frozen")
    print("  U1 Open; U2 Partial; U3 Partial; continuity reports attached")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
