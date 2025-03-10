#!/usr/bin/env python3
"""
AVL-45 — Evidence-pack readiness gate (fail closed).

Blocks evidence freeze if assembly/QC hard failures remain, or if the
assembly lineage package / voice map pointers are broken.
Allows expected residual_french and accepted overflow spill findings.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

HARD_FAIL_CATEGORIES = {
    "wrong_voice_assignment",
    "adjacent_block_collision",
    "gain_jump",
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    errors: list[str] = []

    for script in (
        "check_assembly_ready.py",
        "check_assembly_package.py",
    ):
        r = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / script)],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        if r.stdout:
            print(r.stdout.rstrip())
        if r.returncode != 0:
            errors.append(f"{script} failed")
            if r.stderr:
                print(r.stderr.rstrip(), file=sys.stderr)

    asm_path = ROOT / "corpus" / "assembly" / "alternate_track_assembly_latest.json"
    qc_path = ROOT / "corpus" / "assembly" / "system_qc_latest.json"
    voice_map = ROOT / "corpus" / "tts" / "speaker_voice_map_latest.json"
    voice_lookup = ROOT / "corpus" / "tts" / "voice_lookup_latest.json"
    pkg_path = ROOT / "corpus" / "assembly" / "assembly_lineage_qc_package_latest.json"
    track_a = ROOT / "corpus" / "evidence" / "track_a_evidence_pack_latest.json"
    track_a_doc = ROOT / "docs" / "s8" / "track-a-package-acceptance.md"
    path_confirm = ROOT / "corpus" / "evidence" / "required_artifacts_confirmation_latest.json"

    for label, path in (
        ("assembly_latest", asm_path),
        ("system_qc_latest", qc_path),
        ("speaker_voice_map", voice_map),
        ("voice_lookup", voice_lookup),
        ("assembly_package", pkg_path),
        ("track_a_evidence_pack", track_a),
        ("track_a_acceptance_doc", track_a_doc),
        ("required_artifacts_confirmation", path_confirm),
    ):
        if not path.exists():
            errors.append(f"missing {label}: {path.relative_to(ROOT).as_posix()}")

    if track_a.exists():
        ta = load_json(track_a)
        if ta.get("decision") != "Accepted":
            errors.append(f"Track A pack decision is {ta.get('decision')!r}, expected Accepted")
        if ta.get("package_id") is None:
            errors.append("Track A pack missing package_id")

    if asm_path.exists():
        asm = load_json(asm_path)
        if asm.get("silent_truncation") is True:
            errors.append("assembly silent_truncation=true (forbidden)")
        mux = asm.get("mux_policy") or {}
        if mux.get("shortest_flag") is True:
            errors.append("assembly mux_policy.shortest_flag must be false (AVL-45)")
        for p in asm.get("placed") or []:
            if p.get("silent_truncation") is True:
                errors.append(f"{p.get('block_id')}: silent_truncation true")
            if "speaker_id" not in p or not p.get("speaker_id"):
                errors.append(f"{p.get('block_id')}: missing speaker_id in placed lineage")
            if "residual_vs_available_ms" not in p:
                errors.append(
                    f"{p.get('block_id')}: missing residual_vs_available_ms in placed lineage"
                )

    if pkg_path.exists():
        pkg = load_json(pkg_path)
        upstream = pkg.get("upstream_inputs") or {}
        for key in ("voice_map", "voice_lookup"):
            rel = upstream.get(key)
            if not rel:
                errors.append(f"package missing upstream_inputs.{key}")
                continue
            if not (ROOT / rel).exists():
                errors.append(f"package broken pointer {key}: {rel}")
            if key == "voice_map" and "voice_map_latest.json" in Path(rel).name:
                if "speaker_voice_map" not in Path(rel).name:
                    errors.append(
                        "package voice_map must point to speaker_voice_map_*.json (AVL-45)"
                    )

    if qc_path.exists():
        qc = load_json(qc_path)
        hard = [
            f
            for f in (qc.get("findings") or [])
            if f.get("category") in HARD_FAIL_CATEGORIES
            and f.get("severity") in ("high", "medium")
        ]
        for f in hard:
            errors.append(
                f"QC hard fail {f.get('id')}: {f.get('category')} ({f.get('severity')})"
            )

    if errors:
        print("FAIL - not ready for evidence freeze", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print("OK - ready for S8 evidence freeze")
    print("  hard QC categories clear (voice/collision/gain)")
    print("  residual_french / overflow spill / abrupt joins may remain logged")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
