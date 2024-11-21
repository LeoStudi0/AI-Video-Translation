#!/usr/bin/env python3
"""
AVL-30 — Configure speaker-to-voice mapping (nova / sage / echo).

Working tag map:
  MELINA → nova
  FEMALE → sage
  MALE   → echo
  SOURCE → original (no TTS; keep source audio)

Writes corpus/tts/ voice profiles + speaker map with provider voice IDs/settings.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE = "2024-11-21"
OUT = ROOT / "corpus" / "tts"
MANIFEST = ROOT / "corpus" / "manifest.json"

# OpenAI TTS voice names are the provider IDs for tts-1 / tts-1-hd.
PROFILES = {
    "MELINA": {
        "profile_id": "MELINA",
        "target_voice": "nova",
        "provider": "openai",
        "provider_voice_id": "nova",
        "tts_enabled": True,
        "settings": {
            "model": "tts-1-hd",
            "response_format": "mp3",
            "speed": 1.0,
            "language_hint": "en",
        },
        "notes": "Named female lead / Melina-class profile → OpenAI nova.",
    },
    "FEMALE": {
        "profile_id": "FEMALE",
        "target_voice": "sage",
        "provider": "openai",
        "provider_voice_id": "sage",
        "tts_enabled": True,
        "settings": {
            "model": "tts-1-hd",
            "response_format": "mp3",
            "speed": 1.0,
            "language_hint": "en",
        },
        "notes": "Generic female dialogue → OpenAI sage.",
    },
    "MALE": {
        "profile_id": "MALE",
        "target_voice": "echo",
        "provider": "openai",
        "provider_voice_id": "echo",
        "tts_enabled": True,
        "settings": {
            "model": "tts-1-hd",
            "response_format": "mp3",
            "speed": 1.0,
            "language_hint": "en",
        },
        "notes": "Generic male dialogue → OpenAI echo.",
    },
    "SOURCE": {
        "profile_id": "SOURCE",
        "target_voice": "original",
        "provider": "none",
        "provider_voice_id": None,
        "tts_enabled": False,
        "settings": {
            "passthrough": True,
            "mix_policy": "keep_source_audio",
        },
        "notes": "No TTS; retain original source audio for this tag.",
    },
}

# Role-tag → profile (card working map)
TAG_MAP = {
    "MELINA": "MELINA",
    "FEMALE": "FEMALE",
    "MALE": "MALE",
    "SOURCE": "SOURCE",
}

# Proxy diarization speakers → role tag → profile
# Lucas + bank employee are both male-presenting on the proxy clip.
SPEAKER_ASSIGNMENTS = [
    {
        "speaker_id": "SPEAKER_00",
        "display_name": "Lucas",
        "role_tag": "MALE",
        "profile_id": "MALE",
        "status": "active_proxy",
        "notes": "Narrator/protagonist → MALE → echo.",
    },
    {
        "speaker_id": "SPEAKER_01",
        "display_name": "Employe_banque",
        "role_tag": "MALE",
        "profile_id": "MALE",
        "status": "active_proxy",
        "notes": "Bank employee (monsieur address) → MALE → echo.",
    },
]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)

    profiles_doc = {
        "ticket": "AVL-30",
        "date_recorded": DATE,
        "owner": "Emil Karachun",
        "provider_default": "openai",
        "working_map": {
            "MELINA": "nova",
            "FEMALE": "sage",
            "MALE": "echo",
            "SOURCE": "original",
        },
        "profiles": list(PROFILES.values()),
        "note": (
            "Provider voice IDs are OpenAI TTS voice names (nova/sage/echo). "
            "SOURCE has no voice ID — passthrough original audio."
        ),
    }
    profiles_path = OUT / f"voice_profiles_{DATE}.json"
    profiles_path.write_text(
        json.dumps(profiles_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / "voice_profiles_latest.json").write_text(
        json.dumps(profiles_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Reserved Leo slots SPEAKER_02–09: unassigned (may later use MELINA/FEMALE/MALE)
    reserved = []
    for i in range(2, 10):
        reserved.append(
            {
                "speaker_id": f"SPEAKER_{i:02d}",
                "display_name": None,
                "role_tag": None,
                "profile_id": None,
                "status": "unassigned_proxy",
                "notes": "Reserved for Leo documentary; assign MELINA/FEMALE/MALE/SOURCE when known.",
            }
        )

    map_doc = {
        "ticket": "AVL-30",
        "date_recorded": DATE,
        "owner": "Emil Karachun",
        "approved_pack_id": "corpus_pack_proxy_2024-10-30",
        "tag_to_profile": TAG_MAP,
        "tag_to_voice": {
            "MELINA": "nova",
            "FEMALE": "sage",
            "MALE": "echo",
            "SOURCE": "original",
        },
        "speaker_assignments": SPEAKER_ASSIGNMENTS + reserved,
        "resolution_order": [
            "explicit_block_tag (MELINA|FEMALE|MALE|SOURCE)",
            "speaker_id → role_tag → profile",
            "fail closed if unresolved (do not invent voice)",
        ],
        "profiles_path": str(profiles_path.relative_to(ROOT)).replace("\\", "/"),
        "note": (
            "Proxy maps SPEAKER_00/01 → MALE → echo. "
            "MELINA/FEMALE/SOURCE profiles configured for Leo and tagged blocks."
        ),
    }
    map_path = OUT / f"speaker_voice_map_{DATE}.json"
    map_path.write_text(json.dumps(map_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "speaker_voice_map_latest.json").write_text(
        json.dumps(map_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Compact YAML-friendly lookup for scripts
    lookup = {
        "ticket": "AVL-30",
        "date_recorded": DATE,
        "by_tag": {
            tag: {
                "profile_id": PROFILES[pid]["profile_id"],
                "provider": PROFILES[pid]["provider"],
                "provider_voice_id": PROFILES[pid]["provider_voice_id"],
                "target_voice": PROFILES[pid]["target_voice"],
                "tts_enabled": PROFILES[pid]["tts_enabled"],
                "settings": PROFILES[pid]["settings"],
            }
            for tag, pid in TAG_MAP.items()
        },
        "by_speaker_id": {
            a["speaker_id"]: {
                "role_tag": a["role_tag"],
                "profile_id": a["profile_id"],
                "provider_voice_id": PROFILES[a["profile_id"]]["provider_voice_id"]
                if a["profile_id"]
                else None,
                "tts_enabled": PROFILES[a["profile_id"]]["tts_enabled"]
                if a["profile_id"]
                else False,
            }
            for a in SPEAKER_ASSIGNMENTS
        },
    }
    lookup_path = OUT / f"voice_lookup_{DATE}.json"
    lookup_path.write_text(json.dumps(lookup, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "voice_lookup_latest.json").write_text(
        json.dumps(lookup, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    if MANIFEST.exists():
        man = json.loads(MANIFEST.read_text(encoding="utf-8"))
        man["selected_voice_profiles"] = str(profiles_path.relative_to(ROOT)).replace("\\", "/")
        man["selected_speaker_voice_map"] = str(map_path.relative_to(ROOT)).replace("\\", "/")
        man["selected_voice_lookup"] = str(lookup_path.relative_to(ROOT)).replace("\\", "/")
        man["tts_voice_map_ticket"] = "AVL-30"
        MANIFEST.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Wrote {profiles_path.relative_to(ROOT)}")
    print(f"Wrote {map_path.relative_to(ROOT)}")
    print(f"Wrote {lookup_path.relative_to(ROOT)}")
    print("Working map: MELINA->nova, FEMALE->sage, MALE->echo, SOURCE->original")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
