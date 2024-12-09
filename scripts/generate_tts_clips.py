#!/usr/bin/env python3
"""
AVL-31 — Generate English TTS clips with lineage (Leo target 264).

Card target: OpenAI tts-1-hd per dialogue block, versioned + lineage.
Proxy practice: validated EN blocks only (8). Remaining rows are Leo placeholders.

If OPENAI_API_KEY is set → OpenAI tts-1-hd.
Else → free edge-tts substitute with honest lineage (requested model still tts-1-hd).

Requires: python scripts/check_tts_gate.py exit 0 (unless --skip-gate).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from env_loader import load_dotenv  # noqa: E402

DATE = "2024-11-22"
LEO_TARGET_CLIPS = 264
CLIP_VERSION = "v1"
TRANSLATION_VERSION = "en_script_v1_2024-11-19"
APPROVED_PACK = "corpus_pack_proxy_2024-10-30"

EN_SCRIPT = ROOT / "corpus" / "en" / "en_script_v1_latest.json"
VOICE_LOOKUP = ROOT / "corpus" / "tts" / "voice_lookup_latest.json"
OUT_AUDIO = ROOT / "assets" / "s5" / "tts" / f"clips_{CLIP_VERSION}_{DATE}"
OUT_CORPUS = ROOT / "corpus" / "tts"
MANIFEST = ROOT / "corpus" / "manifest.json"

# edge-tts stand-ins when OpenAI key missing (map profile → neural voice)
EDGE_VOICE_BY_PROFILE = {
    "MELINA": "en-US-JennyNeural",
    "FEMALE": "en-US-AriaNeural",
    "MALE": "en-US-GuyNeural",
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def run_gate(skip: bool) -> None:
    if skip:
        print("gate: SKIPPED (--skip-gate)")
        return
    r = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_tts_gate.py")],
        cwd=str(ROOT),
    )
    if r.returncode != 0:
        raise SystemExit("TTS gate failed — fix pack/linguistic sign-off before bulk TTS")


def resolve_voice(lookup: dict, speaker_id: str) -> dict:
    row = lookup["by_speaker_id"].get(speaker_id)
    if not row or not row.get("profile_id"):
        raise KeyError(f"no voice assignment for {speaker_id}")
    tag = row["role_tag"]
    profile = dict(lookup["by_tag"][tag])
    profile["role_tag"] = tag
    profile["speaker_id"] = speaker_id
    return profile


def synthesize_openai(text: str, voice_id: str, settings: dict, out_path: Path) -> dict:
    from openai import OpenAI

    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    model = settings.get("model", "tts-1-hd")
    fmt = settings.get("response_format", "mp3")
    speed = float(settings.get("speed", 1.0))
    with client.audio.speech.with_streaming_response.create(
        model=model,
        voice=voice_id,
        input=text,
        response_format=fmt,
        speed=speed,
    ) as response:
        response.stream_to_file(out_path)
    return {
        "executed_backend": "openai",
        "executed_model": model,
        "executed_voice": voice_id,
        "openai_status": "ok",
    }


def synthesize_edge(text: str, profile_id: str, out_path: Path) -> dict:
    import edge_tts
    import asyncio

    voice = EDGE_VOICE_BY_PROFILE.get(profile_id, "en-US-GuyNeural")

    async def _run() -> None:
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(str(out_path))

    asyncio.run(_run())
    return {
        "executed_backend": "edge-tts",
        "executed_model": voice,
        "executed_voice": voice,
        "openai_status": "blocked_no_api_key",
        "substitute_note": (
            "Card targets OpenAI tts-1-hd; free edge-tts used because OPENAI_API_KEY missing."
        ),
    }


def synthesize(text: str, profile: dict, out_path: Path, force_edge: bool) -> dict:
    settings = profile.get("settings") or {}
    voice_id = profile.get("provider_voice_id")
    use_openai = (not force_edge) and bool(os.environ.get("OPENAI_API_KEY")) and voice_id
    if use_openai:
        return synthesize_openai(text, voice_id, settings, out_path)
    if not profile.get("tts_enabled"):
        raise ValueError("profile has tts_enabled=false")
    return synthesize_edge(text, profile["profile_id"], out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="AVL-31 generate TTS clips + 264 lineage")
    parser.add_argument("--skip-gate", action="store_true")
    parser.add_argument(
        "--force-edge",
        action="store_true",
        help="Force free edge-tts even if OPENAI_API_KEY is set",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Write lineage only; skip audio synthesis",
    )
    args = parser.parse_args()

    # AVL-33: honor gitignored .env so OpenAI path sees OPENAI_API_KEY
    loaded = load_dotenv()
    if loaded:
        print(f"env: loaded {loaded.relative_to(ROOT)}")

    run_gate(args.skip_gate)

    script = load_json(EN_SCRIPT)
    lookup = load_json(VOICE_LOOKUP)
    blocks = script.get("blocks") or []
    if not blocks:
        raise SystemExit("no EN script blocks")

    OUT_AUDIO.mkdir(parents=True, exist_ok=True)
    OUT_CORPUS.mkdir(parents=True, exist_ok=True)

    generated_rows: list[dict] = []
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    for s in blocks:
        bid = s["block_id"]
        speaker = s["speaker"]
        text = (s.get("en_text") or "").strip()
        if not text:
            continue
        profile = resolve_voice(lookup, speaker)
        fname = f"{bid}_{speaker}_{profile['profile_id']}_{profile['target_voice']}_{CLIP_VERSION}.mp3"
        rel = f"assets/s5/tts/clips_{CLIP_VERSION}_{DATE}/{fname}"
        out_path = ROOT / rel

        exec_meta = {
            "executed_backend": None,
            "executed_model": None,
            "executed_voice": None,
            "openai_status": "skipped_dry_run" if args.dry_run else None,
        }
        if not args.dry_run:
            exec_meta = synthesize(text, profile, out_path, force_edge=args.force_edge)
            if not out_path.exists() or out_path.stat().st_size < 100:
                raise SystemExit(f"clip missing/too small: {rel}")

        row = {
            "row": len(generated_rows) + 1,
            "clip_id": f"CLIP_{bid}_{CLIP_VERSION}",
            "block_id": bid,
            "speaker_id": speaker,
            "start_s": s.get("start_s"),
            "end_s": s.get("end_s"),
            "en_text": text,
            "source_fr": s.get("source_fr"),
            "translation_version": TRANSLATION_VERSION,
            "translation_path": str(EN_SCRIPT.relative_to(ROOT)).replace("\\", "/"),
            "voice_profile": profile["profile_id"],
            "role_tag": profile["role_tag"],
            "provider": profile.get("provider"),
            "provider_voice_id": profile.get("provider_voice_id"),
            "target_voice": profile.get("target_voice"),
            "settings": {
                "requested_model": "tts-1-hd",
                "requested_response_format": "mp3",
                "requested_speed": 1.0,
                **(profile.get("settings") or {}),
                **exec_meta,
            },
            "clip_version": CLIP_VERSION,
            "path": rel if not args.dry_run else None,
            "bytes": out_path.stat().st_size if (not args.dry_run and out_path.exists()) else None,
            "validation_status": "generated_proxy",
            "approved_pack_id": APPROVED_PACK,
            "ticket": "AVL-31",
            "generated_at_utc": generated_at,
        }
        generated_rows.append(row)
        # Sidecar lineage next to clip (when audio exists)
        if not args.dry_run:
            side = out_path.with_suffix(".json")
            side.write_text(json.dumps(row, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"OK {bid} -> {rel if not args.dry_run else '(dry-run)'}")

    # 264-row archive (proxy generated + Leo placeholders)
    archive_rows: list[dict] = []
    for r in generated_rows:
        archive_rows.append(dict(r))
    for i in range(len(archive_rows) + 1, LEO_TARGET_CLIPS + 1):
        archive_rows.append(
            {
                "row": i,
                "clip_id": f"CLIP_BLK_{i:04d}_{CLIP_VERSION}",
                "block_id": f"BLK_{i:04d}",
                "speaker_id": None,
                "start_s": None,
                "end_s": None,
                "en_text": None,
                "source_fr": None,
                "translation_version": TRANSLATION_VERSION,
                "voice_profile": None,
                "provider_voice_id": None,
                "settings": {
                    "requested_model": "tts-1-hd",
                    "requested_response_format": "mp3",
                    "requested_speed": 1.0,
                },
                "clip_version": CLIP_VERSION,
                "path": None,
                "bytes": None,
                "validation_status": "placeholder_leo_master",
                "approved_pack_id": APPROVED_PACK,
                "ticket": "AVL-31",
                "generated_at_utc": None,
            }
        )

    backend = None
    if generated_rows:
        backend = (generated_rows[0].get("settings") or {}).get("executed_backend")

    archive = {
        "ticket": "AVL-31",
        "date_recorded": DATE,
        "owner": "Emil Karachun",
        "leo_target_clips": LEO_TARGET_CLIPS,
        "generated_count": len(generated_rows),
        "placeholder_count": LEO_TARGET_CLIPS - len(generated_rows),
        "clip_version": CLIP_VERSION,
        "translation_version": TRANSLATION_VERSION,
        "approved_pack_id": APPROVED_PACK,
        "requested_model": "tts-1-hd",
        "executed_backend": backend,
        "audio_dir": str(OUT_AUDIO.relative_to(ROOT)).replace("\\", "/") if not args.dry_run else None,
        "note": (
            f"Leo target {LEO_TARGET_CLIPS} versioned clips. "
            f"Proxy generated {len(generated_rows)} from approved EN script + voice map. "
            "Placeholders excluded from QC/assembly until Leo master corpus exists."
        ),
        "rows": archive_rows,
    }

    archive_path = OUT_CORPUS / f"clips_lineage_264_{DATE}.json"
    archive_path.write_text(json.dumps(archive, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT_CORPUS / "clips_lineage_264_latest.json").write_text(
        json.dumps(archive, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Compact index of generated clips only
    index = {
        "ticket": "AVL-31",
        "date_recorded": DATE,
        "clip_version": CLIP_VERSION,
        "generated": [
            {
                "block_id": r["block_id"],
                "path": r["path"],
                "voice_profile": r["voice_profile"],
                "provider_voice_id": r["provider_voice_id"],
                "translation_version": r["translation_version"],
            }
            for r in generated_rows
        ],
        "lineage_archive": str(archive_path.relative_to(ROOT)).replace("\\", "/"),
    }
    index_path = OUT_CORPUS / f"clips_index_{DATE}.json"
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT_CORPUS / "clips_index_latest.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    if MANIFEST.exists():
        man = load_json(MANIFEST)
        man["selected_tts_clips_lineage"] = str(archive_path.relative_to(ROOT)).replace("\\", "/")
        man["selected_tts_clips_index"] = str(index_path.relative_to(ROOT)).replace("\\", "/")
        man["tts_clip_version"] = CLIP_VERSION
        man["tts_leo_target_clips"] = LEO_TARGET_CLIPS
        man["tts_proxy_generated_clips"] = len(generated_rows)
        MANIFEST.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"Archive {archive_path.relative_to(ROOT)}: "
        f"{len(generated_rows)} generated + {LEO_TARGET_CLIPS - len(generated_rows)} placeholders "
        f"= {LEO_TARGET_CLIPS}"
    )
    print(f"Backend: {backend}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
