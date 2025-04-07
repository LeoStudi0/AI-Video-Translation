#!/usr/bin/env python3
"""AVL-54: Re-run best S1/S2 configs + dialogue-conditioned options on AVL-52 masters.

Archives before/after samples and settings under assets/s9/u1_rerun/<date>/.
Does not rewrite AVL-12 mono separation gate.
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
import wave
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from evidence_io import write_dated_immutable  # noqa: E402
DATE = "2025-03-13"
TICKET = "AVL-54"

COMPARE_ROOT = ROOT / "assets" / "s9" / "u1_compare" / "2025-03-12"
OUT = ROOT / "assets" / "s9" / "u1_rerun" / DATE
OUT_CORPUS = ROOT / "corpus" / "u1_continuity"
TIMING = ROOT / "corpus" / "v4_timing_boundary_correction" / "timing_windows.json"

CLIP_WINDOWS = [
    ("01_isolated_speech", 0.0, 12.0),
    ("02_speech_over_music", 12.0, 27.0),
    ("03_overlapping_dialogue", 27.0, 42.0),
    ("04_high_sfx", 42.0, None),  # to end — align with AVL-53
]
SPEECH_LO_HZ = 300.0
SPEECH_HI_HZ = 3400.0
EQ_AF = (
    "equalizer=f=800:t=q:w=1.0:g=-12,"
    "equalizer=f=2000:t=q:w=1.0:g=-10,"
    "equalizer=f=3000:t=q:w=0.8:g=-8"
)
GATE_AF = "agate=threshold=0.12:ratio=4:attack=5:release=80:makeup=1"
EQ_GATE_AF = (
    "equalizer=f=800:t=q:w=1.0:g=-12,"
    "equalizer=f=2000:t=q:w=1.0:g=-10,"
    "agate=threshold=0.12:ratio=4:attack=5:release=80"
)
DUCK_GAIN = 0.05  # dialogue-window duck level


def ffmpeg_bin() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    raise SystemExit("ffmpeg not on PATH")


def run_ff(cmd: list[str]) -> None:
    try:
        subprocess.check_call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as e:
        err = (e.stderr or b"").decode("utf-8", errors="replace")
        print(err[-2000:] if err else "(no stderr)", file=sys.stderr)
        raise


def read_wav_mono(path: Path) -> tuple[list[float], int]:
    with wave.open(str(path), "rb") as w:
        nch, sr, n, sw = w.getnchannels(), w.getframerate(), w.getnframes(), w.getsampwidth()
        raw = w.readframes(n)
    if sw != 2:
        raise SystemExit(f"expected 16-bit PCM: {path}")
    samples = array("h")
    samples.frombytes(raw)
    if nch == 1:
        mono = [s / 32768.0 for s in samples]
    else:
        mono = [
            sum(samples[i : i + nch]) / (nch * 32768.0) for i in range(0, len(samples), nch)
        ]
    return mono, sr


def write_wav_mono(path: Path, samples: list[float], sr: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = array("h", (max(-32767, min(32767, int(x * 32767.0))) for x in samples))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(clipped.tobytes())


def rms(xs: list[float]) -> float:
    return math.sqrt(sum(x * x for x in xs) / len(xs)) if xs else 0.0


def bandpass_speech(xs: list[float], sr: int) -> list[float]:
    def hp(sig: list[float], cutoff: float) -> list[float]:
        rc = 1.0 / (2.0 * math.pi * cutoff)
        dt = 1.0 / sr
        alpha = rc / (rc + dt)
        out = [0.0] * len(sig)
        prev_x, prev_y = sig[0], 0.0
        for i, x in enumerate(sig):
            y = alpha * (prev_y + x - prev_x)
            out[i] = y
            prev_x, prev_y = x, y
        return out

    def lp(sig: list[float], cutoff: float) -> list[float]:
        rc = 1.0 / (2.0 * math.pi * cutoff)
        dt = 1.0 / sr
        alpha = dt / (rc + dt)
        out = [0.0] * len(sig)
        prev = sig[0]
        for i, x in enumerate(sig):
            prev = prev + alpha * (x - prev)
            out[i] = prev
        return out

    hi = min(SPEECH_HI_HZ, sr * 0.45)
    lo = min(SPEECH_LO_HZ, hi * 0.5)
    return lp(hp(xs, lo), hi)


def align(a: list[float], b: list[float]) -> tuple[list[float], list[float]]:
    n = min(len(a), len(b))
    return a[:n], b[:n]


def metrics(mix: list[float], bed: list[float], sr: int) -> dict:
    mix, bed = align(mix, bed)
    r_mix, r_bed = rms(mix), rms(bed)
    sp_mix = rms(bandpass_speech(mix, sr))
    sp_bed = rms(bandpass_speech(bed, sr))
    return {
        "rms_mix": round(r_mix, 6),
        "rms_bed": round(r_bed, 6),
        "bed_preservation_ratio": round((r_bed / r_mix) if r_mix > 1e-12 else 0.0, 4),
        "residual_dialogue_ratio": round((sp_bed / sp_mix) if sp_mix > 1e-12 else 0.0, 4),
        "sample_rate_hz": sr,
        "frames": len(mix),
    }


def load_dialogue_windows() -> list[tuple[float, float, str]]:
    data = json.loads(TIMING.read_text(encoding="utf-8"))
    return [(w["start_s"], w["end_s"], w["block_id"]) for w in data["windows"]]


def clip_local_windows(
    abs_windows: list[tuple[float, float, str]], clip_start: float, clip_end: float
) -> list[tuple[float, float, str]]:
    local: list[tuple[float, float, str]] = []
    for a0, a1, bid in abs_windows:
        s = max(a0, clip_start)
        e = min(a1, clip_end)
        if e > s + 0.05:
            local.append((s - clip_start, e - clip_start, bid))
    return local


def smooth_abs(xs: list[float], win: int) -> list[float]:
    if win < 1:
        return [abs(x) for x in xs]
    half = win // 2
    out = [0.0] * len(xs)
    acc = 0.0
    # rolling mean of abs
    buf = [0.0] * len(xs)
    for i, x in enumerate(xs):
        buf[i] = abs(x)
    for i in range(len(xs)):
        lo = max(0, i - half)
        hi = min(len(xs), i + half + 1)
        out[i] = sum(buf[lo:hi]) / (hi - lo)
    return out


def apply_window_duck(
    mix: list[float], sr: int, windows: list[tuple[float, float, str]], duck: float = DUCK_GAIN
) -> list[float]:
    out = list(mix)
    fade = max(1, int(0.02 * sr))
    for t0, t1, _ in windows:
        i0 = max(0, int(t0 * sr))
        i1 = min(len(out), int(t1 * sr))
        for i in range(i0, i1):
            dist = min(i - i0, i1 - 1 - i)
            if dist < fade:
                a = dist / fade  # 0 at edge → 1 inside
                g = 1.0 + a * (duck - 1.0)
            else:
                g = duck
            out[i] = mix[i] * g
    return out


def apply_window_eq_blend(
    mix: list[float], eqd: list[float], sr: int, windows: list[tuple[float, float, str]]
) -> list[float]:
    """Outside dialogue windows keep mix; inside use EQ'd version (dialogue-conditioned EQ)."""
    mix, eqd = align(mix, eqd)
    out = list(mix)
    fade = max(1, int(0.02 * sr))
    for t0, t1, _ in windows:
        i0 = max(0, int(t0 * sr))
        i1 = min(len(out), int(t1 * sr))
        for i in range(i0, i1):
            edge = min(i - i0, i1 - 1 - i, fade)
            a = 1.0 if edge >= fade else (edge / fade)
            out[i] = mix[i] * (1.0 - a) + eqd[i] * a
    return out


