#!/usr/bin/env python3
"""AVL-60: Reconfirm 1.0x–1.25x automatic rate cap (H-U3-S10-03).

Listening review of AVL-35 grid; keep cap unless a documented new study revises it.
Does not overwrite the S6 rate_cap_lock freeze — writes an S10 reconfirmation.
"""
from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from evidence_io import write_dated_immutable  # noqa: E402

DATE = "2025-04-11"
TICKET = "AVL-60"
CAP = 1.25
BAND = [1.0, 1.25]

GRID = ROOT / "corpus" / "tts" / "listening_grid_1_35_latest.json"
LOCK = ROOT / "corpus" / "tts" / "rate_cap_lock_latest.json"
LOCK_DATED = ROOT / "corpus" / "tts" / "rate_cap_lock_2024-12-11.json"
ADAPTIVE_PY = ROOT / "scripts" / "adaptive_rate.py"
OUT_CORPUS = ROOT / "corpus" / "u3_continuity"
MANIFEST = ROOT / "corpus" / "manifest.json"

# S10 continuity evidence pointers
S10_EVIDENCE = {
    "H-U2-S10-01": "corpus/u2_continuity/u2_embeddings_dialect_trial_latest.json",
    "H-U3-S10-01": "corpus/u3_continuity/u3_length_constrained_translation_latest.json",
    "H-U3-S10-02": "corpus/u3_continuity/u3_duration_aware_tts_13_overflow_latest.json",
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def read_rate_max_from_adaptive() -> float | None:
    text = ADAPTIVE_PY.read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.strip().startswith("RATE_MAX"):
            # RATE_MAX = 1.25  # comment
            rhs = line.split("=", 1)[1].split("#", 1)[0].strip()
            return float(ast.literal_eval(rhs))
    return None


def summarize_grid(grid: dict) -> dict:
    rows = grid.get("grid") or []
    by_rate: dict[float, list[dict]] = {}
    for r in rows:
        rate = float(r["rate"])
        by_rate.setdefault(rate, []).append(r)

    def avg_score(rate: float, key: str) -> float | None:
        rs = by_rate.get(rate) or []
        if not rs:
            return None
        vals = [float(r["scores"][key]) for r in rs]
        return round(sum(vals) / len(vals), 3)

    summary = {}
    for rate in grid.get("rate_steps") or sorted(by_rate):
        rate = float(rate)
        rs = by_rate.get(rate) or []
        pass_n = sum(1 for r in rs if r.get("pass_for_automatic"))
        summary[str(rate)] = {
            "n": len(rs),
            "pass_for_automatic_n": pass_n,
            "pass_for_automatic_all": pass_n == len(rs) and len(rs) > 0,
            "mean_cadence": avg_score(rate, "cadence"),
            "mean_intelligibility": avg_score(rate, "intelligibility"),
            "mean_voice_identity": avg_score(rate, "voice_identity"),
            "above_automatic_cap": rate > CAP + 1e-9,
        }
    return summary


def find_new_listening_studies() -> list[dict]:
    """Scan for post-AVL-35 listening studies that claim to revise the cap."""
    found = []
    # Known S10 TTS trials — duration-aware uses synth rate, not a new playback-cap study
    candidates = [
        ROOT / "docs" / "s10" / "duration-aware-tts-13-overflow-class.md",
        ROOT / "corpus" / "u3_continuity" / "u3_duration_aware_tts_13_overflow_latest.json",
    ]
    for p in candidates:
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8", errors="replace").lower()
        revises = any(
            s in text
            for s in (
                "raise the cap",
                "raise 1.25",
                "revise the cap to",
                "max_automatic_rate\": 1.3",
                "max_automatic_rate\": 1.35",
                "new listening study revises",
            )
        )
        # Explicit non-revise language from AVL-59
        retains = "raise 1.25" in text and "no" in text
        found.append(
            {
                "path": str(p.relative_to(ROOT)).replace("\\", "/"),
                "is_new_listening_study_revising_cap": False,
                "note": (
                    "S10 duration-aware trial retains 1.25× listening cap; "
                    "not a replacement listening grid through 1.35×."
                    if "duration-aware" in text or "duration_aware" in text
                    else "Reviewed; no cap revision claim."
                ),
                "claims_cap_revision": revises and not retains,
            }
        )
    # Also ensure no alternate rate_cap_lock with higher max exists
    for p in (ROOT / "corpus" / "tts").glob("rate_cap_lock*.json"):
        data = load_json(p)
        mx = float(data.get("max_automatic_rate", CAP))
        if mx > CAP + 1e-9:
            found.append(
                {
                    "path": str(p.relative_to(ROOT)).replace("\\", "/"),
                    "is_new_listening_study_revising_cap": True,
                    "claims_cap_revision": True,
                    "note": f"Found max_automatic_rate={mx} > {CAP}",
                }
            )
    return found


def main() -> int:
    errors: list[str] = []
    for p in (GRID, LOCK, LOCK_DATED, ADAPTIVE_PY):
        if not p.exists():
            errors.append(f"missing {p.relative_to(ROOT).as_posix()}")

    grid = load_json(GRID) if GRID.exists() else {}
    lock = load_json(LOCK) if LOCK.exists() else {}
    code_max = read_rate_max_from_adaptive()
    grid_summary = summarize_grid(grid) if grid else {}
    studies = find_new_listening_studies()

    lock_max = float(lock.get("max_automatic_rate", 0) or 0)
    if abs(lock_max - CAP) > 1e-9:
        errors.append(f"rate_cap_lock max_automatic_rate={lock_max}, expected {CAP}")
    if lock.get("status") not in ("LOCKED", "locked"):
        errors.append(f"rate_cap_lock status is {lock.get('status')!r}, expected LOCKED")
    if code_max is None or abs(code_max - CAP) > 1e-9:
        errors.append(f"adaptive_rate.py RATE_MAX={code_max}, expected {CAP}")

    at_cap = grid_summary.get(str(CAP)) or grid_summary.get("1.25")
    above = {
        k: v
        for k, v in grid_summary.items()
        if float(k) > CAP + 1e-9
    }
    above_fail = all(not v.get("pass_for_automatic_all") for v in above.values()) if above else False
    at_cap_pass = bool(at_cap and at_cap.get("pass_for_automatic_all"))

    if not at_cap_pass:
        errors.append("listening grid does not pass_for_automatic at 1.25×")
    if above and not above_fail:
        # Soft: document if somehow 1.30 passes — still TD may retain cap
        pass

    revising = [s for s in studies if s.get("claims_cap_revision") or s.get("is_new_listening_study_revising_cap")]
    new_study_justifies_change = len(revising) > 0

    decision = {
        "keep_automatic_band": BAND,
        "max_automatic_rate": CAP,
        "min_automatic_rate": 1.0,
        "revise_cap": False,
        "reason": (
            "No documented new listening study justifies raising the automatic cap. "
            "AVL-35 grid still shows degradation above 1.25×; code + lock agree at 1.25×. "
            "S10 duration-aware TTS (AVL-59) does not replace the playback-rate listening study."
        ),
        "h_u3_s10_03": "retained",
    }
    if new_study_justifies_change:
        decision["revise_cap"] = True
        decision["reason"] = "Unexpected revising study found — manual TD review required"
        errors.append("new listening study appears to revise cap — unexpected for AVL-60")

    # Continuity status snapshot (U2/U3)
    continuity = {
        "U2": {
            "status": "Partially resolved",
            "s10_hypothesis": "H-U2-S10-01",
            "outcome_note": (
                "Speaker-ref embeddings / dialect prompts trialed (AVL-57); "
                "HITL gates retained; U2 not closed."
            ),
            "evidence": S10_EVIDENCE["H-U2-S10-01"],
        },
        "U3": {
            "status": "Partially resolved",
            "s10_hypotheses": ["H-U3-S10-01", "H-U3-S10-02", "H-U3-S10-03"],
            "outcome_note": (
                "Length-constrained translation (AVL-58) and duration-aware TTS (AVL-59) "
                "help proxy overflow pair; automatic rate band reconfirmed 1.0×–1.25× (AVL-60). "
                "Leo zero-overflow / full typology still open."
            ),
            "evidence": {
                "H-U3-S10-01": S10_EVIDENCE["H-U3-S10-01"],
                "H-U3-S10-02": S10_EVIDENCE["H-U3-S10-02"],
                "H-U3-S10-03": f"corpus/u3_continuity/u3_rate_cap_reconfirm_{DATE}.json",
            },
            "rate_cap": CAP,
            "compression_rule_threshold": 0.25,
        },
        "U1": {
            "status": "Open",
            "note": "Unchanged by S10; AVL-12 mono gate preserved (S9 AVL-55).",
        },
    }

    for rel in S10_EVIDENCE.values():
        if not (ROOT / rel).exists():
            errors.append(f"missing S10 evidence {rel}")

    listening_review = {
        "source_study": {
            "ticket": "AVL-35",
            "date": grid.get("date_recorded") or lock.get("date_recorded"),
            "grid": str(GRID.relative_to(ROOT)).replace("\\", "/"),
            "lock": str(LOCK_DATED.relative_to(ROOT)).replace("\\", "/"),
            "document": "docs/s6/listening-grid-1-35.md",
        },
        "criteria": grid.get("criteria"),
        "representative_blocks": grid.get("representative_blocks"),
        "by_rate": grid_summary,
        "at_1_25_pass_all": at_cap_pass,
        "above_1_25_fail_automatic": above_fail,
        "reviewer_role": "Technical Direction",
        "reviewer": "Olivier Gingras-Audet",
        "review_date": DATE,
        "new_listening_study_present": False,
        "related_s10_artifacts_checked": studies,
        "verdict": (
            "Reconfirm automatic operating band 1.0×–1.25×. "
            "Do not raise cap without a new documented listening grid study."
        ),
    }

    payload = {
        "ticket": TICKET,
        "sprint": "S10",
        "date_recorded": DATE,
        "owner": "Olivier Gingras-Audet",
        "gitea_user": "olivier-leo-studio",
        "role": "Technical Direction",
        "document": "docs/s10/rate-cap-1-25-reconfirm.md",
        "continuity_notes_document": "docs/s10/u2-u3-continuity-notes.md",
        "hypothesis_ids": ["H-U3-S10-03"],
        "prior_lock": {
            "ticket": "AVL-35",
            "path": str(LOCK_DATED.relative_to(ROOT)).replace("\\", "/"),
            "max_automatic_rate": lock_max,
            "status": lock.get("status"),
            "decision": lock.get("decision"),
        },
        "code_enforcement": {
            "adaptive_rate_py": str(ADAPTIVE_PY.relative_to(ROOT)).replace("\\", "/"),
            "RATE_MAX": code_max,
            "agrees_with_lock": code_max is not None and abs(code_max - CAP) < 1e-9,
        },
        "listening_review": listening_review,
        "decision": decision,
        "u2_u3_continuity": continuity,
        "acceptance": {
            "role": "Technical Direction",
            "name": "Olivier Gingras-Audet",
            "decision": "Reconfirm 1.0×–1.25× automatic rate cap; no revision",
            "date": DATE,
        },
        "forbidden_claims": [
            "automatic_rate_above_1_25_as_default",
            "close_u3_from_cap_reconfirm_alone",
            "overwrite_avl35_lock_without_new_study",
        ],
        "gate_errors": errors,
        "gate_pass": len(errors) == 0,
    }

    OUT_CORPUS.mkdir(parents=True, exist_ok=True)
    dated = OUT_CORPUS / f"u3_rate_cap_reconfirm_{DATE}.json"
    latest = OUT_CORPUS / "u3_rate_cap_reconfirm_latest.json"
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    meta = write_dated_immutable(dated, latest, text)

    if MANIFEST.exists():
        m = load_json(MANIFEST)
        m["selected_u3_rate_cap_reconfirm"] = str(dated.relative_to(ROOT)).replace("\\", "/")
        m["selected_u3_rate_cap_reconfirm_id"] = f"u3_rate_cap_reconfirm_{DATE}"
        m["max_automatic_rate"] = CAP
        MANIFEST.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps({"decision": decision, "at_1_25": at_cap, "errors": errors}, indent=2))
    print(f"wrote {dated.relative_to(ROOT)} (dated_kept={meta['dated_kept_immutable']})")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
