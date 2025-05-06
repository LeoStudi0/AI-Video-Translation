# Close-out — Final documentation checklist sign-off

**YouTrack:** AVL-63
**Sprint:** Close-out (5 May – 30 Jun 2025)
**Date recorded:** 2025-05-06
**Owner / Compliance:** Daphne Messier (`daphne-leo-studio`)
**Status:** **Complete** — Daphne signs checklist complete
**Machine snapshot:** `corpus/evidence/project_docs_checklist_2025-05-06.json`
**Latest pointer:** `corpus/evidence/project_docs_checklist_latest.json`
**Close-out twin:** `corpus/closeout/final_docs_checklist_signoff_2025-05-06.json`
**Verify:** `python scripts/check_final_docs_checklist_signoff.py`
**Prior index (immutable):** `docs/s8/project-documentation-checklist.md` (AVL-46 / 2025-02-11)

## Purpose

Complete the final **Present / Missing / Location** pass for all required evidence paths after S10 exit and AVL-62 freeze bug disposition. Daphné signs the checklist **complete**.

## Decision

| Field | Value |
|-------|--------|
| **Checklist complete?** | **Yes** — 91/91 Present |
| **Missing required paths** | **0** |
| **Signed by** | Daphne Messier |
| **Sign-off date** | 2025-05-06 |

## 1. Repo / project records

| ID | Item | Status | Location |
|----|------|--------|----------|
| REPO-01 | README | Present | `README.md` |
| REPO-02 | Experiment log | Present | `docs/experiment-log.md` |
| REPO-03 | Sprint calendar | Present | `docs/sprint-calendar.md` |
| REPO-04 | Corpus manifest | Present | `corpus/manifest.json` |
| REPO-05 | U1–U3 uncertainty statements | Present | `docs/s0/u1-u3-uncertainty-statements.md` |
| REPO-06 | Uncertainty board (S7) | Present | `docs/s7/uncertainty-board-period-status.md` |
| REPO-07 | Advancements 1–3 freeze | Present | `docs/s7/advancements-1-3-knowledge-freeze.md` |
| REPO-08 | TTS rule lock | Present | `corpus/TTS_RULE_LOCK.md` |
| REPO-09 | Assembly lineage QC package | Present | `corpus/assembly/assembly_lineage_qc_package_2025-01-20.json` |
| REPO-10 | Evidence readiness gate script | Present | `scripts/check_evidence_ready.py` |
| REPO-11 | .env.example (no secrets) | Present | `.env.example` |
| REPO-12 | Gitea remote recorded in README/experiment log | Present | `docs/experiment-log.md (Repo: gitea…/leo-studio/ai-video)` |
| REPO-13 | Assumptions Register sweep (AVL-47) | Present | `docs/s8/assumptions-register-sweep.md` |
| REPO-14 | Gitea commit/artifact index (AVL-48) | Present | `docs/s8/gitea-commit-artifact-index.md` |
| REPO-15 | Required artifacts path confirmation (AVL-49) | Present | `docs/s8/required-artifacts-path-confirmation.md` |
| REPO-16 | Track A package acceptance (AVL-50) | Present | `docs/s8/track-a-package-acceptance.md` |
| REPO-17 | Track A evidence pack JSON | Present | `corpus/evidence/track_a_evidence_pack_latest.json` |
| REPO-18 | U1 continuity readiness gate | Present | `scripts/check_u1_continuity_ready.py` |
| REPO-19 | U1 continuity status update (AVL-55) | Present | `docs/s9/u1-continuity-status-update.md` |
| REPO-20 | U1 continuity status gate | Present | `scripts/check_u1_continuity_status.py` |
| REPO-21 | U1 status update JSON | Present | `corpus/u1_continuity/u1_status_update_latest.json` |
| REPO-22 | U1 test masters registry | Present | `corpus/u1_continuity/u1_test_masters_latest.json` |
| REPO-23 | Stereo/stems vs mono metrics | Present | `corpus/u1_continuity/u1_stereo_stems_vs_mono_latest.json` |
| REPO-24 | Best prior / dlg-cond rerun metrics | Present | `corpus/u1_continuity/u1_best_prior_dlg_cond_rerun_latest.json` |
| REPO-25 | S10 U2/U3 continuity readiness gate | Present | `scripts/check_u2_u3_continuity_ready.py` |
| REPO-26 | S9 U1 continuity bug triage (AVL-56) | Present | `docs/s10/s9-u1-continuity-bug-triage.md` |
| REPO-27 | U2/U3 continuity report (AVL-61) | Present | `docs/s10/u2-u3-continuity-report.md` |
| REPO-28 | U2/U3 continuity status gate | Present | `scripts/check_u2_u3_continuity_status.py` |
| REPO-29 | U2/U3 continuity report JSON | Present | `corpus/u2_continuity/u2_u3_continuity_report_latest.json` |
| REPO-30 | Close-out freeze bug triage (AVL-62) | Present | `docs/closeout/remaining-open-bugs-triage.md` |
| REPO-31 | Freeze readiness gate | Present | `scripts/check_freeze_ready.py` |
| REPO-32 | Freeze bug disposition JSON | Present | `corpus/closeout/freeze_bug_disposition_latest.json` |