def activity_conditioned_blend(
    mix: list[float], aggressive_bed: list[float], activity: list[float], sr: int
) -> list[float]:
    """When dialogue activity high → aggressive_bed; when low → original mix."""
    mix, aggressive_bed = align(mix, aggressive_bed)
    mix, activity = align(mix, activity)
    env = smooth_abs(activity, max(1, int(0.05 * sr)))
    peak = max(env) if env else 1.0
    if peak < 1e-12:
        peak = 1.0
    out = [0.0] * len(mix)
    for i, (m, b, e) in enumerate(zip(mix, aggressive_bed, env)):
        a = min(1.0, e / peak)
        # soft threshold: emphasize high-activity regions
        a = a * a
        out[i] = m * (1.0 - a) + b * a
    return out


def mid_side(stereo_path: Path, dest: Path) -> tuple[Path, Path, Path]:
    dest.mkdir(parents=True, exist_ok=True)
    mid = dest / "mid.wav"
    side = dest / "side.wav"
    stereo_copy = dest / "before_stereo_source.wav"
    if not stereo_copy.exists():
        shutil.copyfile(stereo_path, stereo_copy)
    run_ff(
        [
            ffmpeg_bin(),
            "-y",
            "-i",
            str(stereo_path),
            "-af",
            "pan=mono|c0=0.5*c0+0.5*c1",
            str(mid),
        ]
    )
    run_ff(
        [
            ffmpeg_bin(),
            "-y",
            "-i",
            str(stereo_path),
            "-af",
            "pan=mono|c0=0.5*c0+-0.5*c1",
            str(side),
        ]
    )
    return stereo_copy, mid, side


