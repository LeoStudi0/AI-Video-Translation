# AI-Driven Video Translation & Dubbing (AVL)

Leo Studio experimental pipeline for **French → English** documentary-style localization: transcription/diarization support, human-in-the-loop corpus correction, per-block TTS with adaptive timing, and **English alternate-track** assembly over the original French mix.

**Period:** 1 July 2024 – 30 June 2025  
**Repository:** [leo-studio/ai-video](https://gitea.personalsoftware.space/leo-studio/ai-video)  
**Tracker:** YouTrack project **AVL**

## What this project is

A custom multi-stage pipeline built because off-the-shelf overlay/dubbing tools failed on mixed mono French documentary audio (Québécois speech, multi-speaker needs, timing fit). Work was practiced and evidenced primarily on **proxy media**, with Leo-scale (~270-block / ~17 min) structures kept as **scaffolds** where the master was not fully automated in FY.

## FY outcomes (honest)

| Area | Status |
|------|--------|
| Source separation (U1) | **Open** — no acceptable auto dialogue removal without bed damage |
| ASR / diarization / corpus (U2) | **Partially resolved** — method + HITL corpus path; not full automation |
| TTS timing fit (U3) | **Partially resolved** — adaptive 1.0×–1.25× method; overflow flagged (no silent truncation) |
| Delivery path | English **alternate track** over retained French mix |
| Character generation | **Out of scope** for this FY |

### Providers actually executed vs planned

| Tier | Technology | FY fact |
|------|------------|---------|
| **Actually executed** | `faster-whisper` (local) | Primary ASR/diarize on proxy |
| **Actually executed** | `edge-tts` | TTS clips + lineage (OpenAI voice tags recorded as planned IDs) |
| **Planned / blocked** | `gpt-4o-transcribe-diarize` | Not run (no paid key) — do not cite ~254 segments as Confirmed |
| **Planned / blocked** | OpenAI `tts-1-hd` (nova/sage/echo) | Not run — do not cite 264 `tts-1-hd` clips as Confirmed |

Authority for this split: FY Test Report and evidence under `docs/` + `corpus/`.

## Quick start

```bash
# From the ai-video repo root
python scripts/run_project_tour.py
```

Demo assembly (proxy):  
`assets/s7/assembly/alternate_track_2025-01-14/proxy_en_alternate_over_fr_2025-01-14.mp4`

## Repository layout

```text
docs/           Experiment notes, gates, close-out pack
corpus/         Versioned ASR/SRT/TTS/assembly machine evidence
scripts/        Pipeline, gates, and report builders
assets/         Media (often gitignored) — clips, separation, TTS, assembly
```

## Key documents

| Document | Role |
|----------|------|
| [docs/closeout/fy-package-acceptance-g6.md](docs/closeout/fy-package-acceptance-g6.md) | GATE G6 / FY package acceptance |
| [docs/closeout/AVL_FY_Test_Report_v1.0.docx](docs/closeout/AVL_FY_Test_Report_v1.0.docx) | Formal test report (proxy honesty) |
| [docs/closeout/AI-Video-Report.csv](docs/closeout/AI-Video-Report.csv) | YouTrack spent-time timesheet |
| [docs/closeout/provider-model-claim-reconciliation.md](docs/closeout/provider-model-claim-reconciliation.md) | Executed vs Planned vs Confirmed rules |
| [docs/sprint-calendar.md](docs/sprint-calendar.md) | Sprint windows + card dates |
| [docs/experiment-log.md](docs/experiment-log.md) | Ticket-level experiment log |
| [docs/s2/u1-decision-alternate-track.md](docs/s2/u1-decision-alternate-track.md) | U1 alternate-track decision |

Package planning docs (parent folder): Project Plan, Sprint Plan, Test Plan, BRD Draft — must follow the same Executed / Planned / Confirmed split as the Test Report.

## Team (FY)

Olivier Gingras-Audet (Technical Direction) · Emil Karachun (AI Developer) · Marie-Philippe Poulin Samson (Linguistic) · Emmanuel Campeau (AV / assembly) · Daphne Messier (PM / records) · Emilie (QA / freeze)
