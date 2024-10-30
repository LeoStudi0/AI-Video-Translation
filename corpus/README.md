Versioned French transcript/SRT/speaker tables for the AVL corpus gate.

**Plan:** [docs/s4/corpus-iteration-plan.md](../docs/s4/corpus-iteration-plan.md)  
**Gate:** [docs/s4/corpus-pack-evidence-gate.md](../docs/s4/corpus-pack-evidence-gate.md) (AVL-26)  
**TTS lock:** [TTS_RULE_LOCK.md](TTS_RULE_LOCK.md)  

| Version | Purpose |
|---------|---------|
| `v1_raw_asr` | Immutable raw ASR capture |
| `v2_language_correction` | Language / wording fixes |
| `v3_speaker_split_correction` | Speaker IDs, merges, splits |
| `v4_timing_boundary_correction` | Start/end and block boundaries |

Approved pack (proxy): `corpus_pack_proxy_2024-10-30`. Bulk TTS only when `manifest.json` pack ID matches the lock.
