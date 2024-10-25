# French SRT versions (AVL-24)

Dated French subtitle exports for the corpus gate.

| Version | Dated file | Cues (proxy) | Purpose |
|---------|------------|--------------|---------|
| **fr_v1** | `fr_v1_YYYY-MM-DD.srt` | block-level | Consolidated corrected transcript |
| **fr_v2** | `fr_v2_YYYY-MM-DD.srt` | sentence wrap | Finalized timecodes / line breaks |

**Leo target:** ~270 blocks on the documentary master.  
**This proxy pack:** see `index.json` (`meets_leo_target: false` until master re-run).

Rebuild:

```bash
python scripts/build_fr_srt_v1_v2.py
```
