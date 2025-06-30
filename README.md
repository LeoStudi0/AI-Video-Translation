# AI-Driven Video Translation & Dubbing Pipeline (AVL)

Leo Studio experimental pipeline: French → English alternate-track dubbing (proxy practice media until Leo master is available).

- **YouTrack:** AVL  
- **S0 window:** 1–12 Jul 2024  
- **Primary development:** Emil Karachun  
- **Calendar:** [docs/sprint-calendar.md](docs/sprint-calendar.md)

## Repo layout

```text
docs/s0/        Sprint 0 evidence notes
docs/s1/        Sprint 1 separation notes
docs/s2/        Sprint 2 reconstruction notes
assets/source/  Proxy media (gitignored)
assets/s0/ots/  OTS overlay samples (gitignored)
assets/s1/clips/ Separation clip set (gitignored)
assets/s2/recon/ Centre-channel / EQ / gate outputs (gitignored)
```

## Sprint 0 (complete — local)

- [AVL-1 source characterization](docs/s0/source-audio-characterization.md) — 2024-07-01
- [AVL-2 OTS overlay dual-language failure](docs/s0/ots-overlay-dual-language-failure.md) — 2024-07-05
- [AVL-3 U1–U3 uncertainty statements](docs/s0/u1-u3-uncertainty-statements.md) — 2024-07-08 (pending Olivier acceptance)

## Sprint 1 (complete — local)

- [AVL-4 separation clip set](docs/s1/separation-clip-set.md) — 2024-07-29
- [AVL-5 Demucs htdemucs vocal attenuation](docs/s1/demucs-htdemucs-vocal-attenuation.md) — 2024-07-30
- [AVL-6 UVR/MDX-Net vocal isolation](docs/s1/uvr-mdx-vocal-isolation.md) — 2024-07-31
- [AVL-7 separation orchestration + A/B exports](docs/s1/separation-orchestration-ab.md) — 2024-08-01
- [AVL-8 separation failure-mode library](docs/s1/separation-failure-mode-library.md) — 2024-08-05

## Sprint 2 (in progress — local)

- [AVL-9 centre-channel EQ gate recombine](docs/s2/centre-channel-eq-gate-recombine.md) — 2024-08-26
- [AVL-10 bed damage vs residual French](docs/s2/bed-damage-vs-residual-french.md) — 2024-08-28 (Emmanuel)
- [AVL-11 separation iteration log](docs/s2/separation-iteration-log.md) — 2024-09-01 (Daphne)
- [AVL-12 U1 decision alternate-track](docs/s2/u1-decision-alternate-track.md) — 2024-09-03 (Olivier)
- [AVL-13 Separation pack evidence gate](docs/s2/separation-pack-evidence-gate.md) — 2024-09-05 (Daphne)

## Sprint 3 (complete — local)

- [AVL-14 S1-S2 separation bug triage](docs/s3/s1-s2-separation-bug-triage.md) — 2024-09-23 (Emil)
- [AVL-15 primary ASR/diarize (free local substitute)](docs/s3/gpt4o-transcribe-diarize-primary-pass.md) — 2024-09-24 (Emil)
- [AVL-16 Whisper large-v3 clip comparison](docs/s3/whisper-large-v3-comparison.md) — 2024-09-26 (Emil)
- [AVL-17 Québécois ASR error taxonomy](docs/s3/quebecois-asr-error-taxonomy.md) — 2024-09-30 (Marie-Philippe)
- [AVL-18 ASR/SRT parse drift review exports](docs/s3/asr-srt-parse-drift-exports.md) — 2024-10-02 (Emil)

## Sprint 4 (complete — local)

- [AVL-19 corpus iteration plan v1–v4](docs/s4/corpus-iteration-plan.md) — 2024-10-03 (Marie-Philippe)
- [AVL-20 S3 ASR bug triage](docs/s4/s3-asr-bug-triage.md) — 2024-10-21 (Emil)
- [AVL-21 transcript iteration 2 language](docs/s4/transcript-iteration-2-language.md) — 2024-10-22 (Marie-Philippe)
- [AVL-22 transcript iteration 3 speakers](docs/s4/transcript-iteration-3-speakers.md) — 2024-10-23 (Marie-Philippe)
- [AVL-23 transcript iteration 4 timing](docs/s4/transcript-iteration-4-timing.md) — 2024-10-24 (Emmanuel)
- [AVL-24 French SRT v1 and v2](docs/s4/french-srt-v1-v2.md) — 2024-10-25 (Emil)
- [AVL-25 speaker table 270 / 10 speakers](docs/s4/speaker-table-270.md) — 2024-10-28 (Marie-Philippe)
- [AVL-26 Corpus pack evidence gate + TTS lock](docs/s4/corpus-pack-evidence-gate.md) — 2024-10-30 (Olivier)

## Sprint 5 (complete — local)

- [AVL-27 S4 corpus bug triage](docs/s5/s4-corpus-bug-triage.md) — 2024-11-18 (Emil)
- [AVL-28 English script + EN SRT 269](docs/s5/english-script-srt-269.md) — 2024-11-19 (Marie-Philippe)
- [AVL-29 Linguistic Reviewer EN sign-off](docs/s5/linguistic-reviewer-en-signoff.md) — 2024-11-20 (Marie-Philippe)
- [AVL-30 speaker-to-voice mapping](docs/s5/speaker-voice-mapping.md) — 2024-11-21 (Emil)
- [AVL-31 TTS clips + 264 lineage](docs/s5/tts-clips-lineage-264.md) — 2024-11-22 (Emil)
- [AVL-32 initial timing overflow](docs/s5/timing-overflow-initial.md) — 2024-11-25 (Emil)