---

## 2. Transcripts / SRT

| ID | Item | Status | Location |
|----|------|--------|----------|
| TX-01 | v1 raw ASR segments | Present | `corpus/v1_raw_asr/segments.json` |
| TX-02 | v2 language correction segments | Present | `corpus/v2_language_correction/segments.json` |
| TX-03 | v3 speaker/split segments | Present | `corpus/v3_speaker_split_correction/segments.json` |
| TX-04 | v4 timing/boundary segments | Present | `corpus/v4_timing_boundary_correction/segments.json` |
| TX-05 | v4 timing windows | Present | `corpus/v4_timing_boundary_correction/timing_windows.json` |
| TX-06 | FR SRT v1 | Present | `corpus/srt/fr_v1_2024-10-25.srt` |
| TX-07 | FR SRT v2 (selected) | Present | `corpus/srt/fr_v2_2024-10-25.srt` |
| TX-08 | EN SRT v1 | Present | `corpus/srt/en_v1_2024-11-19.srt` |
| TX-09 | SRT index | Present | `corpus/srt/index.json` |
| TX-10 | EN script v1 | Present | `corpus/en/en_script_v1_2024-11-19.json` |
| TX-11 | EN SRT 269 archive | Present | `corpus/en/en_srt_269_2024-11-19.json` |
| TX-12 | Linguistic EN sign-off | Present | `corpus/en/linguistic_signoff_2024-11-20.json` |
| TX-13 | Corpus pack evidence gate | Present | `docs/s4/corpus-pack-evidence-gate.md` |
| TX-14 | Corpus pack index JSON | Present | `docs/s4/corpus-pack-index.json` |
| TX-15 | Québécois ASR error taxonomy | Present | `docs/s3/quebecois-asr-error-taxonomy.md` |

---

## 3. Speaker table

| ID | Item | Status | Location |
|----|------|--------|----------|
| SPK-01 | Speaker table 270 | Present | `corpus/speaker_table/speaker_table_270_2024-10-28.json` |
| SPK-02 | Speaker table latest pointer | Present | `corpus/speaker_table/speaker_table_270_latest.json` |
| SPK-03 | Speaker correction notes | Present | `corpus/speaker_table/correction_notes.json` |
| SPK-04 | Speaker voice map | Present | `corpus/tts/speaker_voice_map_2024-11-21.json` |
| SPK-05 | Voice lookup | Present | `corpus/tts/voice_lookup_2024-11-21.json` |
| SPK-06 | Voice profiles | Present | `corpus/tts/voice_profiles_2024-11-21.json` |
| SPK-07 | Speaker voice mapping doc | Present | `docs/s5/speaker-voice-mapping.md` |

---

## 4. Rate / overflow log

| ID | Item | Status | Location |
|----|------|--------|----------|
| RATE-01 | Adaptive rates plan | Present | `corpus/tts/adaptive_rates_latest.json` |
| RATE-02 | Rate cap lock (1.25x) | Present | `corpus/tts/rate_cap_lock_latest.json` |
| RATE-03 | Listening grid 1.35 | Present | `corpus/tts/listening_grid_1_35_latest.json` |
| RATE-04 | Block rate log 264 (251/13) | Present | `corpus/tts/block_rate_log_264_latest.json` |
| RATE-05 | Accepted overflow 13 | Present | `corpus/tts/accepted_overflow_13_latest.json` |
| RATE-06 | Initial overflow set | Present | `corpus/tts/initial_overflow_set_latest.json` |
| RATE-07 | Timing overflow report | Present | `corpus/tts/timing_overflow_report_latest.json` |
| RATE-08 | Overflow fallback tests | Present | `corpus/tts/overflow_fallback_tests_latest.json` |
| RATE-09 | Timing compression rule | Present | `corpus/tts/TIMING_COMPRESSION_RULE.md` |
| RATE-10 | Timing pack evidence gate | Present | `docs/s6/timing-pack-evidence-gate.md` |
| RATE-11 | Timing pack index JSON | Present | `docs/s6/timing-pack-index.json` |
| RATE-12 | TTS clips lineage 264 | Present | `corpus/tts/clips_lineage_264_latest.json` |
| RATE-13 | Block rate log CSV (if present) | Present | `corpus/tts/block_rate_log_264_2024-12-13.csv` |

---

## 5. Separation samples

