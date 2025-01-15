#!/usr/bin/env python3
"""
AVL-41 — System-only QC (picture-locked assembly review).

Findings not obvious in isolated clips:
  - cumulative timing drift
  - gain jumps
  - abrupt crossfades
  - residual French under EN (alternate-track dual-language)
  - wrong voice assignment
  - adjacent-block collisions / spill

Logs structured findings for S7 evidence.
"""
from __future__ import annotations

import json
import math
import struct
import subprocess
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE = "2025-01-15"

ASSEMBLY = ROOT / "corpus" / "assembly" / "alternate_track_assembly_latest.json"
VOICE_LOOKUP = ROOT / "corpus" / "tts" / "voice_lookup_latest.json"
EN_SCRIPT = ROOT / "corpus" / "en" / "en_script_v1_latest.json"
OUT = ROOT / "corpus" / "assembly"
MANIFEST = ROOT / "corpus" / "manifest.json"

# Thresholds (proxy QC)
GAP_ABRUPT_MS = 80  # gap between blocks smaller than this => abrupt join risk
COLLISION_MS = 0  # negative gap = overlap
GAIN_JUMP_DB = 6.0  # |RMS dB delta| between adjacent EN segments
DRIFT_WARN_MS = 200  # cumulative residual absolute sum warning
SPILL_WARN_MS = 50  # fitted end past next block start


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def wav_rms_segment(path: Path, start_s: float, end_s: float) -> float:
    """RMS of mono/stereo WAV between start_s and end_s."""
    with wave.open(str(path), "rb") as w:
        sr = w.getframerate()
        ch = w.getnchannels()
        sw = w.getsampwidth()
        n = w.getnframes()
        start_f = max(0, int(start_s * sr))
        end_f = min(n, int(end_s * sr))
        if end_f <= start_f:
            return 0.0
        w.setpos(start_f)
        raw = w.readframes(end_f - start_f)
    if sw != 2:
        # fallback: convert via ffmpeg to s16
        return wav_rms_via_ffmpeg(path, start_s, end_s)
    count = len(raw) // 2
    if count == 0:
        return 0.0
    samples = struct.unpack("<" + "h" * count, raw)
    if ch > 1:
        # average channels
        mono = [
            sum(samples[i : i + ch]) / ch for i in range(0, len(samples), ch)
        ]
    else:
        mono = samples
    acc = sum(s * s for s in mono) / len(mono)
    return math.sqrt(acc) / 32768.0


def wav_rms_via_ffmpeg(path: Path, start_s: float, end_s: float) -> float:
    dur = max(0.01, end_s - start_s)
    tmp = path.with_suffix(".qc_seg.wav")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-ss",
            f"{start_s:.3f}",
            "-t",
            f"{dur:.3f}",
            "-i",
            str(path),
            "-ac",
            "1",
            "-ar",
            "44100",
            str(tmp),
        ],
        check=True,
        capture_output=True,
    )
    try:
        return wav_rms_segment(tmp, 0.0, dur)
    finally:
        if tmp.exists():
            tmp.unlink()


def db_from_rms(rms: float) -> float:
    if rms <= 1e-9:
        return -120.0
    return 20.0 * math.log10(rms)


def ensure_wav_pcm(path: Path, out: Path) -> Path:
    """Ensure 16-bit PCM wav for RMS analysis."""
    if path.suffix.lower() == ".wav":
        # check sample width
        try:
            with wave.open(str(path), "rb") as w:
                if w.getsampwidth() == 2:
                    return path
        except wave.Error:
            pass
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(path),
            "-ac",
            "1",
            "-ar",
            "44100",
            "-sample_fmt",
            "s16",
            str(out),
        ],
        check=True,
        capture_output=True,
    )
    return out


def fitted_end_s(start_s: float, generated_duration_ms: float, rate_applied: float) -> float:
    fitted_ms = generated_duration_ms / max(rate_applied, 1e-6)
    return start_s + fitted_ms / 1000.0


