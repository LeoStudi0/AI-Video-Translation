# S2 — U1 decision record: alternate-track delivery path

**YouTrack:** AVL-12  
**Sprint:** S2 - Separation B (26 Aug–6 Sep 2024)  
**Date recorded:** 2024-09-03  
**Owner / Technical Direction:** Olivier Gingras-Audet (`olivier-leo-studio`)  
**Status:** Accepted — deliverable architecture locked

## Decision (accepted)

**Acceptable automatic dialogue removal was not achieved** on this mixed master (proxy practice path; Leo baseline = mono 16 kHz combined dialogue/music/SFX, no stems) **without material bed damage**.

**Deliverable architecture is locked to:**  
**English as an alternate audio track over the original French mix** (not a replaced/silent French bed).

**U1 remains Open** for the remainder of the project span (continuity in S9). This decision does **not** close U1.

## Evidence basis

| Sprint / ticket | Finding |
|-----------------|---------|
| S0 AVL-2 | OTS overlay → dual-language (French remains under English) |
| S1 AVL-5 / AVL-6 | Demucs / UVR-MDX: speech attenuation destroys bed **or** leaves residual speech |
| S1 AVL-8 | Failure-mode library: FM-RF / FM-ML / FM-SX / FM-EB — no accepted config |
| S2 AVL-9 | Centre-channel / EQ / gate / recombine fail on dual-mono / spectral overlap |
| S2 AVL-10 | Tradeoff: low residual French ↔ empty/unusable bed |

## What is forbidden after this gate

- Claiming successful source separation / clean French-bed replace for this master  
- Product language that implies dialogue was removed without bed damage  
- Treating U1 as Closed based on S1–S2 results alone  

## What is required going forward

- Assemble and QC **English alternate track** over original French mix (S7 path)  
- Keep negative separation findings in the evidence pack  
- Any new U1 hypothesis must be logged without rewriting this gate  

## Acceptance

| Role | Name | Decision | Date |
|------|------|----------|------|
| Technical Direction (CEO / Architect) | Olivier Gingras-Audet | **Accept** | 2024-09-03 |

## Record location

| Artifact | Path |
|----------|------|
| This decision | `docs/s2/u1-decision-alternate-track.md` |
| Related | AVL-8 failure-mode library; AVL-10 tradeoff |
| Experiment log | `docs/experiment-log.md` |
