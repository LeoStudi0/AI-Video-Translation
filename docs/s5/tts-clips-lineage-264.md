# AVL-31 — Generate TTS clips with lineage (264)

**Date recorded:** 2024-11-22  
**Sprint:** S5 - TTS Linguistic (18–29 Nov 2024)  
**Owner:** Emil Karachun  
**Pack:** `corpus_pack_proxy_2024-10-30`  
**Gates:** AVL-26 pack lock + AVL-29 linguistic sign-off (via `check_tts_gate.py`)

## Goal

Generate English audio per dialogue block using **OpenAI `tts-1-hd`**. Associate each clip with translation version, voice profile, and settings. Archive **264** versioned clips.

## What ran (proxy honesty)

| Item | Value |
|------|-------|
| Leo target clips | **264** |
| Proxy generated | **8** (validated EN blocks) |
| Placeholders | **256** (`placeholder_leo_master`) |
| Translation version | `en_script_v1_2024-11-19` |
| Voice map | AVL-30 (proxy SPEAKER_* → MALE → echo) |
| Requested model | `tts-1-hd` |
| Executed backend | **edge-tts** free substitute (`OPENAI_API_KEY` missing) |

OpenAI path is implemented in `scripts/generate_tts_clips.py`. Re-run with a key in `.env` / environment to produce true `tts-1-hd` clips (same lineage schema).

## Artifacts

| Path | Role |
|------|------|
| `assets/s5/tts/clips_v1_2024-11-22/*.mp3` | Generated proxy audio (gitignored) |
| `assets/s5/tts/clips_v1_2024-11-22/*.json` | Per-clip lineage sidecars |
| `corpus/tts/clips_lineage_264_2024-11-22.json` | 264-row versioned archive |
| `corpus/tts/clips_index_2024-11-22.json` | Generated-only index |

## Lineage fields (per generated clip)

- `translation_version` / EN script path  
- `voice_profile`, `provider_voice_id`, `target_voice`  
- `settings.requested_model` = `tts-1-hd` + executed backend/model/voice  
- `approved_pack_id`, `clip_version`, `block_id`, `speaker_id`

## Rebuild

```bash
python scripts/check_tts_gate.py
python scripts/generate_tts_clips.py
# with OpenAI:
#   set OPENAI_API_KEY=...   (or .env)
#   python scripts/generate_tts_clips.py
```

## Note

Placeholder rows have no audio paths and must not enter bulk QC/assembly. Same exclusion rule family as speaker-table / EN-SRT placeholders.