def main() -> int:
    if not ASSEMBLY.exists():
        print(f"FAIL: missing {ASSEMBLY}", file=sys.stderr)
        return 1

    assembly = load_json(ASSEMBLY)
    voice = load_json(VOICE_LOOKUP) if VOICE_LOOKUP.exists() else {"by_speaker_id": {}}
    script = load_json(EN_SCRIPT) if EN_SCRIPT.exists() else {"blocks": []}
    script_by = {b["block_id"]: b for b in script.get("blocks") or []}
    adaptive_blocks = {
        p["block_id"]: p for p in (assembly.get("placed") or [])
    }

    # Enrich with durations from adaptive rates file if present
    adaptive_path = ROOT / "corpus" / "tts" / "adaptive_rates_latest.json"
    adaptive = load_json(adaptive_path) if adaptive_path.exists() else {"blocks": []}
    adapt_by = {b["block_id"]: b for b in adaptive.get("blocks") or []}

    en_rel = (assembly.get("exports") or {}).get("en_alternate_wav_44100")
    fr_rel = (assembly.get("exports") or {}).get("fr_bed_wav_16000")
    mon_rel = (assembly.get("exports") or {}).get("monitor_mix_mp3_44100")
    if not en_rel:
        print("FAIL: assembly missing EN wav export", file=sys.stderr)
        return 1

    work = ROOT / "assets" / "s7" / "assembly" / f"qc_work_{DATE}"
    work.mkdir(parents=True, exist_ok=True)
    en_wav = ensure_wav_pcm(ROOT / en_rel, work / "en_s16.wav")
    fr_wav = None
    if fr_rel and (ROOT / fr_rel).exists():
        # upsample FR to 44.1 for aligned window RMS compare
        fr_wav = work / "fr_44100_s16.wav"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(ROOT / fr_rel),
                "-ac",
                "1",
                "-ar",
                "44100",
                "-sample_fmt",
                "s16",
                str(fr_wav),
            ],
            check=True,
            capture_output=True,
        )

    placed = sorted(assembly.get("placed") or [], key=lambda p: float(p["start_s"]))
    findings: list[dict] = []
    metrics: list[dict] = []

    cumulative_drift_ms = 0.0
    prev = None
    prev_rms_db = None

    for p in placed:
        bid = p["block_id"]
        ab = adapt_by.get(bid, {})
        start_s = float(p["start_s"])
        end_s = float(p["end_s"])
        window_ms = (end_s - start_s) * 1000.0
        gen_ms = float(ab.get("generated_duration_ms") or ab.get("fitted_duration_ms") or 0)
        # Prefer original generated duration for fitted end
        if ab.get("generated_duration_ms") is not None:
            gen_ms = float(ab["generated_duration_ms"])
        rate = float(p.get("rate_applied") or 1.0)
        fit_end = fitted_end_s(start_s, gen_ms, rate) if gen_ms else end_s
        spill_ms = (fit_end - end_s) * 1000.0
        residual_ms = float(ab.get("residual_vs_available_ms") or 0.0)
        cumulative_drift_ms += residual_ms

        # RMS on EN track during window
        en_rms = wav_rms_segment(en_wav, start_s, min(end_s, start_s + max(0.05, end_s - start_s)))
        en_db = db_from_rms(en_rms)
        fr_rms = 0.0
        fr_db = -120.0
        if fr_wav and fr_wav.exists():
            fr_rms = wav_rms_segment(fr_wav, start_s, end_s)
            fr_db = db_from_rms(fr_rms)

        speaker = (script_by.get(bid) or {}).get("speaker") or p.get("speaker_id")
        voice_row = voice.get("by_speaker_id", {}).get(speaker) if speaker else None
        voice_ok = bool(voice_row and voice_row.get("profile_id"))

        row_m = {
            "block_id": bid,
            "speaker_id": speaker,
            "start_s": start_s,
            "end_s": end_s,
            "fitted_end_s": round(fit_end, 3),
            "spill_vs_window_ms": round(spill_ms, 1),
            "residual_vs_available_ms": residual_ms,
            "en_rms": round(en_rms, 6),
            "en_rms_db": round(en_db, 2),
            "fr_rms_db_in_window": round(fr_db, 2),
            "voice_assignment_ok": voice_ok,
            "voice_profile": (voice_row or {}).get("profile_id"),
            "overflow_flag": bool(p.get("overflow_flag")),
        }
        metrics.append(row_m)

        # Residual French: FR energy still present under EN dialogue window
        # Expected for alternate-track architecture; severity by relative level
        if fr_wav and fr_db > -40 and en_db > -50:
            delta = en_db - fr_db
            sev = "high" if delta < 3 else ("medium" if delta < 8 else "low")
            findings.append(
                {
                    "id": f"QC-RF-{bid}",
                    "category": "residual_french",
                    "severity": sev,
                    "block_id": bid,
                    "detail": (
                        f"French bed still energetic in dialogue window "
                        f"(FR {fr_db:.1f} dBFS vs EN {en_db:.1f} dBFS, delta {delta:.1f} dB). "
                        "Expected under U1 alternate-track (dual-language); not a separation claim."
                    ),
                    "timecode_s": start_s,
                }
            )

        if not voice_ok:
            findings.append(
                {
                    "id": f"QC-VO-{bid}",
                    "category": "wrong_voice_assignment",
                    "severity": "high",
                    "block_id": bid,
                    "detail": f"Speaker {speaker!r} has no voice-map profile.",
                    "timecode_s": start_s,
                }
            )

        if spill_ms > SPILL_WARN_MS:
            findings.append(
                {
                    "id": f"QC-SP-{bid}",
                    "category": "cumulative_timing_drift",
                    "severity": "medium" if spill_ms < 200 else "high",
                    "block_id": bid,
                    "detail": (
                        f"Fitted EN end spills {spill_ms:.0f} ms past FR window end "
                        f"(no silent truncation; overflow residual retained)."
                    ),
                    "timecode_s": end_s,
                }
            )

        if prev is not None:
            gap_ms = (start_s - float(prev["end_s"])) * 1000.0
            prev_fit_end = metrics[-2]["fitted_end_s"]
            collision_ms = (prev_fit_end - start_s) * 1000.0

            if gap_ms < COLLISION_MS or collision_ms > 0:
                findings.append(
                    {
                        "id": f"QC-COL-{prev['block_id']}-{bid}",
                        "category": "adjacent_block_collision",
                        "severity": "high" if collision_ms > 100 else "medium",
                        "block_id": bid,
                        "detail": (
                            f"Adjacent collision risk: prior fitted end {prev_fit_end:.3f}s "
                            f"vs next start {start_s:.3f}s (overlap {collision_ms:.0f} ms). "
                            f"Picture gap was {gap_ms:.0f} ms."
                        ),
                        "timecode_s": start_s,
                    }
                )
            elif 0 <= gap_ms < GAP_ABRUPT_MS:
                findings.append(
                    {
                        "id": f"QC-XF-{prev['block_id']}-{bid}",
                        "category": "abrupt_crossfade",
                        "severity": "medium",
                        "block_id": bid,
                        "detail": (
                            f"Picture gap only {gap_ms:.0f} ms between "
                            f"{prev['block_id']} and {bid}; hard cut / no crossfade."
                        ),
                        "timecode_s": start_s,
                    }
                )

            if prev_rms_db is not None:
                jump = abs(en_db - prev_rms_db)
                if jump >= GAIN_JUMP_DB:
                    findings.append(
                        {
                            "id": f"QC-GN-{prev['block_id']}-{bid}",
                            "category": "gain_jump",
                            "severity": "medium" if jump < 10 else "high",
                            "block_id": bid,
                            "detail": (
                                f"EN segment RMS jump {jump:.1f} dB "
                                f"({prev['block_id']} {prev_rms_db:.1f} -> {bid} {en_db:.1f})."
                            ),
                            "timecode_s": start_s,
                        }
                    )

        prev = p
        prev_rms_db = en_db

    if abs(cumulative_drift_ms) >= DRIFT_WARN_MS:
        findings.append(
            {
                "id": "QC-DRIFT-SUM",
                "category": "cumulative_timing_drift",
                "severity": "medium",
                "block_id": None,
                "detail": (
                    f"Sum of per-block residual_vs_available = {cumulative_drift_ms:+.0f} ms "
                    f"(warn threshold {DRIFT_WARN_MS} ms)."
                ),
                "timecode_s": None,
            }
        )

    # Picture-lock note: EN alternate is not lip-replaced; dual-language is architectural
    findings.append(
        {
            "id": "QC-SYS-NOTE",
            "category": "system_context",
            "severity": "info",
            "block_id": None,
            "detail": (
                "Picture-locked QC on proxy alternate-track assembly (~60s). "
                "Residual French under EN is consistent with AVL-12 (not clean bed replace). "
                f"Monitor mix present: {bool(mon_rel)}."
            ),
            "timecode_s": None,
        }
    )

    by_cat: dict[str, int] = {}
    for f in findings:
        by_cat[f["category"]] = by_cat.get(f["category"], 0) + 1

    report = {
        "ticket": "AVL-41",
        "date_recorded": DATE,
        "owner": "Emilie",
        "gitea_user": "emilie-leo-studio",
        "role": "System QC / picture-locked review",
        "assembly_ref": str(ASSEMBLY.relative_to(ROOT)).replace("\\", "/"),
        "deliverable": (assembly.get("exports") or {}).get("deliverable_dual_audio_mp4"),
        "scope": "proxy_practice",
        "thresholds": {
            "gap_abrupt_ms": GAP_ABRUPT_MS,
            "gain_jump_db": GAIN_JUMP_DB,
            "drift_warn_ms": DRIFT_WARN_MS,
            "spill_warn_ms": SPILL_WARN_MS,
        },
        "summary": {
            "blocks_reviewed": len(placed),
            "findings_total": len([f for f in findings if f["category"] != "system_context"]),
            "by_category": by_cat,
            "cumulative_residual_ms": round(cumulative_drift_ms, 1),
            "high_severity": sum(1 for f in findings if f.get("severity") == "high"),
            "medium_severity": sum(1 for f in findings if f.get("severity") == "medium"),
        },
        "block_metrics": metrics,
        "findings": findings,
        "note": (
            "System-only QC: issues that appear after assembly to picture. "
            "Isolated clip review is insufficient for drift/gain/crossfade/collision."
        ),
    }

    OUT.mkdir(parents=True, exist_ok=True)
    report_path = OUT / f"system_qc_{DATE}.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "system_qc_latest.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # CSV findings
    csv_path = OUT / f"system_qc_findings_{DATE}.csv"
    lines = ["id,category,severity,block_id,timecode_s,detail"]
    for f in findings:
        detail = (f.get("detail") or "").replace('"', "'")
        lines.append(
            f"{f['id']},{f['category']},{f['severity']},{f.get('block_id') or ''},"
            f"{f.get('timecode_s') or ''},\"{detail}\""
        )
    csv_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if MANIFEST.exists():
        man = load_json(MANIFEST)
        man["selected_system_qc"] = str(report_path.relative_to(ROOT)).replace("\\", "/")
        MANIFEST.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Blocks reviewed: {len(placed)}")
    print(f"Findings: {report['summary']['findings_total']} (excl. system note)")
    for cat, n in sorted(by_cat.items()):
        print(f"  {cat}: {n}")
    print(f"Cumulative residual: {cumulative_drift_ms:+.1f} ms")
    print(f"Wrote {report_path.relative_to(ROOT)}")
    print(f"Wrote {csv_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
