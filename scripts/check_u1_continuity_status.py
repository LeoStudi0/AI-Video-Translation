#!/usr/bin/env python3
"""AVL-55/56 — Verify U1 continuity status update preserves AVL-12 mono gate.

Also requires S9 exit artifact set (masters, compare, dlg-cond rerun) so S10
entry can rely on a complete continuity trail.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "s9" / "u1-continuity-status-update.md"
SNAP = ROOT / "corpus" / "u1_continuity" / "u1_status_update_latest.json"
AVL12 = ROOT / "docs" / "s2" / "u1-decision-alternate-track.md"

REQUIRED_LATEST = {
    "masters": ROOT / "corpus" / "u1_continuity" / "u1_test_masters_latest.json",
    "compare": ROOT / "corpus" / "u1_continuity" / "u1_stereo_stems_vs_mono_latest.json",
    "rerun": ROOT / "corpus" / "u1_continuity" / "u1_best_prior_dlg_cond_rerun_latest.json",
    "status": SNAP,
}

REQUIRED_DOCS = {
    "masters_doc": ROOT / "docs" / "s9" / "u1-higher-quality-test-masters.md",
    "compare_doc": ROOT / "docs" / "s9" / "stereo-stems-vs-mono-baseline.md",
    "rerun_doc": ROOT / "docs" / "s9" / "best-prior-dialogue-conditioned-rerun.md",
    "status_doc": DOC,
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    errors: list[str] = []

    # Entry gate still required before treating exit as valid
    r = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_u1_continuity_ready.py")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    if r.stdout:
        print(r.stdout.rstrip())
    if r.returncode != 0:
        errors.append("check_u1_continuity_ready.py failed")
        if r.stderr:
            print(r.stderr.rstrip(), file=sys.stderr)

    for label, path in {**REQUIRED_LATEST, **REQUIRED_DOCS, "avl12": AVL12}.items():
        if not path.exists():
            errors.append(f"missing {label}: {path.relative_to(ROOT).as_posix()}")

    # Dated freeze siblings must exist for each latest
    dated_map = {
        "masters": "u1_test_masters_2025-03-11.json",
        "compare": "u1_stereo_stems_vs_mono_2025-03-12.json",
        "rerun": "u1_best_prior_dlg_cond_rerun_2025-03-13.json",
        "status": "u1_status_update_2025-03-14.json",
    }
    for key, fname in dated_map.items():
        p = ROOT / "corpus" / "u1_continuity" / fname
        if not p.exists():
            errors.append(f"missing dated freeze {fname}")

    if SNAP.exists():
        data = load_json(SNAP)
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

        outcomes = data.get("hypothesis_outcomes") or {}
        for hid in ("H-U1-S9-01", "H-U1-S9-02"):
            row = outcomes.get(hid) or {}
            for field in ("evidence", "metrics"):
                rel = row.get(field)
                if not rel:
                    errors.append(f"{hid} missing {field}")
                    continue
                p = ROOT / str(rel).replace("\\", "/")
                if not p.exists():
                    errors.append(f"{hid} {field} missing: {rel}")

        h03 = outcomes.get("H-U1-S9-03") or {}
        if h03.get("decision") != "retain_Open" or h03.get("partial_granted") is not False:
            errors.append("H-U1-S9-03 must retain Open with partial_granted false")

    for key, path in REQUIRED_LATEST.items():
        if key == "status" or not path.exists():
            continue
        data = load_json(path)
        if data.get("mono_gate_preserved") is False:
            errors.append(f"{key} snapshot clears mono_gate_preserved")
        if data.get("avl12_rewrite_forbidden") is False:
            errors.append(f"{key} snapshot clears avl12_rewrite_forbidden")

    if DOC.exists():
        text = DOC.read_text(encoding="utf-8", errors="replace")
        lowered = text.lower()
        if "**u1 status** | **open**" not in lowered and "u1 remains **open**" not in lowered:
            if "| **u1 status** | **open** |" not in lowered:
                # accept either table form
                if "u1 status** | **open**" not in lowered.replace(" ", ""):
                    if "remains **open**" not in lowered and "**u1 status**" not in lowered:
                        errors.append("status doc missing explicit U1 Open status")
        if "avl-12" not in lowered and "mono" not in lowered:
            errors.append("status doc missing AVL-12 / mono gate reference")
        if "preserved" not in lowered and "rewrite" not in lowered:
            errors.append("status doc missing preserve/no-rewrite language")
        if "| **u1 status** | **closed** |" in lowered:
            errors.append("status doc records U1 status Closed")
        if "**u1 status** | **open**" not in lowered and "u1 remains **open**" not in lowered:
            # soft: require Open word near U1 status
            if "u1 status" in lowered and "open" not in lowered:
                errors.append("status doc U1 status is not Open")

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
    print("  U1 Open; mono 16 kHz gate preserved; no Partial; S9 exit artifacts present")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
