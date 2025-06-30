# Experiment log — AI-Driven Video Translation & Dubbing Pipeline

Project key: **AVL**  
Repo: https://gitea.personalsoftware.space/leo-studio/ai-video  
Calendar: S0 = 1–12 Jul 2024; S1 = 29 Jul–9 Aug 2024; S2 = 26 Aug–6 Sep 2024; S3 = 23 Sep–4 Oct 2024; S4 = 21 Oct–1 Nov 2024; S5 = 18–29 Nov 2024; S6 = 9–20 Dec 2024; S7 = 13–24 Jan 2025; S8 = 10–21 Feb 2025; S9 = 10–21 Mar 2025; S10 = 7–18 Apr 2025; Close-out = 5 May–30 Jun 2025

| Date recorded | Sprint | Ticket | Summary | Result |
|---------------|--------|--------|---------|--------|
| 2024-07-01 | S0 | AVL-1 | Characterize source audio (proxy MP4) | Complete: ffprobe — AAC stereo 44.1 kHz ~60s; no stems. Not Leo mono 16 kHz master. |
| 2024-07-05 | S0 | AVL-2 | Document OTS overlay dual-language failure (proxy) | Complete: EN TTS overlaid on FR bed; both audible. Samples in assets/s0/ots/. |
| 2024-07-08 | S0 | AVL-3 | Draft U1-U3 uncertainty statements | Complete (timesheet: Olivier, 24h on 2024-07-08): U1 Open; U2/U3 Partial; character gen out of scope. Owner: Olivier. |
| 2024-07-29 | S1 | AVL-4 | Build representative separation clip set (proxy) | Complete: C1–C4 cut from 1 min proxy. WAV+MP4 in assets/s1/clips/. |
| 2024-07-30 | S1 | AVL-5 | Test Demucs v4 htdemucs vocal attenuation (proxy) | Complete: htdemucs on C1–C4. Speech attenuated in no_vocals (~2% RMS) but bed unusable. Samples in assets/s1/demucs/htdemucs/. |
| 2024-07-31 | S1 | AVL-6 | Test UVR/MDX-Net vocal isolation configs (proxy) | Complete: Inst_HQ_3 + Kim_Vocal_2 on C1–C4. Both rejected — bed destroyed or residual speech. Samples in assets/s1/uvr_mdx/. |
| 2024-08-01 | S1 | AVL-7 | Python/FFmpeg separation orchestration and A/B exports | Complete: scripts/separation_orchestrate.py — clip prep, -23 LUFS loudnorm, A/B exports in assets/s1/ab_exports/. |
| 2024-08-05 | S1 | AVL-8 | Log S1 separation failure-mode library | Complete: FM-RF/MP/ML/SX/EB/BL catalog; Demucs+UVR rejected settings; S2 reconstruction planning notes. |
| 2024-08-26 | S2 | AVL-9 | Test centre-channel subtraction EQ gating recombination | Complete: FFmpeg mid/side on C1–C4. Side≈0 (dual-mono); centre-sub empty; EQ/gate leave residual speech. assets/s2/recon/. |
| 2024-08-28 | S2 | AVL-10 | Compare bed damage vs residual French intelligibility | Complete: A/B + spectra; tradeoff documented — low residual only with empty bed. Owner: Emmanuel. assets/s2/avl10_ab/. |
| 2024-09-01 | S2 | AVL-11 | Consolidate structured separation iteration log | Complete: S1+S2 iteration index I01–I09 + rejected configs; Separation pack gate checklist. Owner: Daphne. |
| 2024-09-03 | S2 | AVL-12 | U1 decision record alternate-track delivery path | Accepted by Olivier: no acceptable auto dialogue removal without bed damage; lock EN alternate track; U1 remains Open. |
| 2024-09-05 | S2 | AVL-13 | Evidence Gate Separation pack index | Complete: exports E1–E10, rejected register R1–R6, decision paths indexed. Owner: Daphne. Gate Pass. |
| 2024-09-23 | S3 | AVL-14 | Triage and fix bugs from S1-S2 separation work | Complete (evidence): Windows A/B concat + FFmpeg discovery fixed; path check + requirements added; Bugs listed. Owner (docs): Emil. **Note:** no spent-time row in `AI-Video-Report.csv` (0h on 2024-09-23 for any ticket). |
| 2024-09-24 | S3 | AVL-15 | Primary ASR/diarize pass (free local substitute) | Complete on proxy: faster-whisper/small + MFCC diarize → 7 segments / SPEAKER_00. OpenAI gpt-4o-transcribe-diarize blocked (no paid key). Owner: Emil. |
| 2024-09-26 | S3 | AVL-16 | Whisper large-v3 comparison on C1–C4 | Complete: small vs large-v3 mean seq 0.82; C1 large-v3 title hallucination; WA-01–06 logged. Owner: Emil. |
| 2024-09-30 | S3 | AVL-17 | Build Québécois ASR error taxonomy | Complete: EC-JV/CE/RS/OV/SM/SP/TD (+HA/OR); unsafe-for-TTS rationale; proxy OBS-01–08. Owner: Marie-Philippe. |
| 2024-10-02 | S3 | AVL-18 | ASR/SRT parse drift and review export scripts | Complete: asr_srt_tools + export_asr_review CLI; CSV/XLSX drift demo (350 ms warn). Owner: Emil. |
| 2024-10-03 | S3 | AVL-19 | Define corpus iteration plan versions 1–4 | Complete: v1 raw ASR → v4 timing; `corpus/` tree + manifests for S4. Owner: Marie-Philippe. |
| 2024-10-21 | S4 | AVL-20 | Triage and fix bugs from S3 ASR work | Complete: CSV BOM, summary parse, inverted times, unique IDs, check_asr_paths; Bugs listed for YouTrack. Owner: Emil. |
| 2024-10-22 | S4 | AVL-21 | Transcript iteration 2 language correction | Complete: seeded v1; v2 FR SRT + corrections (Lucas, habituels, numerals, banquier). Owner: Marie-Philippe. |
| 2024-10-23 | S4 | AVL-22 | Transcript iteration 3 speaker reassignment/splits | Complete: v3 8 blocks; SPEAKER_00 Lucas + SPEAKER_01 bank; slots 02–09 reserved. Owner: Marie-Philippe. |
| 2024-10-24 | S4 | AVL-23 | Transcript iteration 4 boundary/timing correction | Complete: word-aligned v4; timing_windows.json (51940 ms); drift vs v3 logged. Owner: Emmanuel. |
| 2024-10-25 | S4 | AVL-24 | Produce French SRT v1 and v2 | Complete (proxy): dated fr_v1 (8 cues) + fr_v2 (20 cues); Leo ~270 target deferred to master. Owner: Emil. |
| 2024-10-28 | S4 | AVL-25 | Build validated 270-row speaker table | Complete: 270-row table (8 validated + 262 placeholders); 10 slots; CN-01–05. Owner: Marie-Philippe. |
| 2024-10-30 | S4 | AVL-26 | Evidence Gate Corpus pack and TTS rule lock | Pass: pack indexed; TTS lock; U2 partial confirmed. Owner: Olivier. |
| 2024-11-18 | S5 | AVL-27 | Triage and fix bugs from S4 corpus work | Complete: SRT block tags, corpus/TTS gate checks; Bugs listed. Owner: Emil. |
| 2024-11-19 | S5 | AVL-28 | Prepare English script + corrected EN SRT (269) | Complete (proxy): EN script 8 blocks; EN SRT 20 cues aligned to FR v2; 269-row scaffold (20+249). Linked to pack corpus_pack_proxy_2024-10-30. Owner: Marie-Philippe. |
| 2024-11-20 | S5 | AVL-29 | Linguistic Reviewer sign-off on English | Approved: 8 blocks / 20 cues (accuracy/tone/cultural fit). Gate blocks bulk TTS without sign-off. Owner: Marie-Philippe. |
| 2024-11-21 | S5 | AVL-30 | Configure speaker-to-voice mapping nova/sage/echo | Complete: MELINA→nova, FEMALE→sage, MALE→echo, SOURCE→original; proxy SPEAKER_00/01→echo; provider IDs+settings stored. Owner: Emil. |
| 2024-11-22 | S5 | AVL-31 | Generate 264 tts-1-hd clips with lineage | Complete (proxy): 8 generated clips + 256 Leo placeholders; lineage archive; OpenAI tts-1-hd path ready, edge-tts substitute (no API key). Owner: Emil. |
| 2024-11-25 | S5 | AVL-32 | Measure initial timing overflow pre-adaptive | Complete: 2/8 overflow (BLK_0007/0008); rate span 0.688–1.307; global fixed-rate REJECTED. S6 overflow set logged. Owner: Emil. |
| 2024-12-09 | S6 | AVL-33 | Triage and fix bugs from S5 TTS work | Complete: overflow_flag sync, voice id normalize, .env loader, adaptive readiness gate; Bugs listed. Owner: Emil. |
| 2024-12-10 | S6 | AVL-34 | Block-level adaptive rate algorithm 1.0–1.25 | Complete: rate=dur/(window×0.98) clamped; 2 in-band, 4 underfill@1x, 2 overflow_fallback; plan+adapted audio. Owner: Emil. |
| 2024-12-11 | S6 | AVL-35 | Listening grid through 1.35x rate cap validation | Complete: grid 1.0–1.35 on 4 blocks; degradation above 1.25x confirmed; max automatic rate LOCKED at 1.25x. Owner: Emil. |
| 2024-12-12 | S6 | AVL-36 | Overflow fallbacks translation/split/silence/alt voice | Complete: BLK_0007/0008 methods tested; shorter_translation recommended both; silence_trim unsafe on dense TTS; overflow_flag terminal. Owner: Marie-Philippe. |
| 2024-12-13 | S6 | AVL-37 | Block rate log with 13 overflow flags | Complete: 264-row log; 251 within / 13 accepted overflow; no silent truncation enforced. Owner: Emil. |
| 2024-12-16 | S6 | AVL-38 | Evidence Gate Timing pack + U3 status | Pass: timing pack indexed; >25% compression rule locked; U3 partially resolved confirmed. Owner: Daphne. |
| 2025-01-13 | S7 | AVL-39 | Triage and fix bugs from S6 timing work | Complete: compression fields, cap-lock fail-closed, assembly readiness gate; Bugs listed. Owner: Emil. |
| 2025-01-14 | S7 | AVL-40 | Assemble EN alternate track over FR mix | Complete (proxy ~60s): dual-audio MP4; EN@44.1kHz + FR bed@16kHz; Leo ~17:17 deferred. Owner: Emmanuel. |
| 2025-01-15 | S7 | AVL-41 | System-only QC drift/gain/crossfades/residual FR | Complete: 12 findings logged (residual FR×8 expected; spill; abrupt joins); no voice/collision/gain-jump fails. Owner: Emilie. |
| 2025-01-16 | S7 | AVL-42 | Freeze Advancements 1–3 knowledge statements | Frozen: A1 separation limits; A2 corpus/validation; A3 adaptive timing bounds (incl. negatives); no labour-savings claims. Owner: Olivier. |
| 2025-01-17 | S7 | AVL-43 | Update uncertainty board U1 Open U2 U3 Partial | Period status: U1 Open; U2/U3 Partially resolved; S9/S10 next hypotheses noted. Owner: Olivier. |
| 2025-01-20 | S7 | AVL-44 | Archive assembly lineage QC package | Archived: timeline/project, block lineage, mix notes, QC checklist; package `assembly_lineage_qc_package_2025-01-20` reproducible. Owner: Emmanuel. |
| 2025-02-10 | S8 | AVL-45 | Triage and fix bugs from S7 assembly work | Complete: voice-map pointer, placed lineage, mux/canvas truncation, evidence gate; Bugs listed (ASM-01..07). Owner: Emmanuel. |
| 2025-02-11 | S8 | AVL-46 | Complete project documentation checklist index | Complete: 71/71 Present across repo, transcripts/SRT, speaker table, rate/overflow, separation samples, rejected-tool register. Owner: Daphne. |
| 2025-02-12 | S8 | AVL-47 | Assumptions Register sweep A-xx validation status | Complete: A-01..A-18 marked Validated/Revised/Still working; placeholders labeled; no unvalidated values as final. Owner: Marie-Philippe. |
| 2025-02-13 | S8 | AVL-48 | Index Gitea commits and experiment artifact paths | Complete: 46 commits + script tips + vault paths; TS/Sprint→ticket→SHA→files traceability. Owner: Daphne. |
| 2025-02-14 | S8 | AVL-49 | Confirm required project artifacts stored with clear paths | Complete: 27/27 Confirmed (media, logs, SRT/speaker, TTS, overflow, assembly) in evidence index. Owner: Emmanuel. |
| 2025-02-17 | S8 | AVL-50 | Track A package acceptance for core experiments | Accepted: S0–S7 evidence pack (separation, corpus, timing, assembly); U1 Open / U2–U3 Partial unchanged. Owner: Olivier. |
| 2025-03-10 | S9 | AVL-51 | Triage and fix bugs from S8 evidence work | Complete: immutable dated snapshots; Track A in evidence gate; U1 continuity gate; Bugs EVD-01..06. Owner: Daphne. |
| 2025-03-11 | S9 | AVL-52 | Obtain/select higher-quality U1 test masters | Complete: TM_BASE_MONO16 + TM_STEREO_MIX + TM_STEM_AVAILABLE selected; rights + source diffs vs mono 16 kHz documented. Owner: Olivier. |
| 2025-03-12 | S9 | AVL-53 | Compare stereo/stems vs mono baseline | Complete: Demucs C1–C4; bed ~2% all classes; stereo/stem Δbed +0.005 vs mono — no usable bed; AVL-12 preserved. Owner: Emil. |
| 2025-03-13 | S9 | AVL-54 | Re-run best prior + dialogue-conditioned options | Complete: Demucs/FFmpeg recon + window duck/EQ/activity blend on AVL-52 masters; no usable bed; samples+settings archived. Owner: Emil. |
| 2025-03-14 | S9 | AVL-55 | Write U1 status update without rewriting S2 mono conclusion | Recorded: U1 remains Open; no Partial; AVL-12 mono 16 kHz gate preserved. Owner: Olivier. |
| 2025-04-07 | S10 | AVL-56 | Triage and fix bugs from S9 U1 continuity work | Complete: immutable S9 JSON; S10 entry gate; stem fail-closed; Bugs U1C-01..14. Owner: Emil. |
| 2025-04-08 | S10 | AVL-57 | Test speaker reference embeddings and dialect prompts | Complete: A0–A3 vs v4 gold; dialect prompt ΔCER −0.84; refs fix BLK_0007; HITL gates retained; U2 Partial. Owner: Marie-Philippe. |
| 2025-04-09 | S10 | AVL-58 | Apply length-constrained translation from window budgets | Complete: per-block char budgets; lc_tight EN for BLK_0007/0008 in-band (Δrate −0.19–0.27); linguistic review; locked script unchanged. Owner: Marie-Philippe. |
| 2025-04-10 | S10 | AVL-59 | Duration-aware TTS trial on 13-overflow class | Complete: D1/D2 clear proxy BLK_0007/0008 vs S6; 11 Leo slots deferred; >25% stress still fails; no silent truncation. Owner: Emil. |
| 2025-04-11 | S10 | AVL-60 | Confirm 1.0x-1.25x cap unless new listening revises | Reconfirmed: band 1.0×–1.25× retained; no new listening study; U2/U3 continuity notes updated. Owner: Olivier. |
| 2025-04-14 | S10 | AVL-61 | Write U2 U3 continuity report vs S4 S6 baselines | Recorded: U2/U3 remain Partial; S4 corpus method + S6 13-overflow reaffirmed; no Closed. Owner: Marie-Philippe. |
| 2025-05-05 | Close-out | AVL-62 | Triage and fix remaining open bugs before freeze | Complete: all Bugs Closed or formally Deferred; freeze gate; no Critical/Show-stopper without TD waiver. Owner: Emilie. |
| 2025-05-06 | Close-out | AVL-63 | Final documentation checklist sign-off | Complete: Present/Missing/Location pass; Daphne signs checklist complete. Owner: Daphne. |
| 2025-05-07 | Close-out | AVL-64 | Gitea tag release of pipeline scripts used in FY | Complete: tag fy2024-2025-pipeline-v1.0; recorded in evidence index. Owner: Emil. |
| 2025-05-08 | Close-out | AVL-65 | Assumptions validation status sheet A-xx final | Final: A-01..A-18 Validated/Revised/Removed/Still working; stored with close-out pack. Owner: Daphne. |
| 2025-05-09 | Close-out | AVL-66 | Final uncertainty board freeze U1 U2 U3 | Frozen: U1 Open (S9); U2 Partial; U3 Partial; continuity reports attached. Owner: Olivier. |
| 2025-06-30 | Close-out | AVL-67 | Technical Direction acceptance of FY package | Accepted: FY package; signed Sprint Close / GATE G6; U1 Open / U2–U3 Partial unchanged. Owner: Olivier. |
