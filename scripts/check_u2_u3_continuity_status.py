#!/usr/bin/env python3
"""AVL-61 — Verify U2/U3 continuity report retains Partial vs S4/S6 baselines.

Fail closed if report claims Closed, drops S4/S6 baseline refs, or S10
evidence trail is incomplete. Does not rewrite AVL-12 or close U1.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "s10" / "u2-u3-continuity-report.md"
SNAP = ROOT / "corpus" / "u2_continuity" / "u2_u3_continuity_report_latest.json"

REQUIRED_LATEST = {
    "u2_embeddings": ROOT / "corpus" / "u2_continuity" / "u2_embeddings_dialect_trial_latest.json",
    "u3_length": ROOT / "corpus" / "u3_continuity" / "u3_length_constrained_translation_latest.json",
    "u3_duration": ROOT / "corpus" / "u3_continuity" / "u3_duration_aware_tts_13_overflow_latest.json",
    "u3_rate_cap": ROOT / "corpus" / "u3_continuity" / "u3_rate_cap_reconfirm_latest.json",
    "report": SNAP,
}

REQUIRED_DOCS = {
    "report_doc": DOC,
    "notes_doc": ROOT / "docs" / "s10" / "u2-u3-continuity-notes.md",
    "s4_gate": ROOT / "docs" / "s4" / "corpus-pack-evidence-gate.md",
    "s6_gate": ROOT / "docs" / "s6" / "timing-pack-evidence-gate.md",
    "s6_overflow": ROOT / "docs" / "s6" / "block-rate-log-13-overflow.md",
    "rate_cap_doc": ROOT / "docs" / "s10" / "rate-cap-1-25-reconfirm.md",
}

DATED_FREEZES = {
    "u2_embeddings": "corpus/u2_continuity/u2_embeddings_dialect_trial_2025-04-08.json",
    "u3_length": "corpus/u3_continuity/u3_length_constrained_translation_2025-04-09.json",
    "u3_duration": "corpus/u3_continuity/u3_duration_aware_tts_13_overflow_2025-04-10.json",
    "u3_rate_cap": "corpus/u3_continuity/u3_rate_cap_reconfirm_2025-04-11.json",
    "report": "corpus/u2_continuity/u2_u3_continuity_report_2025-04-14.json",
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    errors: list[str] = []

    r = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_u2_u3_continuity_ready.py")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    if r.stdout:
        print(r.stdout.rstrip())
    if r.returncode != 0:
        errors.append("check_u2_u3_continuity_ready.py failed")
        if r.stderr:
            print(r.stderr.rstrip(), file=sys.stderr)

    for label, path in {**REQUIRED_LATEST, **REQUIRED_DOCS}.items():
        if not path.exists():
            errors.append(f"missing {label}: {path.relative_to(ROOT).as_posix()}")

    for key, rel in DATED_FREEZES.items():
        p = ROOT / rel
        if not p.exists():
            errors.append(f"missing dated freeze {rel}")

    if SNAP.exists():
        data = load_json(SNAP)
        if data.get("u2_status") != "Partially resolved":
            errors.append(f"u2_status is {data.get('u2_status')!r}, expected Partially resolved")
        if data.get("u3_status") != "Partially resolved":
            errors.append(f"u3_status is {data.get('u3_status')!r}, expected Partially resolved")
        if data.get("stronger_closure_granted") is not False:
            errors.append("stronger_closure_granted must be false")
        if data.get("s4_corpus_method_reaffirmed") is not True:
            errors.append("s4_corpus_method_reaffirmed must be true")
        if data.get("s6_overflow_typology_reaffirmed") is not True:
            errors.append("s6_overflow_typology_reaffirmed must be true")
        if data.get("rate_band_max") != 1.25:
            errors.append("rate_band_max must remain 1.25")
        if data.get("u1_status") != "Open":
            errors.append(f"u1_status is {data.get('u1_status')!r}, expected Open")
        if data.get("avl12_rewrite_forbidden") is not True:
            errors.append("avl12_rewrite_forbidden must be true")

        baselines = data.get("baselines") or {}
        if baselines.get("s4_gate") != "docs/s4/corpus-pack-evidence-gate.md":
            errors.append("baselines.s4_gate path mismatch")
        if baselines.get("s6_overflow_log") != "docs/s6/block-rate-log-13-overflow.md":
            errors.append("baselines.s6_overflow_log path mismatch")

        outcomes = data.get("hypothesis_outcomes") or {}
        for hid in ("H-U2-S10-01", "H-U3-S10-01", "H-U3-S10-02", "H-U3-S10-03"):
            if hid not in outcomes:
                errors.append(f"missing hypothesis_outcomes.{hid}")

        for claim in (
            "close_u2_from_s10_alone",
            "close_u3_from_s10_alone",
            "leo_270_automation",
            "silent_truncation",
        ):
            if claim not in (data.get("forbidden_claims") or []):
                errors.append(f"forbidden_claims missing {claim}")

    if DOC.exists():
        text = DOC.read_text(encoding="utf-8", errors="replace")
        lowered = text.lower()
        if "partially resolved" not in lowered:
            errors.append("report doc missing Partially resolved")
        if "s4" not in lowered or "corpus" not in lowered:
            errors.append("report doc missing S4 corpus baseline")
        if "13" not in lowered or "overflow" not in lowered:
            errors.append("report doc missing 13-overflow typology")
        if "closed" in lowered and "forbidden" not in lowered:
            # require explicit forbid language if Closed appears in decision sense
            if "**u2 status** | **closed**" in lowered or "**u3 status** | **closed**" in lowered:
                errors.append("report doc records U2/U3 Closed")
        if "| **u2 status** | **closed** |" in lowered or "| **u3 status** | **closed** |" in lowered:
            errors.append("report doc records U2/U3 status Closed")

    if errors:
        print("FAIL - U2/U3 continuity report invalid", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print("OK - U2/U3 continuity report")
    print("  U2/U3 Partially resolved; S4 method + S6 13-overflow reaffirmed; no Closed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
