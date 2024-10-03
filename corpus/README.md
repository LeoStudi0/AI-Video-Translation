# Corpus iterations (S4)

Versioned French transcript/SRT/speaker tables for the AVL corpus gate.

**Plan:** [docs/s4/corpus-iteration-plan.md](../docs/s4/corpus-iteration-plan.md)  
**YouTrack:** AVL-19  

| Version | Purpose |
|---------|---------|
| `v1_raw_asr` | Immutable raw ASR capture |
| `v2_language_correction` | Language / wording fixes |
| `v3_speaker_split_correction` | Speaker IDs, merges, splits |
| `v4_timing_boundary_correction` | Start/end and block boundaries |

Do not run bulk TTS until `manifest.json` points at an approved **v4** (or explicitly gated later version).
