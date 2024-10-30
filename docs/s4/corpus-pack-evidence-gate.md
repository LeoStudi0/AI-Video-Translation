# S4 — Evidence Gate: Corpus pack and TTS rule lock

**YouTrack:** AVL-26  
**Sprint:** S4 - Corpus Gate (21 Oct–1 Nov 2024)  
**Date recorded:** 2024-10-30  
**Owner:** Olivier Gingras-Audet (`olivier-leo-studio`) — Technical Direction  
**Status:** Complete — Corpus pack indexed; TTS rule locked; U2 marked partially resolved  
**Scope:** Proxy practice corpus (not Leo ~270-block / 10-speaker master claim)

## Purpose

Index corpus artifacts (4 transcript iterations, 2 FR SRT, speaker table). Lock rule: **no bulk TTS until selected corpus version is approved**. Mark **U2 partially resolved**.

## Gate result

| Item | Status |
|------|--------|
| Corpus pack indexed | **Pass** |
| Selected corpus version recorded | **Pass** (`corpus_pack_proxy_2024-10-30`) |
| TTS rule locked | **Pass** |
| U2 working status | **Partially resolved** |
| Claim of full Québécois 270×10 automation | **Forbidden** (not claimed) |

---

## 1. Artifact index

### 1.1 Transcript iterations (4)

| # | Version | Path | Ticket |
|---|---------|------|--------|
| T1 | v1 raw ASR | `corpus/v1_raw_asr/` | AVL-15/21 seed |
| T2 | v2 language correction | `corpus/v2_language_correction/` | AVL-21 |
| T3 | v3 speaker/split | `corpus/v3_speaker_split_correction/` | AVL-22 |
| T4 | v4 timing/boundary + TTS windows | `corpus/v4_timing_boundary_correction/` | AVL-23 |

### 1.2 French SRT (2)

| # | Version | Dated file | Cues (proxy) | Ticket |
|---|---------|------------|--------------|--------|
| S1 | FR SRT v1 | `corpus/srt/fr_v1_2024-10-25.srt` | 8 | AVL-24 |
| S2 | FR SRT v2 | `corpus/srt/fr_v2_2024-10-25.srt` | 20 | AVL-24 |

**Selected FR for downstream:** **FR SRT v2** (finalized line breaks / sub-cue times).

### 1.3 Speaker table

| Artifact | Path | Ticket |
|----------|------|--------|
| 270-row table (8 validated + 262 placeholders) | `corpus/speaker_table/speaker_table_270_2024-10-28.json` | AVL-25 |
| Correction notes | `corpus/speaker_table/correction_notes.json` | AVL-25 |

**TTS voice mapping:** only rows with `validation_status=validated_proxy`.

Machine index: `docs/s4/corpus-pack-index.json`

---

## 2. Selected / approved corpus version

| Field | Value |
|-------|--------|
| Pack ID | `corpus_pack_proxy_2024-10-30` |
| Approved by | Olivier Gingras-Audet |
| Date | 2024-10-30 |
| Iteration pointer | `v4_timing_boundary_correction` |
| FR SRT pointer | `fr_v2_2024-10-25` |
| Speaker table pointer | `speaker_table_270_2024-10-28` (validated rows only) |
| Timing windows | `corpus/v4_timing_boundary_correction/timing_windows.json` |

---

## 3. TTS rule lock (mandatory)

**Rule:** No bulk TTS (and no EN script lock for bulk generation) until the **selected corpus pack ID** above is the active approved version.

| Allowed | Forbidden |
|---------|-----------|
| Experiments on single blocks with explicit lab notes | Bulk TTS from raw ASR (v1) |
| Bulk TTS only from approved pack pointers | Using placeholder speaker rows (09–270) |
| Re-approval required if corpus files change | Silent swap of SRT/speaker table under the same pack ID |

Lock file: `corpus/TTS_RULE_LOCK.md`  
Also reflected in `corpus/manifest.json` (`s4_gate_ready`, `approved_pack_id`, `tts_bulk_allowed`).

---

## 4. U2 status

**U2 — Québécois ASR / diarization / time alignment**

| Before S4 gate | After AVL-26 |
|----------------|--------------|
| Partially resolved (stated in AVL-3 draft) | **Partially resolved — confirmed** |

**Why partial (not closed):** Human-in-the-loop corpus path works on proxy; full Québécois ~10-speaker / ~270-block reliability on Leo master remains open (continued S10). Automation alone is still unsafe for TTS (AVL-17).

See updated note in `docs/s0/u1-u3-uncertainty-statements.md`.

---

## 5. Acceptance

| Role | Name | Decision |
|------|------|----------|
| Technical Direction | Olivier Gingras-Audet | **Accept** corpus pack + TTS lock for proxy practice path |

YouTrack: Comment `Accepted: Corpus pack corpus_pack_proxy_2024-10-30; TTS lock active; U2 partial` then Done.
