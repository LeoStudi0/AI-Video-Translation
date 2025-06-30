# S8 — Gitea commits & experiment artifact path index

**YouTrack:** AVL-48  
**Sprint:** S8 - Evidence Pack (10–21 Feb 2025)  
**Date recorded:** 2025-02-13  
**Owner:** Daphne Messier (`daphne-leo-studio`) — compliance / records  
**Status:** Complete — commits, script tips, and vault paths indexed for traceability  
**Machine index:** `corpus/evidence/gitea_commit_artifact_index_2025-02-13.json`  
**Rebuild:** `python scripts/index_gitea_commits_artifacts.py`

## Purpose

Index relevant **Gitea commits**, **script tip versions**, and **vault / artifact paths** so evidence is traceable from **Sprint / Test IDs** → YouTrack → commit → stored files.

## Repository

| Field | Value |
|-------|--------|
| Gitea | https://gitea.personalsoftware.space/leo-studio/ai-video |
| Clone | `https://gitea.personalsoftware.space/leo-studio/ai-video.git` |
| HEAD at index | `40db523` (AVL-47) — this AVL-48 index is pending operator commit |
| Commit URL pattern | `…/leo-studio/ai-video/commit/<full-sha>` |

Large media may be **gitignored**; paths below are evidence locations on the workstation / vault.

---

## 1. Test ID → tickets → commits (traceability)

| Test ID | Sprint focus | Tickets | Example commit (short) |
|---------|--------------|---------|-------------------------|
| TS-01 | U1 / S0 OTS overlay | AVL-2 | `19efbf2` |
| TS-02 | U1 / S1 Demucs/UVR | AVL-4…AVL-8 | `f47bced` … `f36a97c` |
| TS-03 | U1 / S2 reconstruct + gate | AVL-9…AVL-13 | `08f8742` … `ffba1e9` |
| TS-04 | U2 / S3 primary ASR | AVL-15, AVL-16, AVL-18 | `190d75f`, `869e238`, `8fbe41c` |
| TS-05 | U2 / S3 taxonomy | AVL-17 | `545ae73` |
| TS-06 | U2 / S4 corpus + FR SRT | AVL-19, AVL-21…AVL-24, AVL-26 | `e51ffe4` … `ed22912` |
| TS-07 | U2 / S4 speaker table | AVL-25, AVL-26 | `7217d1c`, `ed22912` |
| TS-08a | U3 / S5 linguistic EN | AVL-28, AVL-29 | `5b98b4b`, `b056bb6` |
| TS-08 | U3 / S5 TTS lineage | AVL-30, AVL-31 | `3c32bf7`, `12b4abc` |
| TS-09 / TS-10 | U3 / S5 overflow + global rate reject | AVL-32 | `d8ae8b1` |
| TS-11 | U3 / S6 adaptive rate + cap | AVL-34, AVL-35, AVL-38 | `5ca10fc`, `53bf561`, `ca7d550` |
| TS-12 / TS-13 | U3 / S6 no truncation + 13 overflow | AVL-36, AVL-37, AVL-38 | `9d37440`, `f92768f`, `ca7d550` |
| TS-14 | System / S7 alternate track | AVL-40, AVL-44 | `515fbc7`, `ce7723e` |
| TS-15 | System / S7 QC | AVL-41 | `ea5e753` |
| TS-16 | S8 evidence audit | AVL-46, AVL-47, AVL-48 | `aa8bd2f`, `40db523`, *(this index)* |
| TS-17 / TS-18 | S9 / S10 continuity | — | Not started (hypotheses on uncertainty board) |

Full reverse map: `test_id_to_tickets` in the machine JSON.

---

## 2. Commit index by YouTrack (selected key artifacts)

**Date columns:** **Card / timesheet date** = spent day in `docs/closeout/AI-Video-Report.csv` (same as `docs/sprint-calendar.md`). **Git author date** = commit timestamp as recorded in git (may differ).

