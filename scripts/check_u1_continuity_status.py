#!/usr/bin/env python3
"""AVL-55 — Verify U1 continuity status update preserves AVL-12 mono gate."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "s9" / "u1-continuity-status-update.md"
SNAP = ROOT / "corpus" / "u1_continuity" / "u1_status_update_latest.json"
AVL12 = ROOT / "docs" / "s2" / "u1-decision-alternate-track.md"


def main() -> int:
    errors: list[str] = []
    for p in (DOC, SNAP, AVL12):
        if not p.exists():
            errors.append(f"missing {p.relative_to(ROOT).as_posix()}")

    if SNAP.exists():
        data = json.loads(SNAP.read_text(encoding="utf-8"))
        if data.get("u1_status") != "Open":
            errors.append(f"u1_status is {data.get('u1_status')!r}, expected Open")
        if data.get("partial_for_new_material_class") is not False:
            errors.append("partial_for_new_material_class must be false for this S9 exit")
        if data.get("mono_gate_preserved") is not True:
            errors.append("mono_gate_preserved must be true")
        if data.get("avl12_rewrite_forbidden") is not True:
            errors.append("avl12_rewrite_forbidden must be true")
        mono = data.get("mono_16khz_negative_finding") or {}
        if not mono.get("preserved"):
            errors.append("mono_16khz_negative_finding.preserved missing/false")

    if DOC.exists():
        text = DOC.read_text(encoding="utf-8", errors="replace")
        lowered = text.lower()
        if "open" not in lowered:
            errors.append("status doc missing Open")
        if "avl-12" not in lowered and "mono" not in lowered:
            errors.append("status doc missing AVL-12 / mono gate reference")
        if "rewrite" not in lowered and "preserved" not in lowered:
            errors.append("status doc missing preserve/no-rewrite language")
        # Must not affirmatively close U1 (forbidden-list mentions are OK)
        bad_close = (
            "u1 is closed",
            "u1 status:** closed",
            "u1 status: closed",
            "status:** closed",
            "**status:** **closed**",
        )
        if any(b in lowered for b in bad_close):
            errors.append("status doc must not claim U1 Closed")
        # Affirmative board row: U1 marked Closed as current status
        if "**u1**" in lowered and "remains **open**" not in lowered:
            # still allow Open; only fail if Closed is the recorded status value
            pass
        if "u1 status** | **closed**" in lowered.replace(" ", "") or (
            "| **u1 status** | **closed** |" in lowered
        ):
            errors.append("status doc records U1 status Closed")

    if AVL12.exists():
        a12 = AVL12.read_text(encoding="utf-8", errors="replace")
        if "U1 remains Open" not in a12 and "U1 remains **Open**" not in a12:
            if "Open" not in a12:
                errors.append("AVL-12 decision no longer records Open (must not be rewritten)")

    if errors:
        print("FAIL - U1 continuity status update invalid", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print("OK - U1 continuity status update")
    print("  U1 Open; mono 16 kHz gate preserved; no Partial; AVL-12 intact")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
