# AVL-30 — Speaker-to-voice mapping (nova / sage / echo)

**Date recorded:** 2024-11-21  
**Sprint:** S5 - TTS Linguistic (18–29 Nov 2024)  
**Owner:** Emil Karachun  
**Pack linkage:** `corpus_pack_proxy_2024-10-30`

## Goal

Map speakers/tags to target voices. Store provider voice IDs and settings per profile.

## Working map

| Tag / profile | Target voice | Provider voice ID | TTS |
|---------------|--------------|-------------------|-----|
| MELINA | nova | `nova` (OpenAI) | Yes |
| FEMALE | sage | `sage` (OpenAI) | Yes |
| MALE | echo | `echo` (OpenAI) | Yes |
| SOURCE | original | — | No (passthrough source audio) |

## Proxy speaker assignments

| Speaker | Display | Role tag | Voice |
|---------|---------|----------|-------|
| SPEAKER_00 | Lucas | MALE | echo |
| SPEAKER_01 | Employe_banque | MALE | echo |
| SPEAKER_02–09 | (reserved Leo) | unassigned | — |

MELINA / FEMALE / SOURCE profiles are configured for Leo documentary tags and any explicit block tags; they are not forced onto the proxy males.

## Artifacts

| File | Purpose |
|------|---------|
| `corpus/tts/voice_profiles_2024-11-21.json` | Profiles + OpenAI settings (`tts-1-hd`, mp3, speed 1.0) |
| `corpus/tts/speaker_voice_map_2024-11-21.json` | Tag map + SPEAKER_* assignments |
| `corpus/tts/voice_lookup_2024-11-21.json` | Compact resolve table for TTS scripts |

## Settings per TTS profile

- **model:** `tts-1-hd`
- **response_format:** `mp3`
- **speed:** `1.0` (adaptive rate is S6; not applied here)
- **language_hint:** `en`

SOURCE profile uses `passthrough: true` / `mix_policy: keep_source_audio`.

## Rebuild / check

```bash
python scripts/build_speaker_voice_map.py
python scripts/resolve_voice.py --check
python scripts/resolve_voice.py --speaker SPEAKER_00
python scripts/resolve_voice.py --tag MELINA
```

## Honesty

OpenAI voice **names** are the provider IDs for `tts-1` / `tts-1-hd`. No paid bulk TTS was run in this card — mapping only. Bulk generation still requires AVL-26 pack lock + AVL-29 linguistic sign-off.