| Ticket | Card / timesheet date | Git author date | Author | Short SHA | Primary stored paths |
|--------|----------------------|-----------------|--------|-----------|----------------------|
| AVL-2 | 2024-07-05 | 2024-07-03 | Emil | `19efbf2` | `docs/s0/ots-overlay-dual-language-failure.md` |
| AVL-3 | 2024-07-08 | 2024-07-07 | Emil (commit) / Olivier (timesheet) | `8cc2101` | `docs/s0/u1-u3-uncertainty-statements.md` |
| AVL-4 | 2024-07-29 | 2024-08-29 | Emil | `f47bced` | `assets/s1/clips/` |
| AVL-5 | 2024-07-30 | 2024-07-30 | Emil | `6c739be` | `assets/s1/demucs/htdemucs/` |
| AVL-6 | 2024-07-31 | 2024-07-31 | Emil | `e378528` | `assets/s1/uvr_mdx/` |
| AVL-7 | 2024-08-01 | 2024-08-01 | Emil | `eb56b17` | `scripts/separation_orchestrate.py` |
| AVL-8 | 2024-08-05 | 2024-08-05 | Emil | `f36a97c` | `docs/s1/separation-failure-mode-library.md` |
| AVL-9 | 2024-08-26 | 2024-08-26 | Emil | `08f8742` | `assets/s2/recon/` |
| AVL-10 | 2024-08-28 | 2024-08-28 | Emmanuel | `2710aa7` | `assets/s2/avl10_ab/` |
| AVL-11 | 2024-09-01 | 2024-09-01 | Daphne | `f17a86f` | `docs/s2/separation-iteration-log.md` |
| AVL-12 | 2024-09-03 | 2024-09-03 | Olivier | `fc26f9b` | `docs/s2/u1-decision-alternate-track.md` |
| AVL-13 | 2024-09-05 | 2024-09-05 | Daphne | `ffba1e9` | `docs/s2/separation-pack-evidence-gate.md` |
| AVL-14 | 2024-09-23† | — | Emil (docs) | — | `docs/s3/s1-s2-separation-bug-triage.md` |
| AVL-15 | 2024-09-24 | 2024-09-24 | Emil | `190d75f` | `corpus/v1_raw_asr/` |
| AVL-17 | 2024-09-30 | 2024-09-30 | Marie-Philippe | `545ae73` | `docs/s3/quebecois-asr-error-taxonomy.md` |
| AVL-23 | 2024-10-24 | 2024-10-24 | Emmanuel | `c374a8b` | `corpus/v4_timing_boundary_correction/timing_windows.json` |
| AVL-26 | 2024-10-30 | 2024-10-30 | Olivier | `ed22912` | `docs/s4/corpus-pack-evidence-gate.md` |
| AVL-29 | 2024-11-20 | 2024-11-20 | Marie-Philippe | `b056bb6` | `corpus/en/linguistic_signoff_2024-11-20.json` |
| AVL-31 | 2024-11-22 | 2024-11-22 | Emil | `12b4abc` | `corpus/tts/clips_lineage_264_2024-11-22.json` |
| AVL-34 | 2024-12-10 | 2024-12-10 | Emil | `5ca10fc` | `scripts/adaptive_rate.py` |
| AVL-37 | 2024-12-13 | 2024-12-13 | Emil | `f92768f` | `corpus/tts/block_rate_log_264_latest.json` |
| AVL-38 | 2024-12-16 | 2024-12-16 | Daphne | `ca7d550` | `docs/s6/timing-pack-evidence-gate.md` |
| AVL-40 | 2025-01-14 | 2025-01-14 | Emmanuel | `515fbc7` | `assets/s7/assembly/alternate_track_2025-01-14/` |
| AVL-41 | 2025-01-15 | 2025-01-15 | Emilie | `ea5e753` | `corpus/assembly/system_qc_2025-01-15.json` |
| AVL-44 | 2025-01-20 | 2025-01-20 | Emmanuel | `ce7723e` | `corpus/assembly/assembly_lineage_qc_package_2025-01-20.json` |
| AVL-46 | 2025-02-11 | 2025-02-11 | Daphne | `aa8bd2f` | `docs/s8/project-documentation-checklist.md` |
| AVL-47 | 2025-02-12 | 2025-02-12 | Marie-Philippe | `40db523` | `docs/s8/assumptions-register-sweep.md` |
| AVL-48 | 2025-02-13 | 2025-02-13 | Daphne | *pending commit* | this document + machine JSON |

