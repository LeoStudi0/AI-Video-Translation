#!/usr/bin/env python3
"""
AVL-27 — Sanity-check corpus pack / SRT / speaker-table paths before TTS (S5).
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED = [
    ROOT / "corpus" / "manifest.json",
    ROOT / "corpus" / "TTS_RULE_LOCK.md",
    ROOT / "corpus" / "v1_raw_asr" / "segments.json",
    ROOT / "corpus" / "v2_language_correction" / "segments.json",
    ROOT / "corpus" / "v3_speaker_split_correction" / "segments.json",
    ROOT / "corpus" / "v4_timing_boundary_correction" / "segments.json",
    ROOT / "corpus" / "v4_timing_boundary_correction" / "timing_windows.json",
    ROOT / "corpus" / "srt" / "fr_v1_2024-10-25.srt",
    ROOT / "corpus" / "srt" / "fr_v2_2024-10-25.srt",
    ROOT / "corpus" / "srt" / "en_v1_2024-11-19.srt",
    ROOT / "corpus" / "srt" / "index.json",
    ROOT / "corpus" / "en" / "en_script_v1_2024-11-19.json",
    ROOT / "corpus" / "en" / "en_srt_269_2024-11-19.json",
    ROOT / "corpus" / "en" / "linguistic_signoff_2024-11-20.json",
    ROOT / "corpus" / "speaker_table" / "speaker_table_270_2024-10-28.json",
    ROOT / "corpus" / "speaker_table" / "correction_notes.json",
    ROOT / "docs" / "s4" / "corpus-pack-index.json",
    ROOT / "docs" / "s4" / "corpus-pack-evidence-gate.md",
    ROOT / "docs" / "s5" / "english-script-srt-269.md",
    ROOT / "docs" / "s5" / "linguistic-reviewer-en-signoff.md",
    ROOT / "docs" / "s5" / "speaker-voice-mapping.md",
    ROOT / "docs" / "s5" / "tts-clips-lineage-264.md",
    ROOT / "docs" / "s5" / "timing-overflow-initial.md",
    ROOT / "docs" / "s6" / "s5-tts-bug-triage.md",
    ROOT / "docs" / "s6" / "adaptive-rate-algorithm.md",
    ROOT / "docs" / "s6" / "listening-grid-1-35.md",
    ROOT / "docs" / "s6" / "overflow-fallback-tests.md",
    ROOT / "docs" / "s6" / "block-rate-log-13-overflow.md",
    ROOT / "docs" / "s6" / "timing-pack-evidence-gate.md",
    ROOT / "docs" / "s6" / "timing-pack-index.json",
    ROOT / "docs" / "s7" / "s6-timing-bug-triage.md",
    ROOT / "docs" / "s7" / "alternate-track-assembly.md",
    ROOT / "docs" / "s7" / "system-qc-assembly.md",
    ROOT / "corpus" / "tts" / "TIMING_COMPRESSION_RULE.md",
    ROOT / "corpus" / "assembly" / "alternate_track_assembly_2025-01-14.json",
    ROOT / "corpus" / "assembly" / "system_qc_2025-01-15.json",
    ROOT / "corpus" / "tts" / "voice_profiles_2024-11-21.json",
    ROOT / "corpus" / "tts" / "speaker_voice_map_2024-11-21.json",
    ROOT / "corpus" / "tts" / "voice_lookup_2024-11-21.json",
    ROOT / "corpus" / "tts" / "clips_lineage_264_2024-11-22.json",
    ROOT / "corpus" / "tts" / "clips_index_2024-11-22.json",
    ROOT / "corpus" / "tts" / "initial_overflow_set_2024-11-25.json",
    ROOT / "corpus" / "tts" / "timing_overflow_report_2024-11-25.json",
    ROOT / "corpus" / "tts" / "adaptive_rates_adaptive_rate_v1_2024-12-10.json",
    ROOT / "corpus" / "tts" / "listening_grid_1_35_2024-12-11.json",
    ROOT / "corpus" / "tts" / "rate_cap_lock_2024-12-11.json",
    ROOT / "corpus" / "tts" / "overflow_fallback_tests_2024-12-12.json",
    ROOT / "corpus" / "tts" / "block_rate_log_264_2024-12-13.json",
    ROOT / "corpus" / "tts" / "accepted_overflow_13_2024-12-13.json",
    ROOT / "scripts" / "asr_srt_tools.py",
    ROOT / "scripts" / "export_asr_review.py",
    ROOT / "scripts" / "build_fr_srt_v1_v2.py",
    ROOT / "scripts" / "build_speaker_table_270.py",
    ROOT / "scripts" / "build_en_script_srt.py",
    ROOT / "scripts" / "build_speaker_voice_map.py",
    ROOT / "scripts" / "resolve_voice.py",
    ROOT / "scripts" / "generate_tts_clips.py",
    ROOT / "scripts" / "measure_timing_overflow.py",
    ROOT / "scripts" / "check_adaptive_ready.py",
    ROOT / "scripts" / "adaptive_rate.py",
    ROOT / "scripts" / "listening_grid_1_35.py",
    ROOT / "scripts" / "test_overflow_fallbacks.py",
    ROOT / "scripts" / "build_block_rate_log.py",
    ROOT / "scripts" / "check_timing_pack.py",
    ROOT / "scripts" / "check_assembly_ready.py",
    ROOT / "scripts" / "assemble_alternate_track.py",
    ROOT / "scripts" / "system_qc_assembly.py",
    ROOT / "scripts" / "env_loader.py",
    ROOT / "scripts" / "check_tts_gate.py",
]

OPTIONAL = [
    ROOT / "corpus" / "srt" / "fr_v1_latest.srt",
    ROOT / "corpus" / "srt" / "fr_v2_latest.srt",
    ROOT / "corpus" / "srt" / "en_v1_latest.srt",
    ROOT / "corpus" / "en" / "en_script_v1_latest.json",
    ROOT / "corpus" / "en" / "en_srt_269_latest.json",
    ROOT / "corpus" / "en" / "linguistic_signoff_latest.json",
    ROOT / "corpus" / "tts" / "voice_profiles_latest.json",
    ROOT / "corpus" / "tts" / "speaker_voice_map_latest.json",
    ROOT / "corpus" / "tts" / "voice_lookup_latest.json",
    ROOT / "corpus" / "tts" / "clips_lineage_264_latest.json",
    ROOT / "corpus" / "tts" / "clips_index_latest.json",
    ROOT / "corpus" / "tts" / "initial_overflow_set_latest.json",
    ROOT / "corpus" / "tts" / "timing_overflow_report_latest.json",
    ROOT / "corpus" / "tts" / "timing_windows_measured_latest.json",
    ROOT / "corpus" / "tts" / "adaptive_rates_latest.json",
    ROOT / "corpus" / "tts" / "listening_grid_1_35_latest.json",
    ROOT / "corpus" / "tts" / "rate_cap_lock_latest.json",
    ROOT / "corpus" / "tts" / "overflow_fallback_tests_latest.json",
    ROOT / "corpus" / "tts" / "block_rate_log_264_latest.json",
    ROOT / "corpus" / "tts" / "accepted_overflow_13_latest.json",
    ROOT / "corpus" / "assembly" / "alternate_track_assembly_latest.json",
    ROOT / "corpus" / "assembly" / "system_qc_latest.json",
    ROOT / "corpus" / "speaker_table" / "speaker_table_270_latest.json",
]


def main() -> int:
    missing_req = [p for p in REQUIRED if not p.exists()]
    missing_opt = [p for p in OPTIONAL if not p.exists()]
    print("REQUIRED missing:", "none" if not missing_req else "")
    for p in missing_req:
        print(" -", p.relative_to(ROOT))
    print("OPTIONAL missing:", "none" if not missing_opt else "")
    for p in missing_opt:
        print(" -", p.relative_to(ROOT))
    return 1 if missing_req else 0


if __name__ == "__main__":
    raise SystemExit(main())
