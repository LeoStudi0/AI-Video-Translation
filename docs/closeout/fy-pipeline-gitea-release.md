# Close-out — Gitea FY pipeline tag release

**YouTrack:** AVL-64
**Sprint:** Close-out (5 May – 30 Jun 2025)
**Date recorded:** 2025-05-07
**Owner:** Emil Karachun (`emil-leo-studio`)
**Status:** Complete — tag `fy2024-2025-pipeline-v1.0` recorded in evidence index
**Machine snapshot:** `corpus/closeout/fy_pipeline_release_2025-05-07.json`
**Latest pointer:** `corpus/closeout/fy_pipeline_release_latest.json`
**Verify:** `python scripts/check_fy_pipeline_release.py`

## Purpose

Tag/release the **pipeline scripts and configs** used during the project span (1 Jul 2024 – 30 Jun 2025) in `leo-studio/ai-video`. Record the **tag name** in the evidence index.

## Release tag

| Field | Value |
|-------|--------|
| **Tag name** | `fy2024-2025-pipeline-v1.0` |
| **Annotated** | Yes |
| **Target SHA** | `4eb6f517c16c2b2be20e2c5a957af11608837f8b` (`4eb6f51`) |
| **HEAD subject at tag** | AVL-63 Final documentation checklist sign-off. |
| **Gitea tag URL** | https://gitea.personalsoftware.space/leo-studio/ai-video/releases/tag/fy2024-2025-pipeline-v1.0 |
| **Repo** | https://gitea.personalsoftware.space/leo-studio/ai-video |
| **Project span** | 1 Jul 2024 – 30 Jun 2025 |

### Create / verify (local)

```bash
python scripts/create_fy_pipeline_release_tag.py   # idempotent; creates fy2024-2025-pipeline-v1.0 if missing
git show fy2024-2025-pipeline-v1.0
git push origin fy2024-2025-pipeline-v1.0   # after AVL-64 docs commit, when ready
```

### Evidence index record

Living pointer `corpus/evidence/gitea_commit_artifact_index_latest.json` includes:

```json
  "fy_pipeline_release": { "tag_name": "fy2024-2025-pipeline-v1.0", "ticket": "AVL-64" }
```

AVL-48 dated freeze `gitea_commit_artifact_index_2025-02-13.json` is **not** rewritten.

## Pipeline scripts inventory

**Count:** 55 present under `scripts/*.py`

| Path | Present |
|------|---------|
| `scripts/adaptive_rate.py` | True |
| `scripts/apply_length_constrained_translation.py` | True |
| `scripts/archive_assembly_lineage_qc.py` | True |
| `scripts/asr_srt_tools.py` | True |
| `scripts/assemble_alternate_track.py` | True |
| `scripts/build_block_rate_log.py` | True |
| `scripts/build_corpus_v2_language.py` | True |
| `scripts/build_corpus_v3_speakers.py` | True |
| `scripts/build_corpus_v4_timing.py` | True |
| `scripts/build_en_script_srt.py` | True |
| `scripts/build_fr_srt_v1_v2.py` | True |
| `scripts/build_project_docs_checklist.py` | True |
| `scripts/build_speaker_table_270.py` | True |
| `scripts/build_speaker_voice_map.py` | True |
| `scripts/check_adaptive_ready.py` | True |
| `scripts/check_asr_paths.py` | True |
| `scripts/check_assembly_package.py` | True |
| `scripts/check_assembly_ready.py` | True |
| `scripts/check_corpus_paths.py` | True |
| `scripts/check_evidence_ready.py` | True |
| `scripts/check_final_docs_checklist_signoff.py` | True |
| `scripts/check_freeze_ready.py` | True |
| `scripts/check_fy_pipeline_release.py` | True |
| `scripts/check_separation_paths.py` | True |
| `scripts/check_timing_pack.py` | True |
| `scripts/check_tts_gate.py` | True |
| `scripts/check_u1_continuity_ready.py` | True |
| `scripts/check_u1_continuity_status.py` | True |
| `scripts/check_u2_u3_continuity_ready.py` | True |
| `scripts/check_u2_u3_continuity_status.py` | True |
| `scripts/compare_u1_stereo_stems_vs_mono.py` | True |
| `scripts/confirm_required_artifacts.py` | True |
| `scripts/create_fy_pipeline_release_tag.py` | True |
| `scripts/env_loader.py` | True |
| `scripts/evidence_io.py` | True |
| `scripts/export_asr_review.py` | True |
| `scripts/generate_tts_clips.py` | True |
| `scripts/index_gitea_commits_artifacts.py` | True |
| `scripts/listening_grid_1_35.py` | True |
| `scripts/measure_timing_overflow.py` | True |
| `scripts/prepare_u1_continuity_masters.py` | True |
| `scripts/reconfirm_rate_cap_1_25.py` | True |
| `scripts/rerun_u1_best_prior_dlg_conditioned.py` | True |
| `scripts/resolve_voice.py` | True |
| `scripts/run_demucs_htdemucs.py` | True |
| `scripts/run_gpt4o_transcribe_diarize.py` | True |
| `scripts/run_s2_recon_ffmpeg.py` | True |
| `scripts/run_uvr_mdx.py` | True |
| `scripts/run_whisper_large_v3_comparison.py` | True |
| `scripts/run_whisper_local_primary.py` | True |
| `scripts/separation_orchestrate.py` | True |
| `scripts/system_qc_assembly.py` | True |
| `scripts/test_overflow_fallbacks.py` | True |
| `scripts/trial_duration_aware_tts_13_overflow.py` | True |
| `scripts/trial_u2_embeddings_dialect_prompts.py` | True |

## Pipeline configs inventory

| Path | Present |
|------|---------|
| `.env.example` | True |
| `requirements-asr.txt` | True |
| `requirements-separation.txt` | True |
| `corpus/manifest.json` | True |
| `corpus/TTS_RULE_LOCK.md` | True |
| `corpus/tts/TIMING_COMPRESSION_RULE.md` | True |
| `corpus/tts/speaker_voice_map_latest.json` | True |
| `corpus/tts/voice_lookup_latest.json` | True |
| `corpus/tts/rate_cap_lock_latest.json` | True |
| `corpus/tts/adaptive_rates_latest.json` | True |
| `corpus/tts/block_rate_log_264_latest.json` | True |
| `corpus/tts/accepted_overflow_13_latest.json` | True |

## Honesty

- Tag freezes the **proxy practice** pipeline trail through AVL-63 checklist exit.
- Does **not** claim Leo ~270-block / 10-speaker master automation.
- AVL-64 documentation commit may land **after** the tagged SHA; tag still names the FY script freeze.

## Acceptance

| Role | Name | Decision | Date |
|------|------|----------|------|
| AI Developer | Emil Karachun | **Record** tag `fy2024-2025-pipeline-v1.0` in evidence index | 2025-05-07 |

## Record location

| Artifact | Path |
|----------|------|
| This note | `docs/closeout/fy-pipeline-gitea-release.md` |
| Snapshot | `corpus/closeout/fy_pipeline_release_2025-05-07.json` |
| Evidence index (latest) | `corpus/evidence/gitea_commit_artifact_index_latest.json` |
| Tag creator | `scripts/create_fy_pipeline_release_tag.py` |
