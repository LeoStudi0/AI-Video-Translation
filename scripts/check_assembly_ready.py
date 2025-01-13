#!/usr/bin/env python3
"""
AVL-39 — Pre-assembly readiness check (S7 entry).

Fail closed if timing pack, rate log (251/13), compression rule, or
no-silent-truncation policy is missing/inconsistent.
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

    # Upstream gates
    for script in ("check_adaptive_ready.py", "check_timing_pack.py"):
        r = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / script)],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        if r.returncode != 0:
            errors.append(f"{script} failed")
            if r.stdout:
                print(r.stdout.rstrip())
            if r.stderr:
                print(r.stderr.rstrip(), file=sys.stderr)

    rate_log = ROOT / "corpus" / "tts" / "block_rate_log_264_latest.json"
    adaptive = ROOT / "corpus" / "tts" / "adaptive_rates_latest.json"
    cap = ROOT / "corpus" / "tts" / "rate_cap_lock_latest.json"
    rule = ROOT / "corpus" / "tts" / "TIMING_COMPRESSION_RULE.md"
    overflow13 = ROOT / "corpus" / "tts" / "accepted_overflow_13_latest.json"

    for label, path in (
        ("block_rate_log", rate_log),
        ("adaptive_rates", adaptive),
        ("rate_cap_lock", cap),
        ("compression_rule", rule),
        ("accepted_overflow_13", overflow13),
    ):
        if not path.exists():
            errors.append(f"missing {label}: {path.relative_to(ROOT).as_posix()}")

    if rate_log.exists():
        log = load_json(rate_log)
        counts = log.get("counts") or {}
        if counts.get("within_tolerance") != 251:
            errors.append(f"within_tolerance {counts.get('within_tolerance')} != 251")
        if counts.get("overflow_flag") != 13:
            errors.append(f"overflow_flag {counts.get('overflow_flag')} != 13")
        if counts.get("silent_truncation", 0) != 0:
            errors.append("silent_truncation count must be 0")
        bad = [
            r["block_id"]
            for r in (log.get("blocks") or [])
            if r.get("silent_truncation") is True
        ]
        if bad:
            errors.append(f"silent_truncation true on {bad}")
        unflagged = [
            r["block_id"]
            for r in (log.get("blocks") or [])
            if r.get("accepted_overflow") and not r.get("overflow_flag")
        ]
        if unflagged:
            errors.append(f"accepted overflow without flag: {unflagged}")

    if adaptive.exists():
        plan = load_json(adaptive)
        missing_comp = [
            b["block_id"]
            for b in (plan.get("blocks") or [])
            if "required_compression" not in b
        ]
        if missing_comp:
            errors.append(
                "adaptive rates missing required_compression "
                f"on {missing_comp[:5]}{'...' if len(missing_comp)>5 else ''} "
                "(re-run scripts/adaptive_rate.py)"
            )
        silent = [
            b["block_id"]
            for b in (plan.get("blocks") or [])
            if b.get("silent_truncation") is True
        ]
        if silent:
            errors.append(f"adaptive plan silent_truncation on {silent}")

    if cap.exists():
        lock = load_json(cap)
        if lock.get("status") != "LOCKED" or float(lock.get("max_automatic_rate", 0)) != 1.25:
            errors.append("rate cap lock must be LOCKED at 1.25")

    if errors:
        print("FAIL - not ready for assembly")
        for e in errors:
            print(" -", e)
        return 1

    print("OK - ready for S7 assembly")
    print("rate log: 251 within / 13 accepted overflow; silent_truncation=0")
    print("compression rule: >25% unreliable; max automatic rate 1.25x")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
