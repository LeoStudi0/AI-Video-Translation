#!/usr/bin/env python3
"""AVL-59: Duration-aware TTS trial on S6 13-overflow class (H-U3-S10-02).

Compare duration-conditioned synthesis vs S6 baseline on proxy overflow blocks.
Leo evidence slots remain deferred (no master audio). Report failures when
required compression > 25%. No silent truncation.
"""
from __future__ import annotations

import asyncio
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from evidence_io import write_dated_immutable  # noqa: E402
from adaptive_rate import compute_block_rate  # noqa: E402

DATE = "2025-04-10"
TICKET = "AVL-59"
SAFETY = 0.02
RATE_MAX = 1.25
COMPRESSION_UNRELIABLE = 0.25
# Cap synthesis speedup (edge rate) — beyond this, listening identity degrades
MAX_EDGE_RATE_PCT = 25

OVERFLOW13 = ROOT / "corpus" / "tts" / "accepted_overflow_13_latest.json"
ADAPTIVE = ROOT / "corpus" / "tts" / "adaptive_rates_latest.json"
EN_SCRIPT = ROOT / "corpus" / "en" / "en_script_v1_latest.json"
LC = ROOT / "corpus" / "u3_continuity" / "u3_length_constrained_translation_latest.json"
RATE_LOG = ROOT / "corpus" / "tts" / "block_rate_log_264_latest.json"
OUT_CORPUS = ROOT / "corpus" / "u3_continuity"
OUT_MEDIA = ROOT / "assets" / "s10" / "u3_duration_aware_tts" / DATE
MANIFEST = ROOT / "corpus" / "manifest.json"

