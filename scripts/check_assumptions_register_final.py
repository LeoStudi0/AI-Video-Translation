#!/usr/bin/env python3
"""
AVL-65 — Verify final Assumptions Register status sheet (A-xx).

Fail closed if any A-01..A-18 lacks an allowed status, counts mismatch,
or close-out pack artifacts are missing. Does not rewrite AVL-47 dated freeze.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "closeout" / "assumptions-register-status-sheet-final.md"
SNAP = ROOT / "corpus" / "closeout" / "assumptions_register_final_latest.json"
DATED = ROOT / "corpus" / "closeout" / "assumptions_register_final_2025-05-08.json"
PRIOR = ROOT / "corpus" / "evidence" / "assumptions_register_sweep_2025-02-12.json"
ALLOWED = {"Validated", "Revised", "Removed", "Still working"}
EXPECTED_COUNTS = {"Validated": 9, "Revised": 4, "Removed": 0, "Still working": 5}
EXPECTED_IDS = [f"A-{i:02d}" for i in range(1, 19)]


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    errors: list[str] = []

    for label, path in {
        "doc": DOC,
        "latest": SNAP,
        "dated": DATED,
        "prior_avl47": PRIOR,
    }.items():
        if not path.exists():
            errors.append(f"missing {label}: {path.relative_to(ROOT).as_posix()}")

    if SNAP.exists():
        data = load_json(SNAP)
        if data.get("ticket") != "AVL-65":
            errors.append(f"ticket is {data.get('ticket')!r}, expected AVL-65")
        if data.get("final") is not True:
            errors.append("final must be true")
        if data.get("stored_with_closeout_pack") is not True:
            errors.append("stored_with_closeout_pack must be true")

        items = data.get("items") or []
        by_id = {i.get("id"): i for i in items}
        for aid in EXPECTED_IDS:
            if aid not in by_id:
                errors.append(f"missing {aid}")
                continue
            st = by_id[aid].get("status")
            if st not in ALLOWED:
                errors.append(f"{aid} status {st!r} not in allowed vocabulary")

        counts = {k: 0 for k in ALLOWED}
        for i in items:
            st = i.get("status")
            if st in counts:
                counts[st] += 1
        for k, v in EXPECTED_COUNTS.items():
            if counts.get(k) != v:
                errors.append(f"count {k}={counts.get(k)}, expected {v}")

        summary = data.get("summary") or {}
        for k, v in EXPECTED_COUNTS.items():
            if summary.get(k) != v:
                errors.append(f"summary.{k}={summary.get(k)}, expected {v}")

        sign = data.get("acceptance") or {}
        if sign.get("name") != "Daphne Messier":
            errors.append("acceptance.name must be Daphne Messier")
        if sign.get("decision") != "Final":
            errors.append("acceptance.decision must be Final")

        # Still working must remain non-citable
        for aid in ("A-02", "A-04", "A-05", "A-08", "A-17"):
            row = by_id.get(aid) or {}
            if row.get("status") != "Still working":
                errors.append(f"{aid} must remain Still working at Close-out final")
            if row.get("cite_as_final") is not False:
                errors.append(f"{aid} cite_as_final must be false")

        if by_id.get("A-01", {}).get("status") != "Revised":
            errors.append("A-01 must remain Revised")
        if by_id.get("A-07", {}).get("status") != "Revised":
            errors.append("A-07 must remain Revised")

    if PRIOR.exists():
        prior = load_json(PRIOR)
        if prior.get("ticket") != "AVL-47":
            errors.append("AVL-47 dated sweep ticket mutated")

    if DOC.exists():
        text = DOC.read_text(encoding="utf-8", errors="replace")
        lowered = text.lower()
        for token in ("validated", "revised", "removed", "still working"):
            if token not in lowered:
                errors.append(f"status sheet missing {token!r} vocabulary")
        if "a-01" not in lowered or "a-18" not in lowered:
            errors.append("status sheet missing A-01..A-18 coverage")
        if "close-out pack" not in lowered and "closeout" not in lowered:
            errors.append("status sheet missing close-out pack language")
        if "daphne messier" not in lowered:
            errors.append("status sheet missing Daphne Messier sign-off")

    if errors:
        print("FAIL - Assumptions Register final status sheet invalid", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print("OK - Assumptions Register final status sheet")
    print("  A-01..A-18 finalized; 9 Validated / 4 Revised / 0 Removed / 5 Still working")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