## Sprint 6 (complete — local)

- [AVL-33 S5 TTS bug triage](docs/s6/s5-tts-bug-triage.md) — 2024-12-09 (Emil)
- [AVL-34 adaptive rate 1.0–1.25](docs/s6/adaptive-rate-algorithm.md) — 2024-12-10 (Emil)
- [AVL-35 listening grid 1.35x / rate cap](docs/s6/listening-grid-1-35.md) — 2024-12-11 (Emil)
- [AVL-36 overflow fallback tests](docs/s6/overflow-fallback-tests.md) — 2024-12-12 (Marie-Philippe)
- [AVL-37 block rate log 13 overflow](docs/s6/block-rate-log-13-overflow.md) — 2024-12-13 (Emil)
- [AVL-38 Timing pack evidence gate + U3](docs/s6/timing-pack-evidence-gate.md) — 2024-12-16 (Daphne)

## Sprint 7 (complete — local)

- [AVL-39 S6 timing bug triage](docs/s7/s6-timing-bug-triage.md) — 2025-01-13 (Emil)
- [AVL-40 EN alternate track assembly](docs/s7/alternate-track-assembly.md) — 2025-01-14 (Emmanuel)
- [AVL-41 system-only QC](docs/s7/system-qc-assembly.md) — 2025-01-15 (Emilie)
- [AVL-42 Advancements 1–3 knowledge freeze](docs/s7/advancements-1-3-knowledge-freeze.md) — 2025-01-16 (Olivier)
- [AVL-43 uncertainty board period status](docs/s7/uncertainty-board-period-status.md) — 2025-01-17 (Olivier)
- [AVL-44 assembly lineage QC archive](docs/s7/assembly-lineage-qc-archive.md) — 2025-01-20 (Emmanuel)

## Sprint 8 (complete — local)

- [AVL-45 S7 assembly bug triage](docs/s8/s7-assembly-bug-triage.md) — 2025-02-10 (Emmanuel)
- [AVL-46 project documentation checklist](docs/s8/project-documentation-checklist.md) — 2025-02-11 (Daphne)
- [AVL-47 Assumptions Register sweep](docs/s8/assumptions-register-sweep.md) — 2025-02-12 (Marie-Philippe)
- [AVL-48 Gitea commit / artifact index](docs/s8/gitea-commit-artifact-index.md) — 2025-02-13 (Daphne)
- [AVL-49 required artifacts path confirmation](docs/s8/required-artifacts-path-confirmation.md) — 2025-02-14 (Emmanuel)
- [AVL-50 Track A package acceptance](docs/s8/track-a-package-acceptance.md) — 2025-02-17 (Olivier)

## Sprint 9 (complete — local)

- [AVL-51 S8 evidence bug triage](docs/s9/s8-evidence-bug-triage.md) — 2025-03-10 (Daphne)
- [AVL-52 U1 higher-quality test masters](docs/s9/u1-higher-quality-test-masters.md) — 2025-03-11 (Olivier)
- [AVL-53 stereo/stems vs mono baseline](docs/s9/stereo-stems-vs-mono-baseline.md) — 2025-03-12 (Emil)
- [AVL-54 best prior + dialogue-conditioned re-run](docs/s9/best-prior-dialogue-conditioned-rerun.md) — 2025-03-13 (Emil)
- [AVL-55 U1 continuity status update](docs/s9/u1-continuity-status-update.md) — 2025-03-14 (Olivier)

## Sprint 10 (complete — local)

- [AVL-56 S9 U1 continuity bug triage](docs/s10/s9-u1-continuity-bug-triage.md) — 2025-04-07 (Emil)
- [AVL-57 speaker embeddings + dialect prompts](docs/s10/speaker-embeddings-dialect-prompts.md) — 2025-04-08 (Marie-Philippe)
- [AVL-58 length-constrained translation from window budgets](docs/s10/length-constrained-translation-window-budgets.md) — 2025-04-09 (Marie-Philippe)
- [AVL-59 duration-aware TTS on 13-overflow class](docs/s10/duration-aware-tts-13-overflow-class.md) — 2025-04-10 (Emil)
- [AVL-60 rate cap 1.0×–1.25× reconfirm + U2/U3 notes](docs/s10/rate-cap-1-25-reconfirm.md) — 2025-04-11 (Olivier)
- [AVL-61 U2/U3 continuity report vs S4/S6](docs/s10/u2-u3-continuity-report.md) — 2025-04-14 (Marie-Philippe)

## Close-out (complete — local)

- [AVL-62 remaining open bugs before freeze](docs/closeout/remaining-open-bugs-triage.md) — 2025-05-05 (Emilie)
- [AVL-63 final documentation checklist sign-off](docs/closeout/final-documentation-checklist-signoff.md) — 2025-05-06 (Daphne)
- [AVL-64 FY pipeline Gitea tag release](docs/closeout/fy-pipeline-gitea-release.md) — 2025-05-07 (Emil)
- [AVL-65 Assumptions Register A-xx final](docs/closeout/assumptions-register-status-sheet-final.md) — 2025-05-08 (Daphne)
- [AVL-66 final uncertainty board freeze](docs/closeout/uncertainty-board-final-freeze.md) — 2025-05-09 (Olivier)
- [AVL-67 FY package acceptance GATE G6](docs/closeout/fy-package-acceptance-g6.md) — 2025-06-30 (Olivier)
