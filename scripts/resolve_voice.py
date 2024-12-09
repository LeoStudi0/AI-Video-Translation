#!/usr/bin/env python3
"""
AVL-30 — Resolve speaker/tag → OpenAI voice profile for TTS.

Usage:
  python scripts/resolve_voice.py --speaker SPEAKER_00
  python scripts/resolve_voice.py --tag MELINA
  python scripts/resolve_voice.py --check
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_lookup() -> dict:
    path = ROOT / "corpus" / "tts" / "voice_lookup_latest.json"
    if not path.exists():
        path = ROOT / "corpus" / "tts" / "voice_lookup_2024-11-21.json"
    if not path.exists():
        raise FileNotFoundError("voice lookup missing — run scripts/build_speaker_voice_map.py")
    return json.loads(path.read_text(encoding="utf-8"))


def normalize_speaker_id(speaker: str) -> str:
    """Accept SPEAKER_00 / speaker_00 / Speaker_00."""
    s = speaker.strip()
    upper = s.upper()
    if upper.startswith("SPEAKER_"):
        # Keep SPEAKER_ prefix + preserve numeric suffix width
        suffix = upper[len("SPEAKER_") :]
        return f"SPEAKER_{suffix}"
    return s


def resolve(*, speaker: str | None = None, tag: str | None = None) -> dict:
    lookup = load_lookup()
    if tag:
        key = tag.upper()
        if key not in lookup["by_tag"]:
            raise KeyError(f"unknown role tag {tag!r}")
        return {"resolved_via": "tag", "tag": key, **lookup["by_tag"][key]}
    if speaker:
        sid = normalize_speaker_id(speaker)
        row = lookup["by_speaker_id"].get(sid)
        if not row or not row.get("profile_id"):
            raise KeyError(f"speaker {speaker!r} has no voice assignment")
        tag_key = row["role_tag"]
        profile = lookup["by_tag"][tag_key]
        return {"resolved_via": "speaker_id", "speaker_id": sid, "tag": tag_key, **profile}
    raise ValueError("provide --speaker or --tag")


def check_map() -> int:
    lookup = load_lookup()
    expected = {"MELINA": "nova", "FEMALE": "sage", "MALE": "echo", "SOURCE": "original"}
    errors = []
    for tag, voice in expected.items():
        got = lookup["by_tag"].get(tag, {}).get("target_voice")
        if got != voice:
            errors.append(f"{tag}: expected target_voice={voice!r}, got {got!r}")
    for sid in ("SPEAKER_00", "SPEAKER_01"):
        if sid not in lookup["by_speaker_id"]:
            errors.append(f"missing proxy assignment {sid}")
        elif lookup["by_speaker_id"][sid].get("role_tag") != "MALE":
            errors.append(f"{sid} should map to MALE on proxy")
    if errors:
        print("FAIL")
        for e in errors:
            print(" -", e)
        return 1
    print("OK - working map MELINA->nova, FEMALE->sage, MALE->echo, SOURCE->original")
    print(
        "proxy:",
        "SPEAKER_00->",
        lookup["by_speaker_id"]["SPEAKER_00"]["provider_voice_id"],
        "SPEAKER_01->",
        lookup["by_speaker_id"]["SPEAKER_01"]["provider_voice_id"],
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Resolve AVL-30 voice mapping")
    parser.add_argument("--speaker", help="Diarization speaker id (e.g. SPEAKER_00)")
    parser.add_argument("--tag", help="Role tag (MELINA|FEMALE|MALE|SOURCE)")
    parser.add_argument("--check", action="store_true", help="Validate working map")
    args = parser.parse_args()

    if args.check:
        return check_map()
    if not args.speaker and not args.tag:
        parser.error("provide --speaker, --tag, or --check")
    try:
        result = resolve(speaker=args.speaker, tag=args.tag)
    except (KeyError, FileNotFoundError, ValueError) as e:
        print("FAIL:", e)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
