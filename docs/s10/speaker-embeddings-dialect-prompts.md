# S10 — Speaker reference embeddings and dialect prompts (U2)

**YouTrack:** AVL-57  
**Sprint:** S10 - U2 U3 Continuity (7–18 Apr 2025)  
**Date recorded:** 2025-04-08  
**Owner:** Marie-Philippe Poulin Samson (`marie-philippe-leo-studio`) — Linguistic Reviewer / corpus  
**Status:** Complete — trial vs validated pack; HITL gates retained  
**Hypothesis:** H-U2-S10-01  
**Metrics:** `corpus/u2_continuity/u2_embeddings_dialect_trial_2025-04-08.json`  
**Rebuild:** `python scripts/trial_u2_embeddings_dialect_prompts.py`  
**Scope:** Proxy practice (`corpus_pack_proxy_2024-10-30`) — not Leo ~270-block / ~10-speaker claim

## Purpose

Trial **speaker reference embeddings** and **dialect-specific / register prompts** against the validated corpus. Measure **correction delta** vs the project baseline (speaker/text errors). Keep **human approval gates**.

## Project baseline (what we compare to)

| Layer | Source | Count / fact |
|-------|--------|--------------|
| Validated pack | AVL-26 | `corpus_pack_proxy_2024-10-30` |
| Gold text + speaker | v4 segments | 8 blocks; SPEAKER_00 + SPEAKER_01 |
| HITL text corrections | v2 `language_corrections.json` | **5** (EC-CE ×3, EC-OR ×2) |
| HITL speaker ops | v3 `split_reassign_log.json` | **8** ops (incl. employee split → SPEAKER_01) |
| Automation primary | AVL-15 | **1** speaker (collapse) on same proxy |

Not a published Leo WER. Placeholder “~28–32% correction rate” remains a working assumption only (A-04).

## Conditions

| ID | ASR prompt | Diarization |
|----|------------|-------------|
| **A0** | None | MFCC agglomerative (unconstrained) |
| **A1** | Dialect/register `initial_prompt` | Unconstrained |
| **A2** | None | MFCC **reference enrollment** (BLK_0001→00, BLK_0007→01) |
| **A3** | Dialect/register prompt | Reference enrollment |

Model: `faster-whisper/small`, language=`fr`, CPU int8.  
Prompt is labeled honestly as **FR register / context** (proxy is not verified joual).

## Results vs gold v4

| Condition | Mean CER ↓ | Speaker accuracy ↑ | Speakers found | BLK_0007 = SPEAKER_01? | Known text flags left |
|-----------|-----------:|-------------------:|:--------------:|:----------------------:|----------------------:|
| A0 baseline | 1.372 | **0.875** | 1 | No | 5 |
| A1 dialect prompt | **0.532** | 0.875 | 1 | No | 5 |
| A2 speaker refs | 1.372 | 0.750 | **2** | **Yes** | 5 |
| A3 prompt + refs | **0.532** | 0.375 | **2** | **Yes** | 5 |

### Correction delta vs A0

| Condition | Δ CER | Δ speaker accuracy | BLK_0007 fixed? |
|-----------|------:|-------------------:|:---------------:|
| A1 | **−0.84** | 0.00 | No |
| A2 | 0.00 | −0.125 | **Yes** |
| A3 | **−0.84** | −0.50 | **Yes** |

## Reading

| Finding | Implication |
|---------|-------------|
| Dialect/register prompt (A1/A3) | **Large text CER drop** vs A0 on this proxy |
| Speaker reference embeddings (A2/A3) | Recover **SPEAKER_01** on BLK_0007 (employee turn) where unconstrained collapse fails |
| Combined A3 | Best text + employee detection, but **overall speaker accuracy falls** (over-assignment to refs) |
| Known EC-CE/EC-OR flags | Still **5** residual flag hits — automation does not clear the HITL text correction set |
| HITL | Still required before TTS |

**One sentence:** Dialect/register prompts improve text alignment to the validated corpus; speaker-reference embeddings help the employee-turn case but are not a drop-in replacement for HITL speaker correction.

## Human approval gates (retained)

| Gate | Status |
|------|--------|
| Approved pack ID | Unchanged `corpus_pack_proxy_2024-10-30` |
| AVL-29 EN linguistic sign-off | **approved** retained |
| `corpus/TTS_RULE_LOCK.md` | Present |
| `python scripts/check_tts_gate.py` | **Pass** (exit 0) |
| Auto-promote trial output to validated corpus | **Forbidden** |

## H-U2-S10-01 / U2 status

| Field | Value |
|-------|--------|
| Hypothesis on proxy | **Partially supported** (text prompt gain; speaker-ref helps BLK_0007 only) |
| Safe without HITL? | **No** |
| U2 status | Remains **Partially resolved** |
| Forbidden | Closing U2; Leo 270 reliability; skipping linguistic/TTS gates |

## Record location

| Artifact | Path |
|----------|------|
| This note | `docs/s10/speaker-embeddings-dialect-prompts.md` |
| Metrics JSON | `corpus/u2_continuity/u2_embeddings_dialect_trial_2025-04-08.json` |
| Latest | `corpus/u2_continuity/u2_embeddings_dialect_trial_latest.json` |
| Script | `scripts/trial_u2_embeddings_dialect_prompts.py` |
| Media | `assets/s10/u2_embeddings_dialect/2025-04-08/` |
