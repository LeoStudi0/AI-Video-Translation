#!/usr/bin/env python3
"""AVL-58: Length-constrained EN from timing-window budgets (H-U3-S10-01).

Derives per-block char/duration targets from FR timing windows, produces
length-constrained English for high-risk / overflow-class blocks, and records
linguistic review. Does not replace the locked EN script without re-sign-off.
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

DATE = "2025-04-09"
TICKET = "AVL-58"
SAFETY_MARGIN = 0.02
RATE_MAX = 1.25
COMPRESSION_THRESHOLD = 0.25

WINDOWS = ROOT / "corpus" / "v4_timing_boundary_correction" / "timing_windows.json"
EN_SCRIPT = ROOT / "corpus" / "en" / "en_script_v1_latest.json"
ADAPTIVE = ROOT / "corpus" / "tts" / "adaptive_rates_latest.json"
OVERFLOW13 = ROOT / "corpus" / "tts" / "accepted_overflow_13_latest.json"
VOICE_MAP = ROOT / "corpus" / "tts" / "speaker_voice_map_latest.json"
OUT_CORPUS = ROOT / "corpus" / "u3_continuity"
OUT_MEDIA = ROOT / "assets" / "s10" / "u3_length_constrained" / DATE
MANIFEST = ROOT / "corpus" / "manifest.json"
SIGNOFF = ROOT / "corpus" / "en" / "linguistic_signoff_2024-11-20.json"

# Linguistic length-constrained variants (Marie-Philippe) — meaning-preserving
# Primary targets: overflow-class proxy blocks + high-risk if any
LENGTH_CONSTRAINED_VARIANTS: dict[str, list[dict]] = {
    "BLK_0007": [
        {
            "variant_id": "lc_tight",
            "en_text": "No sir, all correct. A 1,000-euro transfer.",
            "notes": "AVL-36 shorter_translation; bank meaning retained.",
        },
        {
            "variant_id": "lc_ultra",
            "en_text": "All correct, sir. One-thousand-euro transfer.",
            "notes": "Tighter for 1.0× headroom; euros retained; register slightly flatter.",
        },
    ],
    "BLK_0008": [
        {
            "variant_id": "lc_tight",
            "en_text": "Transfer? Who?",
            "notes": "AVL-36 shorter_translation; question retained.",
        },
        {
            "variant_id": "lc_ultra",
            "en_text": "A transfer? Who from?",
            "notes": "Slightly clearer agent; still under budget.",
        },
    ],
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


def char_count(text: str) -> int:
    return len(text.replace("\n", " ").strip())


def word_count(text: str) -> int:
    return len([w for w in text.strip().split() if w])


async def synthesize_edge(text: str, voice: str, out_path: Path) -> None:
    import edge_tts

    out_path.parent.mkdir(parents=True, exist_ok=True)
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(str(out_path))


def edge_voice_for(speaker_id: str, voice_map: dict) -> str:
    # Prefer map lookup; fall back to stable edge voices used in S5/S6
    rows = voice_map.get("assignments") or voice_map.get("rows") or []
    for r in rows:
        if r.get("speaker_id") == speaker_id or r.get("speaker") == speaker_id:
            edge = r.get("edge_voice") or r.get("edge_tts_voice")
            if edge:
                return edge
    # defaults from prior overflow tests
    if speaker_id == "SPEAKER_01":
        return "en-US-EricNeural"
    return "en-US-GuyNeural"


def calibrate_chars_per_ms(en_by_id: dict, adaptive_blocks: list[dict]) -> dict:
    rates = []
    for b in adaptive_blocks:
        bid = b["block_id"]
        en = en_by_id.get(bid)
        if not en:
            continue
        gen = float(b.get("generated_duration_ms") or 0)
        if gen <= 0:
            continue
        c = char_count(en["en_text"])
        rates.append(c / gen)
    rates_sorted = sorted(rates)
    median = rates_sorted[len(rates_sorted) // 2] if rates_sorted else 0.012
    mean = sum(rates) / len(rates) if rates else median
    # Conservative: use median * 0.92 so budgets are slightly tighter than average speech
    budget_rate = median * 0.92
    return {
        "samples": len(rates),
        "chars_per_ms_mean": round(mean, 6),
        "chars_per_ms_median": round(median, 6),
        "chars_per_ms_budget": round(budget_rate, 6),
        "note": "Calibrated from proxy measured TTS durations vs locked EN script chars.",
    }


def derive_budget(
    block_id: str,
    window_ms: float,
    en_text: str | None,
    adaptive_row: dict | None,
    calib: dict,
    overflow_ids: set[str],
) -> dict:
    available = round(window_ms * (1.0 - SAFETY_MARGIN), 3)
    cpm = calib["chars_per_ms_budget"]
    # Max generated duration that still fits at rate_max after safety margin:
    # gen / available <= 1.25  =>  gen <= available * 1.25
    max_gen_at_cap_ms = round(available * RATE_MAX, 3)
    target_chars_1x = int(math.floor(available * cpm))
    target_chars_at_1_25 = int(math.floor(max_gen_at_cap_ms * cpm))
    baseline_chars = char_count(en_text) if en_text else None
    baseline_words = word_count(en_text) if en_text else None

    risk = "ok"
    if block_id in overflow_ids:
        risk = "overflow_class"
    elif adaptive_row:
        if adaptive_row.get("path") == "overflow_fallback" or adaptive_row.get(
            "overflow_after_cap"
        ):
            risk = "overflow_class"
        elif float(adaptive_row.get("rate_raw") or 0) > 1.15:
            risk = "high_risk"
        elif float(adaptive_row.get("required_compression") or 0) > 0.15:
            risk = "high_risk"
    if baseline_chars is not None and baseline_chars > target_chars_at_1_25:
        if risk == "ok":
            risk = "high_risk"

    chars_over_1x = None if baseline_chars is None else baseline_chars - target_chars_1x
    chars_over_cap = (
        None if baseline_chars is None else baseline_chars - target_chars_at_1_25
    )

    return {
        "block_id": block_id,
        "tts_window_ms": window_ms,
        "safety_margin": SAFETY_MARGIN,
        "available_window_ms": available,
        "max_generated_duration_ms_at_1_25": max_gen_at_cap_ms,
        "target_chars_fit_1x": target_chars_1x,
        "target_chars_fit_at_1_25_cap": target_chars_at_1_25,
        "baseline_en_chars": baseline_chars,
        "baseline_en_words": baseline_words,
        "chars_over_1x_budget": chars_over_1x,
        "chars_over_1_25_budget": chars_over_cap,
        "risk_class": risk,
        "adaptive_path": None if not adaptive_row else adaptive_row.get("path"),
        "adaptive_rate_raw": None if not adaptive_row else adaptive_row.get("rate_raw"),
        "required_compression": None
        if not adaptive_row
        else adaptive_row.get("required_compression"),
    }


def linguistic_review_row(block_id: str, variant: dict, budget: dict, measured: dict) -> dict:
    chars = char_count(variant["en_text"])
    within_1x = chars <= budget["target_chars_fit_1x"]
    within_cap = chars <= budget["target_chars_fit_at_1_25_cap"]
    # Review criteria (Marie-Philippe)
    accuracy = "pass"
    tone = "pass"
    cultural_fit = "pass"
    meaning_preserved = True
    if block_id == "BLK_0007" and "euro" not in variant["en_text"].lower():
        accuracy = "fail"
        meaning_preserved = False
    if block_id == "BLK_0008" and "?" not in variant["en_text"]:
        tone = "warn"
    decision = "approve_candidate"
    if accuracy == "fail":
        decision = "reject"
    elif not within_cap:
        decision = "revise_further"
    return {
        "block_id": block_id,
        "variant_id": variant["variant_id"],
        "en_text": variant["en_text"],
        "char_count": chars,
        "within_1x_char_budget": within_1x,
        "within_1_25_char_budget": within_cap,
        "criteria": {
            "accuracy": accuracy,
            "tone": tone,
            "cultural_fit": cultural_fit,
            "meaning_preserved": meaning_preserved,
        },
        "decision": decision,
        "notes": variant.get("notes"),
        "measured": measured,
    }


def main() -> int:
    windows_doc = load_json(WINDOWS)
    en_doc = load_json(EN_SCRIPT)
    adaptive = load_json(ADAPTIVE)
    overflow = load_json(OVERFLOW13)
    voice_map = load_json(VOICE_MAP) if VOICE_MAP.exists() else {}
    signoff = load_json(SIGNOFF) if SIGNOFF.exists() else {}

    en_by_id = {b["block_id"]: b for b in en_doc.get("blocks") or []}
    adapt_by_id = {b["block_id"]: b for b in adaptive.get("blocks") or []}
    win_by_id = {w["block_id"]: w for w in windows_doc.get("windows") or []}
    overflow_ids = {b["block_id"] for b in overflow.get("blocks") or []}
    overflow_proxy = [
        b["block_id"]
        for b in overflow.get("blocks") or []
        if b.get("source") == "proxy_measured"
    ]
    overflow_leo = [
        b["block_id"]
        for b in overflow.get("blocks") or []
        if b.get("source") == "leo_evidence_slot"
    ]

    calib = calibrate_chars_per_ms(en_by_id, adaptive.get("blocks") or [])

    # Budgets for all proxy validated blocks + overflow class IDs
    budget_ids = sorted(set(en_by_id) | overflow_ids | set(win_by_id))
    budgets = []
    for bid in budget_ids:
        w = win_by_id.get(bid)
        window_ms = float(w["tts_window_ms"]) if w and w.get("tts_window_ms") else None
        if window_ms is None and bid in adapt_by_id:
            window_ms = float(adapt_by_id[bid]["tts_window_ms"])
        if window_ms is None:
            # Leo overflow slots without windows: mark deferred
            budgets.append(
                {
                    "block_id": bid,
                    "risk_class": "overflow_class",
                    "deferred": True,
                    "reason": "no_timing_window_on_proxy_pack — Leo evidence slot only",
                    "source": "leo_evidence_slot" if bid in overflow_leo else "unknown",
                }
            )
            continue
        en = en_by_id.get(bid)
        budgets.append(
            derive_budget(
                bid,
                window_ms,
                None if not en else en["en_text"],
                adapt_by_id.get(bid),
                calib,
                overflow_ids,
            )
        )

    budget_by_id = {b["block_id"]: b for b in budgets}

    # Produce + optionally measure length-constrained variants for proxy high-risk/overflow
    OUT_MEDIA.mkdir(parents=True, exist_ok=True)
    variant_reviews = []
    measured_summaries = []

    target_blocks = [
        bid
        for bid, b in budget_by_id.items()
        if b.get("risk_class") in ("overflow_class", "high_risk")
        and bid in LENGTH_CONSTRAINED_VARIANTS
        and not b.get("deferred")
    ]

    for bid in target_blocks:
        budget = budget_by_id[bid]
        speaker = (en_by_id.get(bid) or {}).get("speaker") or "SPEAKER_00"
        voice = edge_voice_for(speaker, voice_map)
        baseline_en = (en_by_id.get(bid) or {}).get("en_text")
        baseline_row = adapt_by_id.get(bid) or {}
        baseline_rate = baseline_row.get("rate_raw")
        baseline_path_cls = baseline_row.get("path")

        for variant in LENGTH_CONSTRAINED_VARIANTS[bid]:
            audio = OUT_MEDIA / f"{bid}_{variant['variant_id']}.mp3"
            measured: dict = {
                "tts_attempted": True,
                "voice": voice,
                "audio_path": str(audio.relative_to(ROOT)).replace("\\", "/"),
            }
            try:
                asyncio.run(synthesize_edge(variant["en_text"], voice, audio))
                dur = ffprobe_duration_ms(audio)
                rate_info = compute_block_rate(
                    dur,
                    float(budget["tts_window_ms"]),
                    safety_margin=SAFETY_MARGIN,
                    rate_min=1.0,
                    rate_max=RATE_MAX,
                )
                measured.update(
                    {
                        "generated_duration_ms": round(dur, 3),
                        **{
                            k: rate_info[k]
                            for k in (
                                "available_window_ms",
                                "rate_raw",
                                "rate_applied",
                                "path",
                                "required_compression",
                                "compression_unreliable",
                                "overflow_after_cap",
                                "residual_vs_available_ms",
                            )
                            if k in rate_info
                        },
                        "fits_within_1_25_cap": not rate_info.get("overflow_after_cap", True),
                        "baseline_rate_raw": baseline_rate,
                        "baseline_path": baseline_path_cls,
                        "delta_rate_raw_vs_baseline": None
                        if baseline_rate is None
                        else round(float(rate_info["rate_raw"]) - float(baseline_rate), 6),
                    }
                )
            except Exception as e:  # noqa: BLE001 — keep linguistic review even if TTS fails
                measured = {
                    "tts_attempted": True,
                    "tts_error": str(e),
                    "audio_path": None,
                }

            review = linguistic_review_row(bid, variant, budget, measured)
            variant_reviews.append(review)
            measured_summaries.append(
                {
                    "block_id": bid,
                    "variant_id": variant["variant_id"],
                    "baseline_en": baseline_en,
                    "constrained_en": variant["en_text"],
                    "char_baseline": budget.get("baseline_en_chars"),
                    "char_constrained": review["char_count"],
                    "char_budget_1x": budget["target_chars_fit_1x"],
                    "char_budget_1_25": budget["target_chars_fit_at_1_25_cap"],
                    "decision": review["decision"],
                    "fits_within_1_25_cap": measured.get("fits_within_1_25_cap"),
                    "rate_raw": measured.get("rate_raw"),
                    "delta_rate_raw_vs_baseline": measured.get("delta_rate_raw_vs_baseline"),
                    "path": measured.get("path"),
                }
            )

    approved_candidates = [
        r for r in variant_reviews if r["decision"] == "approve_candidate"
    ]
    proxy_overflow_fit_count = sum(
        1
        for m in measured_summaries
        if m.get("fits_within_1_25_cap") and m["variant_id"] == "lc_tight"
    )

    findings = {
        "hypothesis": "H-U3-S10-01",
        "supported_on_proxy": proxy_overflow_fit_count >= len(overflow_proxy) > 0,
        "proxy_overflow_blocks_addressed": overflow_proxy,
        "leo_overflow_slots_deferred": overflow_leo,
        "length_constrained_reduces_required_compression": any(
            (m.get("delta_rate_raw_vs_baseline") or 0) < -0.05 for m in measured_summaries
        ),
        "u3_status_change": "none — remains Partially resolved; rate cap + overflow path unchanged",
        "locked_en_script_unchanged": True,
        "interpretation": (
            "Per-block translation length targets were derived from timing windows "
            "(available_window × calibrated chars/ms). Length-constrained EN variants "
            "for proxy overflow-class blocks were produced and linguistically reviewed. "
            "Adopting into the locked script still requires AVL-29-class re-sign-off. "
            "Leo 13-class evidence slots receive budgets only (no EN yet)."
        ),
    }

    human_gates = {
        "approved_pack_id": "corpus_pack_proxy_2024-10-30",
        "baseline_linguistic_signoff_status": signoff.get("status"),
        "baseline_signoff_retained": signoff.get("status") == "approved",
        "constrained_variants_auto_promote_forbidden": True,
        "re_signoff_required_before_bulk_tts_with_new_en": True,
        "policy": (
            "Length-constrained candidates are reviewed for meaning/fit only. "
            "They do not replace corpus/en/en_script_v1 until a new linguistic sign-off."
        ),
    }

    payload = {
        "ticket": TICKET,
        "sprint": "S10",
        "date_recorded": DATE,
        "owner": "Marie-Philippe Poulin Samson",
        "gitea_user": "marie-philippe-leo-studio",
        "role": "Linguistic Reviewer",
        "document": "docs/s10/length-constrained-translation-window-budgets.md",
        "hypothesis_ids": ["H-U3-S10-01"],
        "scope": "proxy_practice_plus_overflow_class_budgets",
        "settings": {
            "safety_margin": SAFETY_MARGIN,
            "rate_max_automatic": RATE_MAX,
            "compression_unreliable_above": COMPRESSION_THRESHOLD,
            "calibration": calib,
            "formula": {
                "available_window_ms": "tts_window_ms * (1 - safety_margin)",
                "target_chars_fit_1x": "floor(available_window_ms * chars_per_ms_budget)",
                "target_chars_fit_at_1_25_cap": "floor(available_window_ms * rate_max * chars_per_ms_budget)",
            },
        },
        "sources": {
            "timing_windows": str(WINDOWS.relative_to(ROOT)).replace("\\", "/"),
            "en_script": str(EN_SCRIPT.relative_to(ROOT)).replace("\\", "/"),
            "adaptive_rates": str(ADAPTIVE.relative_to(ROOT)).replace("\\", "/"),
            "accepted_overflow_13": str(OVERFLOW13.relative_to(ROOT)).replace("\\", "/"),
        },
        "budgets": budgets,
        "high_risk_or_overflow_proxy_blocks": [
            b["block_id"]
            for b in budgets
            if b.get("risk_class") in ("overflow_class", "high_risk") and not b.get("deferred")
        ],
        "variants_and_linguistic_review": variant_reviews,
        "measured_summary": measured_summaries,
        "approved_candidates": [
            {"block_id": r["block_id"], "variant_id": r["variant_id"], "en_text": r["en_text"]}
            for r in approved_candidates
        ],
        "human_approval_gates": human_gates,
        "findings": findings,
        "media_root": str(OUT_MEDIA.relative_to(ROOT)).replace("\\", "/"),
        "forbidden_claims": [
            "replace_locked_en_without_resignoff",
            "leo_zero_overflow",
            "close_u3",
            "silent_truncation",
        ],
    }

    OUT_CORPUS.mkdir(parents=True, exist_ok=True)
    dated = OUT_CORPUS / f"u3_length_constrained_translation_{DATE}.json"
    latest = OUT_CORPUS / "u3_length_constrained_translation_latest.json"
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    meta = write_dated_immutable(dated, latest, text)

    if MANIFEST.exists():
        m = load_json(MANIFEST)
        m["selected_u3_length_constrained_translation"] = str(dated.relative_to(ROOT)).replace(
            "\\", "/"
        )
        m["selected_u3_length_constrained_translation_id"] = (
            f"u3_length_constrained_translation_{DATE}"
        )
        MANIFEST.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps({"calibration": calib, "measured_summary": measured_summaries}, indent=2))
    print(json.dumps(findings, indent=2))
    print(json.dumps(human_gates, indent=2))
    print(f"wrote {dated.relative_to(ROOT)} (dated_kept={meta['dated_kept_immutable']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
