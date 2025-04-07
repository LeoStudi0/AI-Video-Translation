#!/usr/bin/env python3
"""
AVL-56 — S10 U2/U3 continuity readiness gate.

Fail closed before U2/U3 continuity trials if S9 U1 exit is incomplete,
Track A acceptance is missing, or U2/U3 board status is not Partial.
Does not rewrite AVL-12 mono gate or close U1.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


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
        errors.append("check_u1_continuity_status.py failed (S9 U1 exit incomplete)")
        if r.stderr:
            print(r.stderr.rstrip(), file=sys.stderr)

    required = {
        "u1_status_doc": ROOT / "docs" / "s9" / "u1-continuity-status-update.md",
        "u1_status_json": ROOT / "corpus" / "u1_continuity" / "u1_status_update_latest.json",
        "track_a_pack": ROOT / "corpus" / "evidence" / "track_a_evidence_pack_latest.json",
        "track_a_doc": ROOT / "docs" / "s8" / "track-a-package-acceptance.md",
        "uncertainty_board": ROOT / "docs" / "s7" / "uncertainty-board-period-status.md",
        "corpus_pack_gate": ROOT / "docs" / "s4" / "corpus-pack-evidence-gate.md",
        "timing_pack_gate": ROOT / "docs" / "s6" / "timing-pack-evidence-gate.md",
        "tts_rule_lock": ROOT / "corpus" / "TTS_RULE_LOCK.md",
        "timing_rule": ROOT / "corpus" / "tts" / "TIMING_COMPRESSION_RULE.md",
        "s9_triage": ROOT / "docs" / "s10" / "s9-u1-continuity-bug-triage.md",
    }
    for label, path in required.items():
        if not path.exists():
            errors.append(f"missing {label}: {path.relative_to(ROOT).as_posix()}")

    status = required["u1_status_json"]
    if status.exists():
        data = load_json(status)
        if data.get("u1_status") != "Open":
            errors.append(f"U1 status is {data.get('u1_status')!r}, expected Open")
        if not data.get("mono_gate_preserved"):
            errors.append("mono_gate_preserved must remain true before S10")

    track_a = required["track_a_pack"]
    if track_a.exists():
        ta = load_json(track_a)
        if ta.get("decision") != "Accepted":
            errors.append("Track A pack not Accepted")
        pillars = ta.get("pillars") or {}
        u2 = (pillars.get("corpus") or {}).get("u2_status")
        u3 = (pillars.get("timing") or {}).get("u3_status")
        if u2 != "Partially resolved":
            errors.append(f"Track A corpus u2_status is {u2!r}, expected Partially resolved")
        if u3 != "Partially resolved":
            errors.append(f"Track A timing u3_status is {u3!r}, expected Partially resolved")

    board = required["uncertainty_board"]
    if board.exists():
        btext = board.read_text(encoding="utf-8", errors="replace")
        if "U2" in btext and "Partially resolved" not in btext:
            errors.append("Uncertainty board missing U2 Partially resolved")
        if "U3" in btext and "Partially resolved" not in btext:
            errors.append("Uncertainty board missing U3 Partially resolved")
        if "U1" in btext and "Open" not in btext:
            errors.append("Uncertainty board missing U1 Open")
    if errors:
        print("FAIL - not ready for S10 U2/U3 continuity", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print("OK - ready for S10 U2/U3 continuity")
    print("  S9 U1 exit Open + mono gate preserved; Track A accepted; U2/U3 Partial path")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
