#!/usr/bin/env python3
"""
AVL-38 — Check Timing pack paths / compression rule / U3 gate fields.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED = [
    ROOT / "docs" / "s6" / "timing-pack-evidence-gate.md",
    ROOT / "docs" / "s6" / "timing-pack-index.json",
    ROOT / "corpus" / "tts" / "TIMING_COMPRESSION_RULE.md",
    ROOT / "corpus" / "v4_timing_boundary_correction" / "timing_windows.json",
    ROOT / "corpus" / "tts" / "timing_windows_measured_2024-11-25.json",
    ROOT / "corpus" / "tts" / "initial_overflow_set_2024-11-25.json",
    ROOT / "corpus" / "tts" / "timing_overflow_report_2024-11-25.json",
    ROOT / "corpus" / "tts" / "adaptive_rates_adaptive_rate_v1_2024-12-10.json",
    ROOT / "corpus" / "tts" / "listening_grid_1_35_2024-12-11.json",
    ROOT / "corpus" / "tts" / "rate_cap_lock_2024-12-11.json",
    ROOT / "corpus" / "tts" / "overflow_fallback_tests_2024-12-12.json",
    ROOT / "corpus" / "tts" / "block_rate_log_264_2024-12-13.json",
    ROOT / "corpus" / "tts" / "accepted_overflow_13_2024-12-13.json",
]


def main() -> int:
    missing = [p for p in REQUIRED if not p.exists()]
    errors: list[str] = []
    if missing:
        for p in missing:
            errors.append(f"missing {p.relative_to(ROOT).as_posix()}")

    index_path = ROOT / "docs" / "s6" / "timing-pack-index.json"
    manifest_path = ROOT / "corpus" / "manifest.json"
    if index_path.exists():
        idx = json.loads(index_path.read_text(encoding="utf-8"))
        if idx.get("gate_result") != "pass":
            errors.append("timing-pack-index gate_result is not pass")
        if idx.get("approved_pack_id") != "timing_pack_proxy_2024-12-16":
            errors.append("approved_pack_id mismatch")
        rule = (idx.get("compression_rule") or {}).get("threshold")
        if rule != 0.25:
            errors.append(f"compression threshold {rule!r} != 0.25")
        if idx.get("u3_status") != "partially_resolved":
            errors.append("u3_status is not partially_resolved")

    if manifest_path.exists():
        man = json.loads(manifest_path.read_text(encoding="utf-8"))
        if not man.get("s6_timing_gate_passed"):
            errors.append("manifest s6_timing_gate_passed is not true")
        if man.get("u3_status") != "partially_resolved":
            errors.append("manifest u3_status is not partially_resolved")

    rate_log = ROOT / "corpus" / "tts" / "block_rate_log_264_latest.json"
    if rate_log.exists():
        log = json.loads(rate_log.read_text(encoding="utf-8"))
        c = log.get("counts") or {}
        if c.get("within_tolerance") != 251 or c.get("overflow_flag") != 13:
            errors.append(
                f"block rate log counts {c.get('within_tolerance')}/{c.get('overflow_flag')} "
                "!= 251/13"
            )
        if c.get("silent_truncation", 0) != 0:
            errors.append("block rate log silent_truncation != 0")

    if errors:
        print("FAIL - timing pack gate check")
        for e in errors:
            print(" -", e)
        return 1

    print("OK - timing pack gate artifacts present")
    print("pack: timing_pack_proxy_2024-12-16")
    print("rule: required_compression > 25% => rate adaptation unreliable")
    print("u3_status: partially_resolved")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
