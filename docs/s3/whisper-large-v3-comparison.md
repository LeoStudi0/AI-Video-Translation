# S3 — Whisper large-v3 comparison on representative clips

**YouTrack:** AVL-16  
**Sprint:** S3 - ASR Diarization (23 Sep–4 Oct 2024)  
**Date recorded:** 2024-09-26  
**Owner:** Emil Karachun (`emil-leo-studio`)  
**Status:** Complete — proxy C1–C4 comparison vs AVL-15 primary (`faster-whisper/small`)

## Purpose

Run Whisper large-v3 comparison baseline on representative clips. Record differences vs primary ASR for error analysis. Mark working assumptions that still need validation.

## Setup

| Item | Value |
|------|--------|
| Clips | S1 C1–C4 (`assets/s1/clips/`) |
| Primary / A | `faster-whisper/small` (same family as AVL-15) |
| Comparison / B | `faster-whisper/large-v3` (CPU int8) |
| Language | `fr`, beam 5, VAD on |
| Script | `scripts/run_whisper_large_v3_comparison.py` |

Secondary check: window AVL-15 full-proxy segments into each clip’s time range (less reliable than clip-native A/B).

## Summary metrics (small vs large-v3 on identical clip WAVs)

| Clip | Category | Seq ratio | Token Jaccard | Seg small → large-v3 |
|------|----------|-----------|---------------|----------------------|
| C1 | Isolated speech | **0.32** | **0.00** | 4 → 1 |
| C2 | Speech-over-music | 0.98 | 0.96 | 2 → 2 |
| C3 | Overlapping dialogue | 1.00 | 0.92 | 2 → 5 |
| C4 | High-SFX | 0.97 | 0.81 | 3 → 4 |
| **Mean** | | **0.82** | | |

Mean primary-window vs large-v3 seq ratio: **0.65** (use as secondary only).

## Error-analysis notes

1. **C1 divergence (critical):** `small` transcribed the story opening (“Bonjour… Lucas…”). `large-v3` emitted a **meta/title hallucination**: “Une petite histoire française pour les débutants.” — classic Whisper failure mode on short / intro-like audio; **not** safe to prefer large-v3 blindly.
2. **C2–C4:** High agreement; diffs are mostly orthography / morphology (`apparus` vs `apparues`, `mille` vs `1000`, `banquiers` vs `banquier`) and punctuation/quotes (large-v3 denser dialogue markup on C4).
3. **Segmentation:** large-v3 often splits more (C3/C4) or collapses (C1 hallucination → 1 segment). Segment-count ≠ quality.
4. **vs AVL-15 primary pass:** Window mapping under-agrees with clip-native large-v3 (mean 0.65) because full-file segment boundaries cross clip cuts — prefer identical-clip A/B for model comparison.

## Working assumptions (need validation)

| ID | Assumption | Status |
|----|------------|--------|
| WA-01 | `faster-whisper/large-v3` stands in for card “Whisper large-v3” on CPU | Working — spot-check GPU/`openai-whisper` later |
| WA-02 | Proxy FR learner ≈ Québécois doc ASR error classes | **Needs validation** on Leo master |
| WA-03 | C1–C4 category labels are real ASR stress conditions | **Needs validation** |
| WA-04 | Seq ratio / Jaccard enough before human-ref WER | **Needs validation** (S4 corpus) |
| WA-05 | Primary-pass window ≈ clip-native ASR | Working w/ caveat — secondary only |
| WA-06 | Neither model safe for direct TTS | Working — S4 gate required |

## Artifacts

| Artifact | Path |
|----------|------|
| This note | `docs/s3/whisper-large-v3-comparison.md` |
| Committable summary | `docs/s3/asr/whisper_large_v3_comparison_summary.json` |
| Full archive | `assets/s3/asr/whisper_large_v3_comparison/comparison_v1/` |

## Re-run

```bash
python scripts/run_whisper_large_v3_comparison.py
```
