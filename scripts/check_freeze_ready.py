#!/usr/bin/env python3
"""
AVL-62 — Close-out freeze readiness gate.

Fail closed if:
- S10 U2/U3 continuity exit is incomplete
- Freeze disposition register is missing
- Any Critical / Show-stopper / Blocker remains unresolved without TD waiver
- Any Bug lacks close or formal-defer disposition

Does not rewrite AVL-12 or change U1/U2/U3 board status.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "closeout" / "remaining-open-bugs-triage.md"
SNAP = ROOT / "corpus" / "closeout" / "freeze_bug_disposition_latest.json"
REGISTER = ROOT / "docs" / "closeout" / "freeze-bugs.json"

CRITICAL_SEVERITIES = {"critical", "show-stopper", "showstopper", "blocker"}
ALLOWED_STATES = {"fixed", "closed", "closed_superseded", "formally_deferred"}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    errors: list[str] = []

    r = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_u2_u3_continuity_status.py")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    if r.stdout:
        print(r.stdout.rstrip())
    if r.returncode != 0:
        errors.append("check_u2_u3_continuity_status.py failed (S10 exit incomplete)")
        if r.stderr:
            print(r.stderr.rstrip(), file=sys.stderr)

    required = {
        "triage_doc": DOC,
        "register": REGISTER,
        "disposition_latest": SNAP,
        "disposition_dated": ROOT
        / "corpus"
        / "closeout"
        / "freeze_bug_disposition_2025-05-05.json",
        "u2_u3_report": ROOT
        / "corpus"
        / "u2_continuity"
        / "u2_u3_continuity_report_latest.json",
        "s4_gate": ROOT / "docs" / "s4" / "corpus-pack-evidence-gate.md",
        "s6_overflow": ROOT / "docs" / "s6" / "block-rate-log-13-overflow.md",
    }
    for label, path in required.items():
        if not path.exists():
            errors.append(f"missing {label}: {path.relative_to(ROOT).as_posix()}")

    data = None
    if SNAP.exists():
        data = load_json(SNAP)
        if data.get("ticket") != "AVL-62":
            errors.append(f"disposition ticket is {data.get('ticket')!r}, expected AVL-62")
        if data.get("critical_showstopper_unresolved") is not False:
            errors.append("critical_showstopper_unresolved must be false")
        if data.get("td_waiver_required") is not False:
            errors.append("td_waiver_required must be false when no Critical/Show-stopper open")
        if not data.get("td_waiver_note"):
            errors.append("td_waiver_note missing (must record N/A or waiver text)")
        if data.get("freeze_ready") is not True:
            errors.append("freeze_ready must be true")

        bugs = data.get("bugs") or []
        if not bugs:
            errors.append("disposition bugs list empty")

        for bug in bugs:
            bid = bug.get("id", "?")
            sev = str(bug.get("severity", "")).lower().replace(" ", "-")
            state = str(bug.get("state", "")).lower()
            if state not in ALLOWED_STATES:
                errors.append(f"{bid}: state {state!r} not in {sorted(ALLOWED_STATES)}")
            if sev in CRITICAL_SEVERITIES and state not in {"fixed", "closed", "closed_superseded"}:
                waiver = bug.get("td_waiver") or data.get("td_waiver_for", {}).get(bid)
                if not waiver:
                    errors.append(
                        f"{bid}: Critical/Show-stopper/Blocker state={state!r} without TD waiver"
                    )

        unresolved_crit = [
            b
            for b in bugs
            if str(b.get("severity", "")).lower().replace(" ", "-") in CRITICAL_SEVERITIES
            and str(b.get("state", "")).lower()
            not in {"fixed", "closed", "closed_superseded"}
            and not (b.get("td_waiver") or (data.get("td_waiver_for") or {}).get(b.get("id")))
        ]
        if unresolved_crit:
            errors.append(
                "unresolved Critical/Show-stopper/Blocker without waiver: "
                + ", ".join(b.get("id", "?") for b in unresolved_crit)
            )

        # All historical deferred must appear with freeze disposition
        required_ids = {
            "BUG-FRZ-01",
            "BUG-FRZ-02",
            "BUG-FRZ-03",
            "BUG-FRZ-04",
            "BUG-FRZ-05",
            "BUG-SEP-06",
            "BUG-SEP-08",
            "BUG-ASR-07",
            "BUG-ASR-08",
            "BUG-ASR-09",
            "BUG-ASR-10",
            "BUG-CORP-05",
            "BUG-CORP-07",
            "BUG-TTS-06",
            "BUG-TIME-07",
            "BUG-ASM-05",
            "BUG-EVD-06",
            "BUG-U1C-14",
        }
        have = {b.get("id") for b in bugs}
        missing = sorted(required_ids - have)
        if missing:
            errors.append("disposition missing bug ids: " + ", ".join(missing))

    if REGISTER.exists() and data is not None:
        reg = load_json(REGISTER)
        if reg.get("critical_showstopper_unresolved") is not False:
            errors.append("freeze-bugs.json critical_showstopper_unresolved must be false")

    if DOC.exists():
        text = DOC.read_text(encoding="utf-8", errors="replace").lower()
        if "formally defer" not in text and "formally deferred" not in text:
            errors.append("triage doc missing formal defer language")
        if "technical direction waiver" not in text and "td waiver" not in text:
            errors.append("triage doc missing TD waiver note section")
        if "no unresolved critical" not in text and "none**" not in text:
            if "critical" in text and "none" not in text:
                errors.append("triage doc must state no unresolved Critical")

    if errors:
        print("FAIL - not ready for freeze", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print("OK - ready for freeze")
    print("  All Bugs Closed or formally Deferred; no Critical/Show-stopper without TD waiver")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
