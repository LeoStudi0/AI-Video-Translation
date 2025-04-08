#!/usr/bin/env python3
"""AVL-57: Speaker reference embeddings + dialect prompts vs validated corpus.

Measures correction delta vs project HITL baseline (speaker/text errors).
Keeps human approval gates (pack lock + AVL-29). Does not close U2.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from evidence_io import write_dated_immutable  # noqa: E402

DATE = "2025-04-08"
TICKET = "AVL-57"
OUT_CORPUS = ROOT / "corpus" / "u2_continuity"
OUT_MEDIA = ROOT / "assets" / "s10" / "u2_embeddings_dialect" / DATE
PROXY = ROOT / "assets" / "source" / "proxy_fr_youtube_short_story.mp4"
PREPARED = ROOT / "assets" / "s3" / "asr" / "whisper_local_diarize" / "primary_pass_v1" / "source_mono_16k.wav"
GOLD_SEGS = ROOT / "corpus" / "v4_timing_boundary_correction" / "segments.json"
LANG_CORR = ROOT / "corpus" / "v2_language_correction" / "language_corrections.json"
SPLIT_LOG = ROOT / "corpus" / "v3_speaker_split_correction" / "split_reassign_log.json"
MANIFEST = ROOT / "corpus" / "manifest.json"
SIGNOFF = ROOT / "corpus" / "en" / "linguistic_signoff_2024-11-20.json"
TTS_LOCK = ROOT / "corpus" / "TTS_RULE_LOCK.md"

WHISPER_MODEL = "small"
LANGUAGE = "fr"
BEAM_SIZE = 5

# Honest: proxy is FR learner narrative, not verified joual — register/context prompt
DIALECT_PROMPT = (
    "Transcription en français (registre québécois / français canadien possible). "
    "Noms propres: Lucas. Contexte bancaire: euros, virement, banquier. "
    "Orthographe française standard."
)

# Enrollment windows from validated corpus (HITL gold)
REF_ENROLL = {
    "SPEAKER_00": ("BLK_0001", 4.22, 13.88),
    "SPEAKER_01": ("BLK_0007", 51.02, 56.32),
}


def which_ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if not exe:
        raise SystemExit("ffmpeg not on PATH")
    return exe


def ensure_wav(ffmpeg: str) -> Path:
    OUT_MEDIA.mkdir(parents=True, exist_ok=True)
    dest = OUT_MEDIA / "source_mono_16k.wav"
    if dest.exists():
        return dest
    if PREPARED.exists():
        shutil.copyfile(PREPARED, dest)
        return dest
    if not PROXY.exists():
        raise SystemExit(f"missing source {PROXY}")
    subprocess.check_call(
        [
            ffmpeg,
            "-y",
            "-i",
            str(PROXY),
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-acodec",
            "pcm_s16le",
            str(dest),
        ]
    )
    return dest


def load_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        assert wf.getnchannels() == 1 and wf.getsampwidth() == 2 and wf.getframerate() == 16000
        pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16)
    return pcm.astype(np.float32) / 32768.0


def mfcc_embed(chunk: np.ndarray, sr: int = 16000) -> np.ndarray:
    import librosa

    if chunk.size < int(sr * 0.2):
        return np.zeros(40, dtype=np.float32)
    mfcc = librosa.feature.mfcc(y=chunk, sr=sr, n_mfcc=20)
    return np.concatenate([mfcc.mean(axis=1), mfcc.std(axis=1)]).astype(np.float32)


def normalize_text(s: str) -> str:
    s = s.lower().strip()
    s = s.replace("’", "'")
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"[^\w\sàâäéèêëïîôùûüç'\-]", "", s, flags=re.IGNORECASE)
    return s.strip()


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            ins, delete, sub = cur[j - 1] + 1, prev[j] + 1, prev[j - 1] + (ca != cb)
            cur.append(min(ins, delete, sub))
        prev = cur
    return prev[-1]


def cer(hyp: str, ref: str) -> float:
    h, r = normalize_text(hyp), normalize_text(ref)
    if not r:
        return 0.0 if not h else 1.0
    return levenshtein(h, r) / max(1, len(r))


def transcribe(wav_path: Path, initial_prompt: str | None) -> tuple[list[dict], dict]:
    from faster_whisper import WhisperModel

    model = WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8")
    kwargs: dict = {
        "language": LANGUAGE,
        "beam_size": BEAM_SIZE,
        "vad_filter": True,
        "word_timestamps": True,
    }
    if initial_prompt:
        kwargs["initial_prompt"] = initial_prompt
    segments_iter, info = model.transcribe(str(wav_path), **kwargs)
    segments: list[dict] = []
    for i, seg in enumerate(segments_iter, start=1):
        segments.append(
            {
                "id": i,
                "start": round(float(seg.start), 3),
                "end": round(float(seg.end), 3),
                "text": (seg.text or "").strip(),
            }
        )
    meta = {
        "language": info.language,
        "language_probability": round(float(info.language_probability), 4),
        "duration": round(float(info.duration), 3),
        "initial_prompt": initial_prompt,
    }
    return segments, meta


def diarize_unconstrained(wav_path: Path, segments: list[dict]) -> list[dict]:
    from sklearn.cluster import AgglomerativeClustering

    if not segments:
        return []
    audio = load_wav(wav_path)
    embeds = []
    for seg in segments:
        s = int(max(0.0, float(seg["start"])) * 16000)
        e = int(min(len(audio) / 16000.0, float(seg["end"])) * 16000)
        embeds.append(mfcc_embed(audio[s:e]))
    X = np.stack(embeds, axis=0)
    n = len(segments)
    if n == 1:
        labels = [0]
    else:
        norms = np.linalg.norm(X, axis=1, keepdims=True) + 1e-8
        Xn = X / norms
        best_labels = [0] * n
        best_score = -1.0
        for k in range(1, min(4, n) + 1):
            if k == 1:
                labels_k = np.zeros(n, dtype=int)
                score = 0.0
            else:
                labels_k = AgglomerativeClustering(
                    n_clusters=k, metric="cosine", linkage="average"
                ).fit_predict(Xn)
                score = 0.0
                pairs = 0
                for a in range(n):
                    for b in range(a + 1, n):
                        if labels_k[a] != labels_k[b]:
                            score += 1.0 - float(np.dot(Xn[a], Xn[b]))
                            pairs += 1
                score = score / pairs if pairs else 0.0
            if k == 1 or (score > 0.12 and score >= best_score):
                best_score = score
                best_labels = labels_k.tolist()
        labels = best_labels
    out = []
    for seg, lab in zip(segments, labels):
        row = dict(seg)
        row["speaker"] = f"SPEAKER_{int(lab):02d}"
        out.append(row)
    return out


def build_reference_embeddings(wav_path: Path) -> dict[str, np.ndarray]:
    audio = load_wav(wav_path)
    refs: dict[str, np.ndarray] = {}
    for spk, (_bid, t0, t1) in REF_ENROLL.items():
        s = int(t0 * 16000)
        e = int(min(len(audio), t1 * 16000))
        refs[spk] = mfcc_embed(audio[s:e])
    return refs


def diarize_with_references(
    wav_path: Path, segments: list[dict], refs: dict[str, np.ndarray]
) -> list[dict]:
    """Assign each segment to nearest enrolled speaker reference (cosine)."""
    audio = load_wav(wav_path)
    ref_names = list(refs.keys())
    R = np.stack([refs[n] for n in ref_names], axis=0)
    Rn = R / (np.linalg.norm(R, axis=1, keepdims=True) + 1e-8)
    out = []
    for seg in segments:
        s = int(max(0.0, float(seg["start"])) * 16000)
        e = int(min(len(audio) / 16000.0, float(seg["end"])) * 16000)
        emb = mfcc_embed(audio[s:e])
        en = emb / (np.linalg.norm(emb) + 1e-8)
        sims = Rn @ en
        best = int(np.argmax(sims))
        row = dict(seg)
        row["speaker"] = ref_names[best]
        row["speaker_ref_cosine"] = round(float(sims[best]), 4)
        out.append(row)
    return out


def overlap(a0: float, a1: float, b0: float, b1: float) -> float:
    return max(0.0, min(a1, b1) - max(a0, b0))


def align_to_gold(pred: list[dict], gold: list[dict]) -> list[dict]:
    rows = []
    for g in gold:
        g0, g1 = float(g["start_s"]), float(g["end_s"])
        overlapping = []
        for p in pred:
            ov = overlap(g0, g1, float(p["start"]), float(p["end"]))
            if ov > 0.15:
                overlapping.append((ov, p))
        overlapping.sort(key=lambda x: -x[0])
        if overlapping:
            text = " ".join(p["text"] for _, p in overlapping).strip()
            # speaker: majority of overlap-weighted votes
            votes: dict[str, float] = {}
            for ov, p in overlapping:
                sp = p.get("speaker") or "UNKNOWN"
                votes[sp] = votes.get(sp, 0.0) + ov
            speaker = max(votes.items(), key=lambda kv: kv[1])[0]
        else:
            text = ""
            speaker = "MISSING"
        rows.append(
            {
                "block_id": g["id"],
                "gold_speaker": g["speaker"],
                "gold_text": g["text"],
                "pred_speaker": speaker,
                "pred_text": text,
                "speaker_match": speaker == g["speaker"],
                "cer": round(cer(text, g["text"]), 4),
            }
        )
    return rows


def mean(xs: list[float]) -> float:
    return round(sum(xs) / len(xs), 4) if xs else 0.0


def count_known_text_flags(aligned: list[dict]) -> dict:
    """Proxy-known correction classes from AVL-21 baseline."""
    flags = {
        "luca_not_lucas": 0,
        "numeral_spacing_miss": 0,
        "habituelles_not_habituels": 0,
        "banquiers_plural": 0,
    }
    for row in aligned:
        t = normalize_text(row["pred_text"])
        if "luca" in t and "lucas" not in t:
            flags["luca_not_lucas"] += 1
        if "1050" in t.replace(" ", "") or re.search(r"\b1000\b", t):
            # crude: unspaced forms still present
            if "1 050" not in row["pred_text"] and "1050" in row["pred_text"].replace(" ", ""):
                flags["numeral_spacing_miss"] += 1
        if "habituelles" in t:
            flags["habituelles_not_habituels"] += 1
        if "aux banquiers" in t or "banquiers" in t:
            flags["banquiers_plural"] += 1
    return flags


def main() -> int:
    ffmpeg = which_ffmpeg()
    wav = ensure_wav(ffmpeg)
    gold = json.loads(GOLD_SEGS.read_text(encoding="utf-8"))["segments"]
    lang_corr = json.loads(LANG_CORR.read_text(encoding="utf-8"))
    split_log = json.loads(SPLIT_LOG.read_text(encoding="utf-8"))
    man = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    signoff = json.loads(SIGNOFF.read_text(encoding="utf-8")) if SIGNOFF.exists() else {}

    baseline = {
        "pack_id": man.get("approved_pack_id", "corpus_pack_proxy_2024-10-30"),
        "gold_blocks": len(gold),
        "gold_speakers": sorted({g["speaker"] for g in gold}),
        "hitl_text_corrections_v2": len(lang_corr.get("changes") or []),
        "hitl_text_classes": sorted({c.get("class") for c in (lang_corr.get("changes") or [])}),
        "hitl_speaker_ops_v3": len(split_log.get("ops") or []),
        "hitl_speaker_split_reassign_ops": sum(
            1
            for o in (split_log.get("ops") or [])
            if "split" in (o.get("action") or "") or "reassign" in (o.get("action") or "")
        ),
        "automation_primary_avl15_speakers": 1,
        "note": (
            "Project baseline = AVL-26 HITL trail on proxy (v2 text corrections + v3 speaker ops) "
            "plus AVL-15 automation (single-speaker collapse). Not Leo 270-block WER."
        ),
    }

    print("ASR pass A0 (no prompt)…", flush=True)
    segs_a0, meta_a0 = transcribe(wav, None)
    print(f"  segments={len(segs_a0)}", flush=True)
    print("ASR pass A1 (dialect/register prompt)…", flush=True)
    segs_a1, meta_a1 = transcribe(wav, DIALECT_PROMPT)
    print(f"  segments={len(segs_a1)}", flush=True)

    refs = build_reference_embeddings(wav)
    # persist ref meta
    ref_meta = {
        spk: {"enroll_block": REF_ENROLL[spk][0], "window_s": [REF_ENROLL[spk][1], REF_ENROLL[spk][2]]}
        for spk in refs
    }

    conditions = {
        "A0_baseline_no_prompt_unconstrained": {
            "family": "baseline",
            "asr": "faster-whisper/small",
            "prompt": None,
            "diarization": "mfcc_agglomerative_unconstrained",
            "segments": diarize_unconstrained(wav, segs_a0),
            "asr_meta": meta_a0,
        },
        "A1_dialect_prompt_unconstrained": {
            "family": "dialect_prompt",
            "asr": "faster-whisper/small",
            "prompt": DIALECT_PROMPT,
            "diarization": "mfcc_agglomerative_unconstrained",
            "segments": diarize_unconstrained(wav, segs_a1),
            "asr_meta": meta_a1,
        },
        "A2_no_prompt_speaker_ref_embeddings": {
            "family": "speaker_ref_embeddings",
            "asr": "faster-whisper/small",
            "prompt": None,
            "diarization": "mfcc_reference_enrollment_cosine",
            "segments": diarize_with_references(wav, segs_a0, refs),
            "asr_meta": meta_a0,
        },
        "A3_dialect_prompt_plus_speaker_ref_embeddings": {
            "family": "combined",
            "asr": "faster-whisper/small",
            "prompt": DIALECT_PROMPT,
            "diarization": "mfcc_reference_enrollment_cosine",
            "segments": diarize_with_references(wav, segs_a1, refs),
            "asr_meta": meta_a1,
        },
    }

    results = {}
    for cid, cond in conditions.items():
        aligned = align_to_gold(cond["segments"], gold)
        spk_acc = mean([1.0 if r["speaker_match"] else 0.0 for r in aligned])
        mean_cer = mean([r["cer"] for r in aligned])
        speakers_found = sorted({s.get("speaker") for s in cond["segments"]})
        # SPEAKER_01 detection on BLK_0007 specifically
        blk7 = next((r for r in aligned if r["block_id"] == "BLK_0007"), None)
        flags = count_known_text_flags(aligned)
        # Remaining text-flag count as proxy for corrections still needed
        remaining_text_flags = sum(flags.values())
        results[cid] = {
            "family": cond["family"],
            "prompt_used": bool(cond["prompt"]),
            "diarization": cond["diarization"],
            "n_asr_segments": len(cond["segments"]),
            "speakers_found": speakers_found,
            "speaker_count": len(speakers_found),
            "mean_cer_vs_gold_v4": mean_cer,
            "speaker_accuracy_vs_gold_v4": spk_acc,
            "blk0007_speaker_pred": None if not blk7 else blk7["pred_speaker"],
            "blk0007_correct_employee": bool(blk7 and blk7["speaker_match"]),
            "known_text_error_flags": flags,
            "remaining_known_text_flag_count": remaining_text_flags,
            "aligned_blocks": aligned,
            "asr_meta": cond["asr_meta"],
        }
        # archive per-condition segments
        (OUT_MEDIA / f"{cid}_segments.json").write_text(
            json.dumps(cond["segments"], indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    a0 = results["A0_baseline_no_prompt_unconstrained"]
    deltas = {}
    for cid, row in results.items():
        if cid.startswith("A0_"):
            continue
        deltas[cid] = {
            "delta_mean_cer_vs_A0": round(row["mean_cer_vs_gold_v4"] - a0["mean_cer_vs_gold_v4"], 4),
            "delta_speaker_accuracy_vs_A0": round(
                row["speaker_accuracy_vs_gold_v4"] - a0["speaker_accuracy_vs_gold_v4"], 4
            ),
            "delta_remaining_text_flags_vs_A0": (
                row["remaining_known_text_flag_count"] - a0["remaining_known_text_flag_count"]
            ),
            "blk0007_fixed_vs_A0": (
                row["blk0007_correct_employee"] and not a0["blk0007_correct_employee"]
            ),
        }

    # Hypothesis support: any condition improves speaker accuracy OR reduces CER without wrecking the other
    best_spk = max(results.items(), key=lambda kv: kv[1]["speaker_accuracy_vs_gold_v4"])
    best_cer = min(results.items(), key=lambda kv: kv[1]["mean_cer_vs_gold_v4"])
    improved_spk = best_spk[1]["speaker_accuracy_vs_gold_v4"] > a0["speaker_accuracy_vs_gold_v4"] + 0.05
    improved_text = best_cer[1]["mean_cer_vs_gold_v4"] < a0["mean_cer_vs_gold_v4"] - 0.01
    # Still need HITL if any speaker miss or CER > small threshold
    any_perfect = all(
        r["speaker_accuracy_vs_gold_v4"] >= 0.999 and r["mean_cer_vs_gold_v4"] <= 0.02
        for r in results.values()
    )

    # Verify gates still hold
    gate_check = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_tts_gate.py")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    human_gates = {
        "approved_pack_id_unchanged": man.get("approved_pack_id") == "corpus_pack_proxy_2024-10-30",
        "linguistic_signoff_status": signoff.get("status"),
        "linguistic_signoff_retained": signoff.get("status") == "approved",
        "tts_rule_lock_present": TTS_LOCK.exists(),
        "check_tts_gate_exit_code": gate_check.returncode,
        "check_tts_gate_ok": gate_check.returncode == 0,
        "policy": (
            "Automation trials must not auto-promote to validated corpus or bulk TTS. "
            "HITL pack + AVL-29 EN sign-off remain required."
        ),
    }

    findings = {
        "hypothesis": "H-U2-S10-01",
        "supported_on_proxy": bool(improved_spk or improved_text),
        "best_speaker_condition": best_spk[0],
        "best_text_condition": best_cer[0],
        "speaker_accuracy_improved_vs_A0": improved_spk,
        "text_cer_improved_vs_A0": improved_text,
        "automation_safe_without_hitl": False,  # always false for U2 on this board
        "perfect_automation": any_perfect,
        "u2_status_change": "none — remains Partially resolved; HITL gates retained",
        "interpretation": (
            "Speaker-reference MFCC embeddings and/or dialect-register prompts were trialed "
            "against the AVL-26 validated proxy corpus (v4 gold). Correction delta is reported "
            "vs A0 automation and vs HITL baseline correction counts. Human approval gates "
            "(pack lock + linguistic sign-off + check_tts_gate) remain enforced."
        ),
    }

    payload = {
        "ticket": TICKET,
        "sprint": "S10",
        "date_recorded": DATE,
        "owner": "Marie-Philippe Poulin Samson",
        "gitea_user": "marie-philippe-leo-studio",
        "role": "Linguistic Reviewer / corpus continuity",
        "document": "docs/s10/speaker-embeddings-dialect-prompts.md",
        "hypothesis_ids": ["H-U2-S10-01"],
        "scope": "proxy_practice",
        "validated_corpus_pack_id": "corpus_pack_proxy_2024-10-30",
        "gold_source": "corpus/v4_timing_boundary_correction/segments.json",
        "project_baseline": baseline,
        "settings": {
            "whisper_model": WHISPER_MODEL,
            "language": LANGUAGE,
            "beam_size": BEAM_SIZE,
            "dialect_prompt": DIALECT_PROMPT,
            "reference_enrollment": ref_meta,
            "embedding": "librosa_mfcc_mean_std_40d",
        },
        "media_root": str(OUT_MEDIA.relative_to(ROOT)).replace("\\", "/"),
        "conditions": results,
        "deltas_vs_A0": deltas,
        "human_approval_gates": human_gates,
        "findings": findings,
        "forbidden_claims": [
            "leo_270_block_reliability",
            "close_u2",
            "skip_hitl_for_bulk_tts",
            "joual_proven_on_this_proxy",
        ],
    }

    OUT_CORPUS.mkdir(parents=True, exist_ok=True)
    dated = OUT_CORPUS / f"u2_embeddings_dialect_trial_{DATE}.json"
    latest = OUT_CORPUS / "u2_embeddings_dialect_trial_latest.json"
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    meta = write_dated_immutable(dated, latest, text)

    if MANIFEST.exists():
        m = json.loads(MANIFEST.read_text(encoding="utf-8"))
        m["selected_u2_embeddings_dialect_trial"] = str(dated.relative_to(ROOT)).replace("\\", "/")
        m["selected_u2_embeddings_dialect_trial_id"] = f"u2_embeddings_dialect_trial_{DATE}"
        MANIFEST.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # summary print
    summary = {
        cid: {
            "mean_cer": r["mean_cer_vs_gold_v4"],
            "spk_acc": r["speaker_accuracy_vs_gold_v4"],
            "spk_n": r["speaker_count"],
            "blk7_ok": r["blk0007_correct_employee"],
            "text_flags": r["remaining_known_text_flag_count"],
        }
        for cid, r in results.items()
    }
    print(json.dumps(summary, indent=2))
    print(json.dumps(deltas, indent=2))
    print(json.dumps(findings, indent=2))
    print(json.dumps(human_gates, indent=2))
    print(f"wrote {dated.relative_to(ROOT)} (dated_kept={meta['dated_kept_immutable']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
