#!/usr/bin/env python3
"""Run the full AVL evidence/gate tour so operators can see what exists."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

GATES = [
    ("Separation paths", "check_separation_paths.py"),
    ("ASR paths", "check_asr_paths.py"),
    ("Corpus paths", "check_corpus_paths.py"),
    ("TTS gate", "check_tts_gate.py"),
    ("Adaptive ready", "check_adaptive_ready.py"),
    ("Timing pack", "check_timing_pack.py"),
    ("Assembly ready", "check_assembly_ready.py"),
    ("Assembly package", "check_assembly_package.py"),
    ("Evidence ready", "check_evidence_ready.py"),
    ("U1 continuity ready", "check_u1_continuity_ready.py"),
    ("U1 continuity status", "check_u1_continuity_status.py"),
    ("U2/U3 continuity ready", "check_u2_u3_continuity_ready.py"),
    ("U2/U3 continuity status", "check_u2_u3_continuity_status.py"),
    ("Freeze ready", "check_freeze_ready.py"),
    ("Final checklist sign-off", "check_final_docs_checklist_signoff.py"),
    ("FY pipeline release tag", "check_fy_pipeline_release.py"),
    ("Assumptions final", "check_assumptions_register_final.py"),
    ("Uncertainty board final", "check_uncertainty_board_final.py"),
    ("GATE G6 FY acceptance", "check_fy_package_g6_acceptance.py"),
]

HIGHLIGHTS = [
    "docs/closeout/fy-package-acceptance-g6.md",
    "docs/closeout/uncertainty-board-final-freeze.md",
    "docs/s9/u1-continuity-status-update.md",
    "docs/s10/u2-u3-continuity-report.md",
    "docs/s2/u1-decision-alternate-track.md",
    "corpus/manifest.json",
    "assets/s7/assembly/alternate_track_2025-01-14/proxy_en_alternate_over_fr_2025-01-14.mp4",
]


def run_gate(script: str) -> tuple[int, str]:
    r = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / script)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    out = (r.stdout or "").strip().splitlines()
    # keep last meaningful OK/FAIL line
    tail = ""
    for line in reversed(out):
        if line.startswith("OK") or line.startswith("PASS") or line.startswith("FAIL"):
            tail = line
            break
    if not tail and out:
        tail = out[-1]
    if r.returncode != 0 and r.stderr:
        err = r.stderr.strip().splitlines()
        if err:
            tail = (tail + " | " if tail else "") + err[-1]
    return r.returncode, tail


def main() -> int:
    print("=" * 72)
    print("AVL PROJECT TOUR — leo-studio/ai-video")
    print("=" * 72)

    man = ROOT / "corpus" / "manifest.json"
    if man.exists():
        m = json.loads(man.read_text(encoding="utf-8"))
        print("\nManifest highlights:")
        for k in (
            "selected_corpus_pack_id",
            "selected_timing_pack_id",
            "fy_pipeline_release_tag",
            "gate_g6_accepted",
            "gate_g6_date",
            "selected_fy_package_acceptance_id",
        ):
            if k in m:
                print(f"  {k}: {m[k]}")

    print("\nKey deliverable paths:")
    for rel in HIGHLIGHTS:
        p = ROOT / rel
        status = "PRESENT" if p.exists() else "MISSING"
        extra = ""
        if p.exists() and p.is_file():
            extra = f"  ({p.stat().st_size:,} bytes)"
        print(f"  [{status}] {rel}{extra}")

    print("\nRunning evidence gates (end-to-end readiness):")
    failed = 0
    for label, script in GATES:
        code, tail = run_gate(script)
        mark = "OK  " if code == 0 else "FAIL"
        if code != 0:
            failed += 1
        print(f"  [{mark}] {label:28} {tail[:90]}")

    # Board snapshot
    board = ROOT / "corpus" / "closeout" / "uncertainty_board_final_latest.json"
    if board.exists():
        b = json.loads(board.read_text(encoding="utf-8"))
        print("\nEnd-of-span uncertainty board:")
        for uid, st in (b.get("board") or {}).items():
            print(f"  {uid}: {st}")

    g6 = ROOT / "corpus" / "closeout" / "fy_package_acceptance_latest.json"
    if g6.exists():
        g = json.loads(g6.read_text(encoding="utf-8"))
        print("\nGATE G6:")
        print(f"  decision: {g.get('decision')}")
        print(f"  package:  {g.get('package_id')}")
        print(f"  signed:   {(g.get('signature') or {}).get('name')} @ {(g.get('signature') or {}).get('date')}")

    print("\n" + "=" * 72)
    if failed:
        print(f"TOUR COMPLETE — {failed} gate(s) FAILED")
        return 1
    print("TOUR COMPLETE — all gates PASSED")
    print("Open docs/closeout/fy-package-acceptance-g6.md for the signed FY package.")
    print("Open assets/.../proxy_en_alternate_over_fr_2025-01-14.mp4 if media is on this machine.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