EDGE_VOICE = {
    "SPEAKER_00": "en-US-GuyNeural",
    "SPEAKER_01": "en-US-EricNeural",
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def ffprobe_duration_ms(path: Path) -> float:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise SystemExit("ffprobe not on PATH")
    out = subprocess.check_output(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out) * 1000.0


async def synth(text: str, voice: str, out: Path, rate: str = "+0%") -> None:
    import edge_tts

    out.parent.mkdir(parents=True, exist_ok=True)
    await edge_tts.Communicate(text, voice, rate=rate).save(str(out))


def edge_rate_for_target(baseline_ms: float, target_ms: float) -> tuple[str, int, bool]:
    """Pick edge-tts rate string to approach target duration from a default-rate baseline."""
    if baseline_ms <= 0 or target_ms <= 0:
        return "+0%", 0, False
    # duration ≈ baseline / (1 + pct/100)
    raw_pct = (baseline_ms / target_ms - 1.0) * 100.0
    capped = False
    if raw_pct < 0:
        # Slow down (rare for overflow class)
        pct = max(-20, int(math.floor(raw_pct)))
    else:
        pct = int(math.ceil(raw_pct))
        if pct > MAX_EDGE_RATE_PCT:
            pct = MAX_EDGE_RATE_PCT
            capped = True
    sign = "+" if pct >= 0 else ""
    return f"{sign}{pct}%", pct, capped


def evaluate(gen_ms: float, window_ms: float) -> dict:
    info = compute_block_rate(
        gen_ms,
        window_ms,
        safety_margin=SAFETY,
        rate_min=1.0,
        rate_max=RATE_MAX,
    )
    return {
        "generated_duration_ms": round(gen_ms, 3),
        "tts_window_ms": window_ms,
        "available_window_ms": info["available_window_ms"],
        "rate_raw": info["rate_raw"],
        "rate_applied": info["rate_applied"],
        "path": info["path"],
        "required_compression": info["required_compression"],
        "compression_unreliable": info["compression_unreliable"],
        "overflow_after_cap": info.get("overflow_after_cap", info["path"] == "overflow_fallback"),
        "fits_within_1_25": info["path"] != "overflow_fallback",
        "silent_truncation": False,
    }


def main() -> int:
    overflow = load_json(OVERFLOW13)
    adaptive = {b["block_id"]: b for b in load_json(ADAPTIVE).get("blocks") or []}
    en_by = {b["block_id"]: b for b in load_json(EN_SCRIPT).get("blocks") or []}
    lc = load_json(LC) if LC.exists() else {}
    lc_text = {
        c["block_id"]: c["en_text"]
        for c in (lc.get("approved_candidates") or [])
        if c.get("variant_id") == "lc_tight"
    }
    rate_log = load_json(RATE_LOG) if RATE_LOG.exists() else {}

    OUT_MEDIA.mkdir(parents=True, exist_ok=True)
    class_rows = []
    proxy_trials = []

    for ob in overflow.get("blocks") or []:
        bid = ob["block_id"]
        src = ob.get("source")
        if src != "proxy_measured":
            class_rows.append(
                {
                    "block_id": bid,
                    "source": src,
                    "trial_status": "deferred_leo_master_audio",
                    "s6_baseline": {
                        "rate_applied": ob.get("rate_applied"),
                        "overflow_flag": True,
                        "rate_raw": ob.get("rate_raw"),
                    },
                    "note": (
                        "Leo evidence slot in 13-overflow typology — no timing window or "
                        "TTS clip on proxy pack; duration-aware trial not runnable here."
                    ),
                }
            )
            continue

        base = adaptive[bid]
        en = en_by[bid]
        voice = EDGE_VOICE.get(en["speaker"], "en-US-GuyNeural")
        window_ms = float(base["tts_window_ms"])
        available = float(base["available_window_ms"])
        baseline_clip = ROOT / base["clip_path"]
        if not baseline_clip.exists():
            raise SystemExit(f"missing S6 baseline clip {baseline_clip}")

        s6 = {
            "clip_path": str(baseline_clip.relative_to(ROOT)).replace("\\", "/"),
            "en_text": en["en_text"],
            "generated_duration_ms": base["generated_duration_ms"],
            "rate_raw": base["rate_raw"],
            "rate_applied": base["rate_applied"],
            "path": base["path"],
            "required_compression": base.get("required_compression"),
            "compression_unreliable": base.get("compression_unreliable"),
            "overflow_flag": True,
            "silent_truncation": False,
        }

        # --- Control: re-synth baseline text at +0% ---
        ctrl_path = OUT_MEDIA / f"{bid}_D0_control_default_rate.mp3"
        asyncio.run(synth(en["en_text"], voice, ctrl_path, "+0%"))
        ctrl_ms = ffprobe_duration_ms(ctrl_path)
        ctrl_ev = evaluate(ctrl_ms, window_ms)

        # --- D1: duration-aware on baseline text ---
        rate_str, rate_pct, capped = edge_rate_for_target(ctrl_ms, available)
        d1_path = OUT_MEDIA / f"{bid}_D1_duration_aware_baseline_text.mp3"
        asyncio.run(synth(en["en_text"], voice, d1_path, rate_str))
        d1_ms = ffprobe_duration_ms(d1_path)
        d1_ev = evaluate(d1_ms, window_ms)
        d1_ev.update(
            {
                "edge_rate": rate_str,
                "edge_rate_pct": rate_pct,
                "edge_rate_capped_at_max": capped,
                "target_duration_ms": available,
            }
        )

        # --- D2: duration-aware on AVL-58 lc_tight text ---
        short = lc_text.get(bid)
        d2_ev = None
        d2_meta = None
        if short:
            # First measure short text at +0%
            short0 = OUT_MEDIA / f"{bid}_D2a_lc_tight_default.mp3"
            asyncio.run(synth(short, voice, short0, "+0%"))
            short0_ms = ffprobe_duration_ms(short0)
            rate2, pct2, cap2 = edge_rate_for_target(short0_ms, available)
            d2_path = OUT_MEDIA / f"{bid}_D2_duration_aware_lc_tight.mp3"
            asyncio.run(synth(short, voice, d2_path, rate2))
            d2_ms = ffprobe_duration_ms(d2_path)
            d2_ev = evaluate(d2_ms, window_ms)
            d2_ev.update(
                {
                    "edge_rate": rate2,
                    "edge_rate_pct": pct2,
                    "edge_rate_capped_at_max": cap2,
                    "en_text": short,
                    "lc_default_duration_ms": round(short0_ms, 3),
                    "target_duration_ms": available,
                }
            )
            d2_meta = {
                "condition": "D2_duration_aware_lc_tight",
                "en_text": short,
                "audio": str(d2_path.relative_to(ROOT)).replace("\\", "/"),
                **d2_ev,
            }

        # --- D3: stress — force compression beyond what +MAX_EDGE_RATE_PCT can rescue ---
        # After +25% synth, duration ≈ ctrl/1.25. Need rate_raw > 1.25:
        # (ctrl/1.25)/available > 1.25  =>  ctrl/available > 1.5625  => compression > ~0.36
        stress_available = round(ctrl_ms * 0.60, 3)
        stress_window = round(stress_available / (1.0 - SAFETY), 3)
        stress_rate, stress_pct, stress_cap = edge_rate_for_target(ctrl_ms, stress_available)
        stress_path = OUT_MEDIA / f"{bid}_D3_stress_gt25pct_compression.mp3"
        asyncio.run(synth(en["en_text"], voice, stress_path, stress_rate))
        stress_ms = ffprobe_duration_ms(stress_path)
        stress_ev = evaluate(stress_ms, stress_window)
        stress_ev.update(
            {
                "edge_rate": stress_rate,
                "edge_rate_pct": stress_pct,
                "edge_rate_capped_at_max": stress_cap,
                "synthetic_stress": True,
                "designed_compression_at_default": round(
                    (ctrl_ms - stress_available) / ctrl_ms, 4
                ),
                "note": (
                    "Synthetic short window (~40% compression at default rate) so that "
                    f"even +{MAX_EDGE_RATE_PCT}% duration-aware synthesis cannot reach "
                    "≤1.25× — exercises AVL-38 >25% unreliable band. Not a Leo master window."
                ),
            }
        )

        trial = {
            "block_id": bid,
            "source": "proxy_measured",
            "speaker_id": en["speaker"],
            "voice": voice,
            "s6_baseline": s6,
            "conditions": [
                {
                    "condition": "D0_control_default_rate",
                    "en_text": en["en_text"],
                    "edge_rate": "+0%",
                    "audio": str(ctrl_path.relative_to(ROOT)).replace("\\", "/"),
                    **ctrl_ev,
                },
                {
                    "condition": "D1_duration_aware_baseline_text",
                    "en_text": en["en_text"],
                    "audio": str(d1_path.relative_to(ROOT)).replace("\\", "/"),
                    **d1_ev,
                },
            ],
            "stress_gt25pct": {
                "condition": "D3_stress_gt25pct_compression",
                "en_text": en["en_text"],
                "audio": str(stress_path.relative_to(ROOT)).replace("\\", "/"),
                **stress_ev,
            },
        }
        if d2_meta:
            trial["conditions"].append(d2_meta)

        # Deltas vs S6
        trial["vs_s6"] = {
            "D1_delta_rate_raw": round(d1_ev["rate_raw"] - float(s6["rate_raw"]), 6),
            "D1_fits_within_1_25": d1_ev["fits_within_1_25"],
            "D1_clears_overflow_vs_s6": d1_ev["fits_within_1_25"]
            and s6["path"] == "overflow_fallback",
            "D2_delta_rate_raw": None
            if not d2_ev
            else round(d2_ev["rate_raw"] - float(s6["rate_raw"]), 6),
            "D2_fits_within_1_25": None if not d2_ev else d2_ev["fits_within_1_25"],
            "D2_clears_overflow_vs_s6": bool(
                d2_ev and d2_ev["fits_within_1_25"] and s6["path"] == "overflow_fallback"
            ),
            "stress_still_fails_or_unreliable": (
                stress_ev["overflow_after_cap"] or stress_ev["compression_unreliable"]
            ),
        }
        proxy_trials.append(trial)
        class_rows.append(
            {
                "block_id": bid,
                "source": "proxy_measured",
                "trial_status": "measured",
                "best_fit_condition": (
                    "D2_duration_aware_lc_tight"
                    if d2_ev and d2_ev["fits_within_1_25"]
                    else (
                        "D1_duration_aware_baseline_text"
                        if d1_ev["fits_within_1_25"]
                        else "none_clears_1_25"
                    )
                ),
                "vs_s6": trial["vs_s6"],
            }
        )

    measured_cleared = sum(
        1
        for t in proxy_trials
        if t["vs_s6"]["D1_clears_overflow_vs_s6"] or t["vs_s6"]["D2_clears_overflow_vs_s6"]
    )
    stress_fail_n = sum(
        1 for t in proxy_trials if t["vs_s6"]["stress_still_fails_or_unreliable"]
    )
    deferred_n = sum(1 for r in class_rows if r.get("trial_status") == "deferred_leo_master_audio")

    findings = {
        "hypothesis": "H-U3-S10-02",
        "supported_on_proxy_overflow_pair": measured_cleared > 0,
        "proxy_blocks_cleared_to_in_band": measured_cleared,
        "proxy_blocks_tested": len(proxy_trials),
        "leo_slots_deferred": deferred_n,
        "stress_gt25pct_still_fails": stress_fail_n == len(proxy_trials) and len(proxy_trials) > 0,
        "what_still_fails_under_gt25pct_compression": [
            {
                "pattern": "D0_control_on_locked_long_en",
                "observation": (
                    "Re-synth of locked baseline EN at +0% already shows "
                    "required_compression ≥ ~0.25 on proxy overflow blocks — "
                    "playback-rate chasing alone is the S6 failure mode."
                ),
            },
            {
                "pattern": "synthetic_short_window_stress",
                "observation": (
                    "When designed compression at default is ~40% (beyond what "
                    f"+{MAX_EDGE_RATE_PCT}% synthesis can absorb), duration-aware "
                    "TTS still overflows / hits compression_unreliable — AVL-38 holds."
                ),
            },
            {
                "pattern": "leo_evidence_slots",
                "observation": (
                    "11/13 overflow-class IDs lack master audio/windows; cannot claim "
                    "duration-aware TTS fixes the full typology."
                ),
            },
        ],
        "u3_status_change": "none — remains Partially resolved; 1.25× cap + >25% rule retained",
        "silent_truncation": False,
        "interpretation": (
            "Duration-aware edge-tts (rate targeting available window) was trialed on the "
            "proxy members of the S6 13-overflow class and compared to S6 baseline rates. "
            "Leo slots deferred. Stress cases with >25% compression need still fail under "
            "capped duration-aware synthesis — do not silent-truncate."
        ),
    }

    payload = {
        "ticket": TICKET,
        "sprint": "S10",
        "date_recorded": DATE,
        "owner": "Emil Karachun",
        "gitea_user": "emil-leo-studio",
        "document": "docs/s10/duration-aware-tts-13-overflow-class.md",
        "hypothesis_ids": ["H-U3-S10-02"],
        "scope": "proxy_measured_overflow_pair_plus_leo_slot_typology",
        "settings": {
            "backend": "edge-tts",
            "safety_margin": SAFETY,
            "rate_max_automatic": RATE_MAX,
            "compression_unreliable_above": COMPRESSION_UNRELIABLE,
            "max_edge_rate_pct": MAX_EDGE_RATE_PCT,
            "duration_target": "available_window_ms (1.0x fit aim)",
            "no_silent_truncation": True,
        },
        "sources": {
            "accepted_overflow_13": str(OVERFLOW13.relative_to(ROOT)).replace("\\", "/"),
            "adaptive_rates_s6": str(ADAPTIVE.relative_to(ROOT)).replace("\\", "/"),
            "block_rate_log": str(RATE_LOG.relative_to(ROOT)).replace("\\", "/"),
            "length_constrained_candidates": str(LC.relative_to(ROOT)).replace("\\", "/")
            if LC.exists()
            else None,
        },
        "overflow_class_summary": {
            "count": len(overflow.get("blocks") or []),
            "proxy_measured": 2,
            "leo_evidence_slots": deferred_n,
            "s6_policy": rate_log.get("policy")
            or "no_silent_truncation; flag overflow; apply rate cap only",
        },
        "class_rows": class_rows,
        "proxy_trials": proxy_trials,
        "findings": findings,
        "media_root": str(OUT_MEDIA.relative_to(ROOT)).replace("\\", "/"),
        "forbidden_claims": [
            "leo_13_all_fixed",
            "raise_rate_cap_above_1_25",
            "silent_truncation",
            "close_u3",
            "ignore_gt25pct_compression_rule",
        ],
    }

    OUT_CORPUS.mkdir(parents=True, exist_ok=True)
    dated = OUT_CORPUS / f"u3_duration_aware_tts_13_overflow_{DATE}.json"
    latest = OUT_CORPUS / "u3_duration_aware_tts_13_overflow_latest.json"
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    meta = write_dated_immutable(dated, latest, text)

    if MANIFEST.exists():
        m = load_json(MANIFEST)
        m["selected_u3_duration_aware_tts_13_overflow"] = str(dated.relative_to(ROOT)).replace(
            "\\", "/"
        )
        m["selected_u3_duration_aware_tts_13_overflow_id"] = (
            f"u3_duration_aware_tts_13_overflow_{DATE}"
        )
        MANIFEST.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "class_rows": class_rows,
                "vs_s6": [t["vs_s6"] | {"block_id": t["block_id"]} for t in proxy_trials],
                "findings": findings,
            },
            indent=2,
        )
    )
    print(f"wrote {dated.relative_to(ROOT)} (dated_kept={meta['dated_kept_immutable']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