†**AVL-14:** no spent-time row in `AI-Video-Report.csv`; card date is S3 sprint-start planning date only.  
\*AVL-4 git author date (2024-08-29) differs from timesheet/card date (2024-07-29); both retained — do not rewrite git history.

**Complete AVL-2…AVL-47 SHA list:** see `entries[]` in the machine JSON (46 commits found; AVL-48 pending). Machine JSON `commit.date` fields remain **git author dates** (immutable S8 freeze); use this table for timesheet-aligned card dates.

**Note:** AVL-1 has no discrete `AVL-1` subject commit in this clone log at index time.

---

## 3. Script tip versions (last commit touching file)

| Script | Tip SHA | Tip date | Tip subject (abbrev.) |
|--------|---------|----------|------------------------|
| `scripts/adaptive_rate.py` | `c9b2dae` | 2025-01-13 | AVL-39 timing triage |
| `scripts/build_block_rate_log.py` | `c9b2dae` | 2025-01-13 | AVL-39 timing triage |
| `scripts/assemble_alternate_track.py` | `952b2e7` | 2025-02-10 | AVL-45 assembly triage |
| `scripts/system_qc_assembly.py` | `ea5e753` | 2025-01-15 | AVL-41 system QC |
| `scripts/check_evidence_ready.py` | `952b2e7` | 2025-02-10 | AVL-45 |
| `scripts/build_project_docs_checklist.py` | `aa8bd2f` | 2025-02-11 | AVL-46 |
| `scripts/index_gitea_commits_artifacts.py` | *pending* | 2025-02-13 | AVL-48 |

Exact tip SHA/date/URL for each keyed script: `script_tips[]` in the machine JSON (re-run scanner after commit to refresh).

---

## 4. Vault / experiment artifact roots

| Role | Path | Present on scan host |
|------|------|----------------------|
| Source proxy | `assets/source/proxy_fr_youtube_short_story.mp4` | Yes |
| Separation clips | `assets/s1/clips/` | Yes |
| Demucs / UVR stems | `assets/s1/demucs/…`, `assets/s1/uvr_mdx/` | Yes |
| S2 recon / A/B | `assets/s2/recon/`, `assets/s2/avl10_ab/` | Yes |
| TTS clips | `assets/s5/tts/clips_v1_2024-11-22/` | Yes |
| Alternate-track package | `assets/s7/assembly/alternate_track_2025-01-14/` | Yes |
| Corpus + evidence indexes | `corpus/`, `corpus/evidence/` | Yes |
| Docs trail | `docs/` | Yes |

---

## 5. How to use this index

1. Start from **Test Plan** ID (e.g. TS-11) or **Sprint** card (e.g. AVL-34).  
2. Open machine JSON → `test_id_to_tickets` or `entries[ticket]`.  
3. Follow `commit.url` on Gitea for the code/docs change.  
4. Open listed `artifacts[].path` in repo or vault (media may be local-only).  
5. Cross-check experiment log: `docs/experiment-log.md`.

```bash
python scripts/index_gitea_commits_artifacts.py
```

---

## Acceptance

| Role | Name | Decision | Date |
|------|------|----------|------|
| Compliance / records | Daphne Messier | **Complete** — Gitea/commit/artifact index recorded | 2025-02-13 |

YouTrack: Comment `Indexed: Gitea commits + artifact paths — docs/s8/gitea-commit-artifact-index.md` then Done.

## Record location

| Artifact | Path |
|----------|------|
| This index | `docs/s8/gitea-commit-artifact-index.md` |
| Machine JSON | `corpus/evidence/gitea_commit_artifact_index_2025-02-13.json` |
| Latest pointer | `corpus/evidence/gitea_commit_artifact_index_latest.json` |
| Scanner | `scripts/index_gitea_commits_artifacts.py` |