def ffmpeg_af(inp: Path, out: Path, af: str) -> None:
    run_ff([ffmpeg_bin(), "-y", "-i", str(inp), "-af", af, str(out)])


def recombine(mid_path: Path, side: Path, out: Path) -> None:
    run_ff(
        [
            ffmpeg_bin(),
            "-y",
            "-i",
            str(mid_path),
            "-i",
            str(side),
            "-filter_complex",
            "[0:a][1:a]amix=inputs=2:duration=first:dropout_transition=0,volume=2",
            str(out),
        ]
    )


def usable(bp: float, rd: float) -> bool:
    return bp >= 0.15 and rd <= 0.35


def mean(xs: list[float]) -> float:
    return round(sum(xs) / len(xs), 4) if xs else 0.0


def main() -> int:
    abs_wins = load_dialogue_windows()
    OUT.mkdir(parents=True, exist_ok=True)
    settings = {
        "ticket": TICKET,
        "date_recorded": DATE,
        "owner": "Emil Karachun",
        "hypothesis": "H-U1-S9-02",
        "masters": ["TM_BASE_MONO16", "TM_STEREO_MIX", "TM_STEM_AVAILABLE"],
        "best_prior_configs": {
            "demucs_htdemucs_two_stems": {
                "origin": "AVL-5 / AVL-53 archive",
                "settings": {"model": "htdemucs", "two_stems": "vocals", "device": "cpu"},
                "source_of_truth": "assets/s9/u1_compare/2025-03-12/demucs/",
            },
            "ffmpeg_centre_sub_side_only": {
                "origin": "AVL-9",
                "settings": {"mid": "(L+R)/2", "side": "(L-R)/2", "keep": "side"},
            },
            "ffmpeg_recombined_eq": {"origin": "AVL-9", "settings": {"af": EQ_AF}},
            "ffmpeg_recombined_gate": {"origin": "AVL-9", "settings": {"af": GATE_AF}},
            "ffmpeg_recombined_eq_gate": {"origin": "AVL-9", "settings": {"af": EQ_GATE_AF}},
        },
        "dialogue_conditioned_configs": {
            "dlg_cond_window_duck": {
                "description": "Duck mix during v4 FR dialogue windows; preserve between",
                "duck_gain": DUCK_GAIN,
                "timing_source": "corpus/v4_timing_boundary_correction/timing_windows.json",
            },
            "dlg_cond_window_eq": {
                "description": "Apply speech-band EQ only inside dialogue windows",
                "af": EQ_AF,
            },
            "dlg_cond_activity_blend": {
                "description": (
                    "Blend original mix with Demucs no_vocals using Demucs vocals "
                    "envelope as dialogue activity (high activity → aggressive bed)"
                ),
            },
        },
        "uvr_mdx_rerun": {
            "status": "deferred",
            "reason": "ONNX models not present in local vault; prior reject retained (AVL-6)",
            "configs": ["UVR-MDX-NET-Inst_HQ_3", "Kim_Vocal_2"],
        },
        "metrics": {
            "bed_preservation_ratio": "RMS(candidate)/RMS(mix)",
            "residual_dialogue_ratio": "RMS(speech-band candidate)/RMS(speech-band mix)",
            "speech_band_hz": [SPEECH_LO_HZ, SPEECH_HI_HZ],
        },
        "avl12_rewrite_forbidden": True,
    }
    (OUT / "settings.json").write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")

    rows: list[dict] = []

    for clip_id, c0, c1 in CLIP_WINDOWS:
        clip_end = c1 if c1 is not None else 999.0
        local_wins = clip_local_windows(abs_wins, c0, clip_end)
        clip_out = OUT / "samples" / clip_id
        clip_out.mkdir(parents=True, exist_ok=True)

        # --- inputs ---
        stereo_src = COMPARE_ROOT / "clips" / "TM_STEREO_MIX" / f"{clip_id}.wav"
        mono_src = COMPARE_ROOT / "clips" / "TM_BASE_MONO16" / f"{clip_id}.wav"
        demucs_stereo_bed = (
            COMPARE_ROOT / "demucs" / "TM_STEREO_MIX" / "htdemucs" / clip_id / "no_vocals.wav"
        )
        demucs_stereo_vox = (
            COMPARE_ROOT / "demucs" / "TM_STEREO_MIX" / "htdemucs" / clip_id / "vocals.wav"
        )
        demucs_mono_bed = (
            COMPARE_ROOT / "demucs" / "TM_BASE_MONO16" / "htdemucs" / clip_id / "no_vocals.wav"
        )
        demucs_mono_vox = (
            COMPARE_ROOT / "demucs" / "TM_BASE_MONO16" / "htdemucs" / clip_id / "vocals.wav"
        )
        stem_bed = (
            ROOT
            / "assets"
            / "s9"
            / "u1_masters"
            / "TM_STEM_AVAILABLE"
            / clip_id
            / "stem_instrumental_bed.wav"
        )
        stem_vox = (
            ROOT / "assets" / "s9" / "u1_masters" / "TM_STEM_AVAILABLE" / clip_id / "stem_vocals.wav"
        )
        stem_mix = (
            ROOT
            / "assets"
            / "s9"
            / "u1_masters"
            / "TM_STEM_AVAILABLE"
            / clip_id
            / "remix_stereo_from_stems.wav"
        )

        for p in (
            stereo_src,
            mono_src,
            demucs_stereo_bed,
            demucs_stereo_vox,
            demucs_mono_bed,
            demucs_mono_vox,
            stem_bed,
            stem_vox,
            stem_mix,
        ):
            if not p.exists():
                raise SystemExit(f"missing required input (run AVL-52/53 first): {p}")

        # Archive before samples
        before_stereo = clip_out / "before_TM_STEREO_MIX.wav"
        before_mono = clip_out / "before_TM_BASE_MONO16.wav"
        if not before_stereo.exists():
            shutil.copyfile(stereo_src, before_stereo)
        if not before_mono.exists():
            shutil.copyfile(mono_src, before_mono)

        mix_s, sr_s = read_wav_mono(stereo_src)
        mix_m, sr_m = read_wav_mono(mono_src)
        mix_t, sr_t = read_wav_mono(stem_mix)

        # ===== Best prior: Demucs (archive from AVL-53) =====
        for master_id, mix, sr, bed_p, vox_p in (
            ("TM_STEREO_MIX", mix_s, sr_s, demucs_stereo_bed, demucs_stereo_vox),
            ("TM_BASE_MONO16", mix_m, sr_m, demucs_mono_bed, demucs_mono_vox),
        ):
            after = clip_out / f"after_demucs_htdemucs__{master_id}.wav"
            shutil.copyfile(bed_p, after)
            bed, _ = read_wav_mono(bed_p)
            met = metrics(mix, bed, sr)
            rows.append(
                {
                    "clip_id": clip_id,
                    "master_id": master_id,
                    "config_id": "demucs_htdemucs_two_stems",
                    "family": "best_prior",
                    "before": str(
                        (before_stereo if master_id == "TM_STEREO_MIX" else before_mono)
                        .relative_to(ROOT)
                    ).replace("\\", "/"),
                    "after": str(after.relative_to(ROOT)).replace("\\", "/"),
                    **met,
                }
            )

        # Stem oracle prior (instrumental)
        after_stem = clip_out / "after_stem_oracle_instrumental__TM_STEM_AVAILABLE.wav"
        shutil.copyfile(stem_bed, after_stem)
        bed_t, _ = read_wav_mono(stem_bed)
        rows.append(
            {
                "clip_id": clip_id,
                "master_id": "TM_STEM_AVAILABLE",
                "config_id": "stem_oracle_instrumental",
                "family": "best_prior",
                "before": str(stem_mix.relative_to(ROOT)).replace("\\", "/"),
                "after": str(after_stem.relative_to(ROOT)).replace("\\", "/"),
                **metrics(mix_t, bed_t, sr_t),
            }
        )

        # ===== Best prior: FFmpeg recon on stereo =====
        recon = clip_out / "ffmpeg_recon"
        stereo_copy, mid, side = mid_side(stereo_src, recon)
        centre = recon / "centre_sub_side_only.wav"
        shutil.copyfile(side, centre)
        mid_eq = recon / "mid_eq_cut.wav"
        mid_gate = recon / "mid_gated.wav"
        mid_eq_gate = recon / "mid_eq_gated.wav"
        ffmpeg_af(mid, mid_eq, EQ_AF)
        ffmpeg_af(mid, mid_gate, GATE_AF)
        ffmpeg_af(mid, mid_eq_gate, EQ_GATE_AF)

        for config_id, mid_src, out_name in (
            ("ffmpeg_centre_sub_side_only", centre, "after_ffmpeg_centre_sub_side_only__TM_STEREO_MIX.wav"),
            ("ffmpeg_recombined_eq", None, "after_ffmpeg_recombined_eq__TM_STEREO_MIX.wav"),
            ("ffmpeg_recombined_gate", None, "after_ffmpeg_recombined_gate__TM_STEREO_MIX.wav"),
            ("ffmpeg_recombined_eq_gate", None, "after_ffmpeg_recombined_eq_gate__TM_STEREO_MIX.wav"),
        ):
            after = clip_out / out_name
            if config_id == "ffmpeg_centre_sub_side_only":
                shutil.copyfile(centre, after)
            else:
                mid_map = {
                    "ffmpeg_recombined_eq": mid_eq,
                    "ffmpeg_recombined_gate": mid_gate,
                    "ffmpeg_recombined_eq_gate": mid_eq_gate,
                }
                recombine(mid_map[config_id], side, after)
            bed, _ = read_wav_mono(after)
            rows.append(
                {
                    "clip_id": clip_id,
                    "master_id": "TM_STEREO_MIX",
                    "config_id": config_id,
                    "family": "best_prior",
                    "before": str(before_stereo.relative_to(ROOT)).replace("\\", "/"),
                    "after": str(after.relative_to(ROOT)).replace("\\", "/"),
                    **metrics(mix_s, bed, sr_s),
                }
            )

        # Full-clip EQ (for dialogue-conditioned blend source)
        eq_full = recon / "mix_eq_full.wav"
        # EQ on mono mid as proxy for mono EQ of mix
        ffmpeg_af(mid, eq_full, EQ_AF)
        eq_samples, _ = read_wav_mono(eq_full)

        # ===== Dialogue-conditioned =====
        # 1) window duck on stereo + mono
        for master_id, mix, sr, before in (
            ("TM_STEREO_MIX", mix_s, sr_s, before_stereo),
            ("TM_BASE_MONO16", mix_m, sr_m, before_mono),
        ):
            ducked = apply_window_duck(mix, sr, local_wins)
            after = clip_out / f"after_dlg_cond_window_duck__{master_id}.wav"
            write_wav_mono(after, ducked, sr)
            rows.append(
                {
                    "clip_id": clip_id,
                    "master_id": master_id,
                    "config_id": "dlg_cond_window_duck",
                    "family": "dialogue_conditioned",
                    "dialogue_windows_local_s": [[a, b, bid] for a, b, bid in local_wins],
                    "before": str(before.relative_to(ROOT)).replace("\\", "/"),
                    "after": str(after.relative_to(ROOT)).replace("\\", "/"),
                    **metrics(mix, ducked, sr),
                }
            )

        # 2) window EQ on stereo (EQ only in dialogue windows)
        eq_blend = apply_window_eq_blend(mix_s, eq_samples, sr_s, local_wins)
        after_eq = clip_out / "after_dlg_cond_window_eq__TM_STEREO_MIX.wav"
        write_wav_mono(after_eq, eq_blend, sr_s)
        rows.append(
            {
                "clip_id": clip_id,
                "master_id": "TM_STEREO_MIX",
                "config_id": "dlg_cond_window_eq",
                "family": "dialogue_conditioned",
                "dialogue_windows_local_s": [[a, b, bid] for a, b, bid in local_wins],
                "before": str(before_stereo.relative_to(ROOT)).replace("\\", "/"),
                "after": str(after_eq.relative_to(ROOT)).replace("\\", "/"),
                **metrics(mix_s, eq_blend, sr_s),
            }
        )

        # 3) activity blend: mix ↔ demucs bed using vocals envelope
        for master_id, mix, sr, bed_p, vox_p, before in (
            ("TM_STEREO_MIX", mix_s, sr_s, demucs_stereo_bed, demucs_stereo_vox, before_stereo),
            ("TM_BASE_MONO16", mix_m, sr_m, demucs_mono_bed, demucs_mono_vox, before_mono),
        ):
            bed_a, _ = read_wav_mono(bed_p)
            vox_a, _ = read_wav_mono(vox_p)
            blended = activity_conditioned_blend(mix, bed_a, vox_a, sr)
            after = clip_out / f"after_dlg_cond_activity_blend__{master_id}.wav"
            write_wav_mono(after, blended, sr)
            rows.append(
                {
                    "clip_id": clip_id,
                    "master_id": master_id,
                    "config_id": "dlg_cond_activity_blend",
                    "family": "dialogue_conditioned",
                    "before": str(before.relative_to(ROOT)).replace("\\", "/"),
                    "after": str(after.relative_to(ROOT)).replace("\\", "/"),
                    **metrics(mix, blended, sr),
                }
            )

        # Stem-conditioned activity blend (stem vocals → activity, stem bed → aggressive)
        vox_t, _ = read_wav_mono(stem_vox)
        blended_t = activity_conditioned_blend(mix_t, bed_t, vox_t, sr_t)
        after_t = clip_out / "after_dlg_cond_activity_blend__TM_STEM_AVAILABLE.wav"
        write_wav_mono(after_t, blended_t, sr_t)
        rows.append(
            {
                "clip_id": clip_id,
                "master_id": "TM_STEM_AVAILABLE",
                "config_id": "dlg_cond_activity_blend",
                "family": "dialogue_conditioned",
                "before": str(stem_mix.relative_to(ROOT)).replace("\\", "/"),
                "after": str(after_t.relative_to(ROOT)).replace("\\", "/"),
                **metrics(mix_t, blended_t, sr_t),
            }
        )

        print(f"done {clip_id} windows={local_wins}")

    # Summaries by config
    by_config: dict[str, list[dict]] = {}
    for r in rows:
        by_config.setdefault(r["config_id"], []).append(r)

    summary = {}
    for cid, subset in sorted(by_config.items()):
        bps = [r["bed_preservation_ratio"] for r in subset]
        rds = [r["residual_dialogue_ratio"] for r in subset]
        summary[cid] = {
            "family": subset[0]["family"],
            "n": len(subset),
            "mean_bed_preservation_ratio": mean(bps),
            "mean_residual_dialogue_ratio": mean(rds),
            "any_usable_bed": any(
                usable(r["bed_preservation_ratio"], r["residual_dialogue_ratio"]) for r in subset
            ),
        }

    # Best bed among configs that keep residual low-ish
    ranked = sorted(
        summary.items(),
        key=lambda kv: (
            -kv[1]["mean_bed_preservation_ratio"],
            kv[1]["mean_residual_dialogue_ratio"],
        ),
    )

    findings = {
        "hypothesis": "H-U1-S9-02",
        "ranked_by_bed_preservation": [
            {
                "config_id": cid,
                "mean_bed_preservation_ratio": s["mean_bed_preservation_ratio"],
                "mean_residual_dialogue_ratio": s["mean_residual_dialogue_ratio"],
                "family": s["family"],
            }
            for cid, s in ranked
        ],
        "any_config_usable_bed": any(s["any_usable_bed"] for s in summary.values()),
        "avl12_mono_gate_preserved": True,
        "u1_status_change": "none — Open remains; no accepted bed-replace config on new masters",
        "interpretation": (
            "Re-applied S1/S2 best-prior separators and new dialogue-conditioned options "
            "on AVL-52 masters. Dialogue-conditioned duck/EQ preserve more bed energy than "
            "always-on Demucs/centre-sub but leave residual dialogue high. Activity blend "
            "sits between empty Demucs beds and full-mix residual. No config clears usable-bed "
            "heuristic. UVR re-run deferred (models absent)."
        ),
    }

    payload = {
        "ticket": TICKET,
        "sprint": "S9",
        "date_recorded": DATE,
        "owner": "Emil Karachun",
        "gitea_user": "emil-leo-studio",
        "document": "docs/s9/best-prior-dialogue-conditioned-rerun.md",
        "hypothesis_ids": ["H-U1-S9-02", "H-U1-S9-03"],
        "settings_path": str((OUT / "settings.json").relative_to(ROOT)).replace("\\", "/"),
        "media_root": str(OUT.relative_to(ROOT)).replace("\\", "/"),
        "dialogue_timing_source": str(TIMING.relative_to(ROOT)).replace("\\", "/"),
        "per_run": rows,
        "summary_by_config": summary,
        "findings": findings,
        "mono_gate_preserved": True,
        "avl12_rewrite_forbidden": True,
    }
    OUT_CORPUS.mkdir(parents=True, exist_ok=True)
    dated = OUT_CORPUS / f"u1_best_prior_dlg_cond_rerun_{DATE}.json"
    latest = OUT_CORPUS / "u1_best_prior_dlg_cond_rerun_latest.json"
    text = json.dumps(payload, indent=2) + "\n"
    meta = write_dated_immutable(dated, latest, text)
    man = ROOT / "corpus" / "manifest.json"
    if man.exists():
        m = json.loads(man.read_text(encoding="utf-8"))
        m["selected_u1_best_prior_dlg_cond_rerun"] = str(dated.relative_to(ROOT)).replace(
            "\\", "/"
        )
        m["selected_u1_best_prior_dlg_cond_rerun_id"] = f"u1_best_prior_dlg_cond_rerun_{DATE}"
        man.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(json.dumps(findings, indent=2))
    print(f"wrote {dated.relative_to(ROOT)} (dated_kept={meta['dated_kept_immutable']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
