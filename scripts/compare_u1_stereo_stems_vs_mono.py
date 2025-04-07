#!/usr/bin/env python3
"""AVL-53: Compare Demucs separation on stereo / stem-available vs mono 16 kHz baseline.

Measures bed preservation vs residual dialogue on AVL-52 masters (H-U1-S9-01).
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
DATE = "2025-03-12"
TICKET = "AVL-53"

MASTERS = ROOT / "corpus" / "u1_continuity" / "u1_test_masters_latest.json"
OUT_MEDIA = ROOT / "assets" / "s9" / "u1_compare" / DATE
OUT_CORPUS = ROOT / "corpus" / "u1_continuity"
CLIP_WINDOWS = [
    ("01_isolated_speech", 0.0, 12.0),
    ("02_speech_over_music", 12.0, 27.0),
    ("03_overlapping_dialogue", 27.0, 42.0),
    ("04_high_sfx", 42.0, None),  # to end
]
SPEECH_LO_HZ = 300.0
SPEECH_HI_HZ = 3400.0


def ffprobe_duration(path: Path) -> float:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(path),
    ]
    out = subprocess.check_output(cmd, text=True).strip()
    return float(out)


def ffmpeg_cut(src: Path, dest: Path, start: float, end: float | None) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{start:.3f}", "-i", str(src)]
    if end is not None:
        cmd += ["-t", f"{max(0.05, end - start):.3f}"]
    cmd += ["-c:a", "pcm_s16le", str(dest)]
    subprocess.check_call(cmd)


def read_wav_mono(path: Path) -> tuple[list[float], int]:
    with wave.open(str(path), "rb") as w:
        nch = w.getnchannels()
        sr = w.getframerate()
        n = w.getnframes()
        sw = w.getsampwidth()
        raw = w.readframes(n)
    if sw != 2:
        raise SystemExit(f"expected 16-bit PCM: {path}")
    samples = array("h")
    samples.frombytes(raw)
    if nch == 1:
        mono = [s / 32768.0 for s in samples]
    else:
        mono = []
        for i in range(0, len(samples), nch):
            frame = samples[i : i + nch]
            mono.append(sum(frame) / (len(frame) * 32768.0))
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
    if not xs:
        return 0.0
    return math.sqrt(sum(x * x for x in xs) / len(xs))


def bandpass_speech(xs: list[float], sr: int) -> list[float]:
    """Simple one-pole cascade bandpass (300–3400 Hz) for residual-dialogue proxy."""
    if sr <= 0 or not xs:
        return xs
    # High-pass then low-pass (approximate Butterworth-ish RC filters)
    def one_pole_hp(sig: list[float], cutoff: float) -> list[float]:
        rc = 1.0 / (2.0 * math.pi * cutoff)
        dt = 1.0 / sr
        alpha = rc / (rc + dt)
        out = [0.0] * len(sig)
        prev_x = sig[0]
        prev_y = 0.0
        for i, x in enumerate(sig):
            y = alpha * (prev_y + x - prev_x)
            out[i] = y
            prev_x, prev_y = x, y
        return out

    def one_pole_lp(sig: list[float], cutoff: float) -> list[float]:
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
    return one_pole_lp(one_pole_hp(xs, lo), hi)


def align_pair(a: list[float], b: list[float]) -> tuple[list[float], list[float]]:
    n = min(len(a), len(b))
    return a[:n], b[:n]


def corr_abs(a: list[float], b: list[float]) -> float:
    a, b = align_pair(a, b)
    if not a:
        return 0.0
    ma = sum(a) / len(a)
    mb = sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = math.sqrt(sum((x - ma) ** 2 for x in a))
    db = math.sqrt(sum((y - mb) ** 2 for y in b))
    if da < 1e-12 or db < 1e-12:
        return 0.0
    return abs(num / (da * db))


def metrics(mix: list[float], bed: list[float], vocals: list[float], sr: int) -> dict:
    mix, bed = align_pair(mix, bed)
    mix, vocals = align_pair(mix, vocals)
    bed, vocals = align_pair(bed, vocals)
    r_mix = rms(mix)
    r_bed = rms(bed)
    r_vox = rms(vocals)
    sp_mix = rms(bandpass_speech(mix, sr))
    sp_bed = rms(bandpass_speech(bed, sr))
    bed_preservation = (r_bed / r_mix) if r_mix > 1e-12 else 0.0
    residual_dialogue = (sp_bed / sp_mix) if sp_mix > 1e-12 else 0.0
    return {
        "rms_mix": round(r_mix, 6),
        "rms_bed": round(r_bed, 6),
        "rms_vocals": round(r_vox, 6),
        "bed_preservation_ratio": round(bed_preservation, 4),
        "residual_dialogue_ratio": round(residual_dialogue, 4),
        "bed_vs_vocals_corr_abs": round(corr_abs(bed, vocals), 4),
        "speech_band_hz": [SPEECH_LO_HZ, SPEECH_HI_HZ],
        "sample_rate_hz": sr,
        "frames": len(mix),
    }


def run_demucs(inputs: list[Path], out_root: Path) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable,
        "-m",
        "demucs",
        "-n",
        "htdemucs",
        "-o",
        str(out_root),
        "--two-stems",
        "vocals",
        *[str(p) for p in inputs],
    ]
    print(" ".join(cmd), flush=True)
    rc = subprocess.call(cmd)
    if rc != 0:
        raise SystemExit(f"demucs failed rc={rc}")


def demucs_stems_for(clip_wav: Path, demucs_out: Path) -> tuple[Path, Path]:
    # demucs writes <out>/htdemucs/<stemname>/{vocals,no_vocals}.wav
    stem = clip_wav.stem
    base = demucs_out / "htdemucs" / stem
    vocals = base / "vocals.wav"
    bed = base / "no_vocals.wav"
    if not vocals.exists() or not bed.exists():
        raise SystemExit(f"missing demucs stems under {base}")
    return vocals, bed


def mean(vals: list[float]) -> float:
    return round(sum(vals) / len(vals), 4) if vals else 0.0


def main() -> int:
    if not MASTERS.exists():
        print(f"Missing masters registry: {MASTERS}", file=sys.stderr)
        return 1
    reg = json.loads(MASTERS.read_text(encoding="utf-8"))
    by_id = {m["master_id"]: m for m in reg["masters"]}
    mono = ROOT / by_id["TM_BASE_MONO16"]["path"]
    stereo = ROOT / by_id["TM_STEREO_MIX"]["path"]
    stem_root = ROOT / by_id["TM_STEM_AVAILABLE"]["path"]
    for p in (mono, stereo, stem_root):
        if not p.exists():
            print(f"Missing master path: {p}", file=sys.stderr)
            return 1

    dur_mono = ffprobe_duration(mono)
    dur_stereo = ffprobe_duration(stereo)
    print(f"masters duration mono={dur_mono:.3f}s stereo={dur_stereo:.3f}s")

    clips_mono_dir = OUT_MEDIA / "clips" / "TM_BASE_MONO16"
    clips_stereo_dir = OUT_MEDIA / "clips" / "TM_STEREO_MIX"
    demucs_mono = OUT_MEDIA / "demucs" / "TM_BASE_MONO16"
    demucs_stereo = OUT_MEDIA / "demucs" / "TM_STEREO_MIX"

    mono_inputs: list[Path] = []
    stereo_inputs: list[Path] = []
    for clip_id, start, end in CLIP_WINDOWS:
        end_m = end if end is not None else dur_mono
        end_s = end if end is not None else dur_stereo
        m_out = clips_mono_dir / f"{clip_id}.wav"
        s_out = clips_stereo_dir / f"{clip_id}.wav"
        if not m_out.exists():
            ffmpeg_cut(mono, m_out, start, end_m)
        if not s_out.exists():
            ffmpeg_cut(stereo, s_out, start, end_s)
        mono_inputs.append(m_out)
        stereo_inputs.append(s_out)

    # Run demucs if any stem missing
    need_mono = any(
        not (demucs_mono / "htdemucs" / p.stem / "no_vocals.wav").exists() for p in mono_inputs
    )
    need_stereo = any(
        not (demucs_stereo / "htdemucs" / p.stem / "no_vocals.wav").exists() for p in stereo_inputs
    )
    if need_mono:
        run_demucs(mono_inputs, demucs_mono)
    else:
        print("reuse existing mono demucs outputs")
    if need_stereo:
        run_demucs(stereo_inputs, demucs_stereo)
    else:
        print("reuse existing stereo demucs outputs")

    rows: list[dict] = []
    listen_dir = OUT_MEDIA / "listen"
    listen_dir.mkdir(parents=True, exist_ok=True)

    for clip_id, start, end in CLIP_WINDOWS:
        # --- mono baseline (fresh demucs on TM_BASE_MONO16 cut) ---
        m_clip = clips_mono_dir / f"{clip_id}.wav"
        m_vox, m_bed = demucs_stems_for(m_clip, demucs_mono)
        mix_m, sr_m = read_wav_mono(m_clip)
        bed_m, _ = read_wav_mono(m_bed)
        vox_m, _ = read_wav_mono(m_vox)
        met_m = metrics(mix_m, bed_m, vox_m, sr_m)
        rows.append(
            {
                "clip_id": clip_id,
                "master_id": "TM_BASE_MONO16",
                "class": "leo_shaped_baseline",
                "method": "demucs_htdemucs_two_stems",
                "mix": str(m_clip.relative_to(ROOT)).replace("\\", "/"),
                "vocals": str(m_vox.relative_to(ROOT)).replace("\\", "/"),
                "bed": str(m_bed.relative_to(ROOT)).replace("\\", "/"),
                "window_s": [start, end],
                **met_m,
            }
        )

        # --- stereo mix (fresh demucs on TM_STEREO_MIX cut) ---
        s_clip = clips_stereo_dir / f"{clip_id}.wav"
        s_vox, s_bed = demucs_stems_for(s_clip, demucs_stereo)
        mix_s, sr_s = read_wav_mono(s_clip)
        bed_s, _ = read_wav_mono(s_bed)
        vox_s, _ = read_wav_mono(s_vox)
        met_s = metrics(mix_s, bed_s, vox_s, sr_s)
        rows.append(
            {
                "clip_id": clip_id,
                "master_id": "TM_STEREO_MIX",
                "class": "stereo_mixed_no_stems",
                "method": "demucs_htdemucs_two_stems",
                "mix": str(s_clip.relative_to(ROOT)).replace("\\", "/"),
                "vocals": str(s_vox.relative_to(ROOT)).replace("\\", "/"),
                "bed": str(s_bed.relative_to(ROOT)).replace("\\", "/"),
                "window_s": [start, end],
                **met_s,
            }
        )

        # --- stem-available oracle (instrumental as bed; no re-separation) ---
        stem_dir = stem_root / clip_id
        st_vox = stem_dir / "stem_vocals.wav"
        st_bed = stem_dir / "stem_instrumental_bed.wav"
        st_mix = stem_dir / "remix_stereo_from_stems.wav"
        if not st_vox.exists() or not st_bed.exists() or not st_mix.exists():
            raise SystemExit(f"missing stem pack for {clip_id}")
        mix_t, sr_t = read_wav_mono(st_mix)
        bed_t, _ = read_wav_mono(st_bed)
        vox_t, _ = read_wav_mono(st_vox)
        met_t = metrics(mix_t, bed_t, vox_t, sr_t)
        rows.append(
            {
                "clip_id": clip_id,
                "master_id": "TM_STEM_AVAILABLE",
                "class": "stem_available_estimated",
                "method": "oracle_instrumental_stem_no_reseparation",
                "mix": str(st_mix.relative_to(ROOT)).replace("\\", "/"),
                "vocals": str(st_vox.relative_to(ROOT)).replace("\\", "/"),
                "bed": str(st_bed.relative_to(ROOT)).replace("\\", "/"),
                "window_s": [start, end],
                "stem_origin_note": "Demucs estimates from S1 (algorithmic; not production stems)",
                **met_t,
            }
        )

        # Copy listen refs (bed only) for QC
        for label, src in (
            ("mono_bed", m_bed),
            ("stereo_bed", s_bed),
            ("stem_bed", st_bed),
        ):
            dest = listen_dir / f"{clip_id}__{label}.wav"
            if not dest.exists():
                shutil.copyfile(src, dest)

    # Aggregate by master
    summary = {}
    for mid in ("TM_BASE_MONO16", "TM_STEREO_MIX", "TM_STEM_AVAILABLE"):
        subset = [r for r in rows if r["master_id"] == mid]
        summary[mid] = {
            "n_clips": len(subset),
            "mean_bed_preservation_ratio": mean([r["bed_preservation_ratio"] for r in subset]),
            "mean_residual_dialogue_ratio": mean([r["residual_dialogue_ratio"] for r in subset]),
            "mean_bed_vs_vocals_corr_abs": mean([r["bed_vs_vocals_corr_abs"] for r in subset]),
            "clips": {r["clip_id"]: {
                "bed_preservation_ratio": r["bed_preservation_ratio"],
                "residual_dialogue_ratio": r["residual_dialogue_ratio"],
            } for r in subset},
        }

    mono_bp = summary["TM_BASE_MONO16"]["mean_bed_preservation_ratio"]
    stereo_bp = summary["TM_STEREO_MIX"]["mean_bed_preservation_ratio"]
    stem_bp = summary["TM_STEM_AVAILABLE"]["mean_bed_preservation_ratio"]
    mono_rd = summary["TM_BASE_MONO16"]["mean_residual_dialogue_ratio"]
    stereo_rd = summary["TM_STEREO_MIX"]["mean_residual_dialogue_ratio"]
    stem_rd = summary["TM_STEM_AVAILABLE"]["mean_residual_dialogue_ratio"]

    # Verdict for H-U1-S9-01 (honest; do not reverse mono gate)
    stereo_better_bed = stereo_bp > mono_bp + 0.05
    stem_better_bed = stem_bp > mono_bp + 0.05
    # "usable bed" heuristic: preservation not near-empty AND residual not near-full speech
    def usable(bp: float, rd: float) -> bool:
        return bp >= 0.15 and rd <= 0.35

    findings = {
        "hypothesis": "H-U1-S9-01",
        "stereo_vs_mono_bed_delta": round(stereo_bp - mono_bp, 4),
        "stem_vs_mono_bed_delta": round(stem_bp - mono_bp, 4),
        "stereo_vs_mono_residual_delta": round(stereo_rd - mono_rd, 4),
        "stem_vs_mono_residual_delta": round(stem_rd - mono_rd, 4),
        "stereo_improves_bed_vs_mono": stereo_better_bed,
        "stem_improves_bed_vs_mono": stem_better_bed,
        "usable_bed_heuristic": {
            "TM_BASE_MONO16": usable(mono_bp, mono_rd),
            "TM_STEREO_MIX": usable(stereo_bp, stereo_rd),
            "TM_STEM_AVAILABLE": usable(stem_bp, stem_rd),
            "rule": "bed_preservation>=0.15 AND residual_dialogue<=0.35",
        },
        "avl12_mono_gate_preserved": True,
        "u1_status_change": "none — Open remains for mono class; stereo/stem deltas logged for continuity only",
        "interpretation": (
            "Controlled Demucs comparison on AVL-52 masters. "
            "Stereo/stem classes may change bed/residual ratios relative to mono 16 kHz baseline; "
            "any Partial claim applies only to the new material class (H-U1-S9-03). "
            "TM_STEM_AVAILABLE beds are algorithmic estimates, not production M&E."
        ),
    }

    payload = {
        "ticket": TICKET,
        "sprint": "S9",
        "date_recorded": DATE,
        "owner": "Emil Karachun",
        "gitea_user": "emil-leo-studio",
        "document": "docs/s9/stereo-stems-vs-mono-baseline.md",
        "hypothesis_ids": ["H-U1-S9-01", "H-U1-S9-03"],
        "method": {
            "separator": "demucs htdemucs --two-stems vocals",
            "mono_stereo": "fresh separation on C1–C4 cuts from TM_BASE_MONO16 / TM_STEREO_MIX",
            "stem_available": "oracle instrumental stem (no re-separation)",
            "bed_preservation_ratio": "RMS(bed) / RMS(mix)",
            "residual_dialogue_ratio": "RMS(speech-band bed) / RMS(speech-band mix); band 300–3400 Hz",
            "clip_windows_s": [[c[0], c[1], c[2]] for c in CLIP_WINDOWS],
        },
        "masters_registry": "corpus/u1_continuity/u1_test_masters_latest.json",
        "media_root": str(OUT_MEDIA.relative_to(ROOT)).replace("\\", "/"),
        "per_clip": rows,
        "summary_by_master": summary,
        "findings": findings,
        "mono_gate_preserved": True,
        "avl12_rewrite_forbidden": True,
    }

    OUT_CORPUS.mkdir(parents=True, exist_ok=True)
    dated = OUT_CORPUS / f"u1_stereo_stems_vs_mono_{DATE}.json"
    latest = OUT_CORPUS / "u1_stereo_stems_vs_mono_latest.json"
    text = json.dumps(payload, indent=2) + "\n"
    meta = write_dated_immutable(dated, latest, text)
    man = ROOT / "corpus" / "manifest.json"
    if man.exists():
        m = json.loads(man.read_text(encoding="utf-8"))
        m["selected_u1_stereo_stems_vs_mono"] = str(dated.relative_to(ROOT)).replace("\\", "/")
        m["selected_u1_stereo_stems_vs_mono_id"] = f"u1_stereo_stems_vs_mono_{DATE}"
        man.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(json.dumps(findings, indent=2))
    print(f"wrote {dated.relative_to(ROOT)} (dated_kept={meta['dated_kept_immutable']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
