# AVL-37 — Block rate log (251 within / 13 overflow)

**Date recorded:** 2024-12-13  
**Sprint:** S6 - Adaptive Timing (9–20 Dec 2024)  
**Owner:** Emil Karachun  

## Goal

Generate a block-level log of computed rates, pass/fail, and overflow flags.  
Evidence-aligned target: **251 within tolerance** + **13 accepted overflow**.  
Enforce **no silent truncation**.

## Counts

| Bucket | Count |
|--------|-------|
| Total blocks | **264** |
| Within tolerance | **251** |
| Accepted overflow (flagged) | **13** |
| Silent truncation | **0** (forbidden) |

### Honesty split

| Source | Within | Overflow |
|--------|--------|----------|
| Proxy measured (BLK_0001–0008) | 6 | 2 (BLK_0007, BLK_0008) |
| Leo evidence slots | 245 | 11 |
| **Total** | **251** | **13** |

Proxy rates come from `adaptive_rate_v1`. Leo overflow slots are structural evidence alignment (not invented master audio).

## Policy — no silent truncation

- Overflow blocks: `overflow_flag=true`, apply ≤1.25x only, **retain residual**.  
- `silent_truncation` must be `false` on every row.  
- Builder **fails closed** if counts drift or any row sets silent truncation.

## Pass/fail labels

| Label | Meaning |
|-------|---------|
| `pass` | Within tolerance (in-band or underfill@1x / Leo within slot) |
| `fail_accepted_overflow` | Over cap; accepted + flagged for assembly |

## Artifacts

| Path | Role |
|------|------|
| `scripts/build_block_rate_log.py` | Builder + enforcement |
| `corpus/tts/block_rate_log_264_2024-12-13.json` | Full log |
| `corpus/tts/block_rate_log_264_2024-12-13.csv` | Tabular |
| `corpus/tts/accepted_overflow_13_2024-12-13.json` | Overflow-only extract |

```bash
python scripts/build_block_rate_log.py
```
