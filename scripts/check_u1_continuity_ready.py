#!/usr/bin/env python3
"""
AVL-51 — U1 continuity readiness gate (S9 entry).

Fail closed before stereo/stem-available continuity tests if Track A
acceptance, mono U1 decision, separation pack, or evidence packaging
pointers are missing/inconsistent. Does not rewrite AVL-12.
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
        [sys.executable, str(ROOT / "scripts" / "check_evidence_ready.py")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    if r.stdout:
        print(r.stdout.rstrip())
    if r.returncode != 0:
        errors.append("check_evidence_ready.py failed")
        if r.stderr:
            print(r.stderr.rstrip(), file=sys.stderr)

    required = {
        "u1_decision": ROOT / "docs" / "s2" / "u1-decision-alternate-track.md",
        "separation_pack_gate": ROOT / "docs" / "s2" / "separation-pack-evidence-gate.md",
        "separation_pack_index": ROOT / "docs" / "s2" / "separation-pack-index.json",
        "failure_mode_library": ROOT / "docs" / "s1" / "separation-failure-mode-library.md",
        "track_a_pack": ROOT / "corpus" / "evidence" / "track_a_evidence_pack_latest.json",
        "track_a_doc": ROOT / "docs" / "s8" / "track-a-package-acceptance.md",
        "uncertainty_board": ROOT / "docs" / "s7" / "uncertainty-board-period-status.md",
        "advancements_freeze": ROOT / "docs" / "s7" / "advancements-1-3-knowledge-freeze.md",
        "proxy_source": ROOT / "assets" / "source" / "proxy_fr_youtube_short_story.mp4",
    }
    for label, path in required.items():
        if not path.exists():
            errors.append(f"missing {label}: {path.relative_to(ROOT).as_posix()}")

    decision = required["u1_decision"]
    if decision.exists():
        text = decision.read_text(encoding="utf-8", errors="replace")
        if "alternate" not in text.lower() or "English" not in text:
            errors.append("U1 decision missing alternate-track delivery language")
        if "U1 remains Open" not in text and "U1 remains **Open**" not in text:
            # soft pattern
            if "Open" not in text:
                errors.append("U1 decision does not record Open status")
        # Guard: continuity must not claim mono separation solved
        lowered = text.lower()
        if "successful source separation" in lowered and "forbidden" not in lowered:
            errors.append("U1 decision appears to claim successful separation")

    track_a = required["track_a_pack"]
    if track_a.exists():
        ta = load_json(track_a)
        if ta.get("decision") != "Accepted":
            errors.append("Track A pack not Accepted — cannot start U1 continuity")
        sep = (ta.get("pillars") or {}).get("separation_decision") or {}
        if sep.get("u1_status") != "Open":
            errors.append(
                f"Track A separation u1_status is {sep.get('u1_status')!r}, expected Open"
            )
        if "alternate" not in str(sep.get("delivery_architecture") or "").lower():
            errors.append("Track A separation pillar missing alternate-track architecture")

    board = required["uncertainty_board"]
    if board.exists():
        btext = board.read_text(encoding="utf-8", errors="replace")
        if "U1" in btext and "**Open**" not in btext and "Open" not in btext:
            errors.append("Uncertainty board missing U1 Open status")

    if errors:
        print("FAIL - not ready for S9 U1 continuity", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print("OK - ready for S9 U1 continuity")
    print("  Track A accepted; U1 remains Open (alternate-track); mono gate preserved")
    print("  Continuity may test stereo/stems without rewriting AVL-12")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
