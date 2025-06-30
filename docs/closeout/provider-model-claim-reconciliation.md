# Provider / model claim reconciliation

**Purpose:** Keep Project Plan, Sprint Plan, Test Plan, BRD, README, and FY Test Report consistent.

## Three tiers (use everywhere)

| Tier | Meaning | FY examples |
|------|---------|-------------|
| **Actually executed** | Ran in FY with archived outputs | `faster-whisper` ASR; `edge-tts` TTS; proxy alternate-track assembly |
| **Planned or historical** | Card target, dossier figure, or unpaid path | `gpt-4o-transcribe-diarize` ~254; OpenAI `tts-1-hd` × 264; Leo ~17:17 / ~270 automation complete |
| **Confirmed only when supported** | Allowed as Confirmed with logs/media | U1 Open; U2/U3 Partial; alternate-track decision; no silent truncation; gates G1–G6 |

## Do not say

- “GPT-4o produced 254 segments” as a FY Confirmed result  
- “tts-1-hd produced 264 nova/sage/echo clips” as a FY Confirmed result  
- Full Leo-master automation complete when evidence is proxy + scaffold  

## Authority docs

- FY Test Report §1.1 — `docs/closeout/AVL_FY_Test_Report_v1.0.docx`  
- README provider table — `README.md`  
- Sprint Plan §5 — `Sprint-Doc/AI_Video_Localization_Sprint_Plan_v1.1.docx`  
- BRD §1.1 — Draft v0.1: stakeholder historical baseline (requires confirmation)