| ID | Item | Status | Location |
|----|------|--------|----------|
| SEP-01 | Source proxy video | Present | `assets/source/proxy_fr_youtube_short_story.mp4` (local/vault (often gitignored)) |
| SEP-02 | Clip set C1–C4 | Present | `assets/s1/clips` (local/vault (often gitignored)) |
| SEP-03 | Demucs htdemucs stems | Present | `assets/s1/demucs/htdemucs` (local/vault (often gitignored)) |
| SEP-04 | UVR/MDX stems | Present | `assets/s1/uvr_mdx` (local/vault (often gitignored)) |
| SEP-05 | S1 A/B review exports | Present | `assets/s1/ab_exports` (local/vault (often gitignored)) |
| SEP-06 | Orchestration manifest | Present | `assets/s1/orchestration_manifest.json` |
| SEP-07 | S2 recon exports | Present | `assets/s2/recon` (local/vault (often gitignored)) |
| SEP-08 | S2 recon manifest | Present | `assets/s2/recon_manifest.json` |
| SEP-09 | AVL-10 A/B + spectra | Present | `assets/s2/avl10_ab` (local/vault (often gitignored)) |
| SEP-10 | AVL-10 metrics | Present | `assets/s2/avl10_metrics.json` |
| SEP-11 | Separation pack evidence gate | Present | `docs/s2/separation-pack-evidence-gate.md` |
| SEP-12 | Separation pack index JSON | Present | `docs/s2/separation-pack-index.json` |
| SEP-13 | Failure-mode library | Present | `docs/s1/separation-failure-mode-library.md` |
| SEP-14 | U1 alternate-track decision | Present | `docs/s2/u1-decision-alternate-track.md` |
| SEP-15 | Alternate-track deliverable MP4 | Present | `assets/s7/assembly/alternate_track_2025-01-14/proxy_en_alternate_over_fr_2025-01-14.mp4` (local/vault (often gitignored)) |

---

## 6. Rejected-tool register

| ID | Item | Ticket | Status | Location |
|----|------|--------|--------|----------|
| REJ-01 | OTS overlay (ElevenLabs/HeyGen/Synthesia-class) | AVL-2 | Present | `docs/s0/ots-overlay-dual-language-failure.md` |
| REJ-02 | Demucs htdemucs no_vocals as bed | AVL-5 | Present | `docs/s1/demucs-htdemucs-vocal-attenuation.md` |
| REJ-03 | UVR-MDX-NET-Inst_HQ_3 Instrumental | AVL-6 | Present | `docs/s1/uvr-mdx-vocal-isolation.md` |
| REJ-04 | Kim_Vocal_2 Instrumental | AVL-6 | Present | `docs/s1/uvr-mdx-vocal-isolation.md` |
| REJ-05 | FFmpeg centre-sub side-only | AVL-9 | Present | `docs/s2/centre-channel-eq-gate-recombine.md` |
| REJ-06 | FFmpeg recombined EQ / gate / EQ+gate | AVL-9 | Present | `docs/s2/centre-channel-eq-gate-recombine.md` |
| REJ-07 | Global fixed-rate TTS timing | AVL-32 | Present | `docs/s5/timing-overflow-initial.md` |
| REJ-08 | Rejected-config IDs in iteration log JSON | AVL-11 | Present | `docs/s2/separation-iteration-log.json` |
| REJ-09 | Separation pack rejected-tool register section | AVL-13 | Present | `docs/s2/separation-pack-evidence-gate.md` |

---

## Section summary

| Section | Present | Missing | Total |
|---------|---------|---------|-------|
| Repo / project records | 32 | 0 | 32 |
| Transcripts / SRT | 15 | 0 | 15 |
| Speaker table | 7 | 0 | 7 |
| Rate / overflow log | 13 | 0 | 13 |
| Separation samples | 15 | 0 | 15 |
| Rejected-tool register | 9 | 0 | 9 |
| **All** | **91** | **0** | **91** |

## Acceptance

| Role | Name | Decision | Date |
|------|------|----------|------|
| Compliance / records | Daphne Messier | **Complete** — checklist signed; 91/91 Present | 2025-05-06 |

YouTrack: Comment `Completed: final documentation checklist sign-off 91/91 Present — docs/closeout/final-documentation-checklist-signoff.md` then Done.

## Record location

| Artifact | Path |
|----------|------|
| This sign-off | `docs/closeout/final-documentation-checklist-signoff.md` |
| Machine JSON | `corpus/evidence/project_docs_checklist_2025-05-06.json` |
| Latest pointer | `corpus/evidence/project_docs_checklist_latest.json` |
| Close-out twin | `corpus/closeout/final_docs_checklist_signoff_2025-05-06.json` |
| Scanner | `scripts/build_project_docs_checklist.py` |
| S8 prior (immutable) | `docs/s8/project-documentation-checklist.md` |
