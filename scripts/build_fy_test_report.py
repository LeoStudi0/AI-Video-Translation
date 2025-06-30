#!/usr/bin/env python3
"""Generate AVL FY Test Report Word document (Google Docs outline-ready)."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from docx import Document
from docx.shared import Pt, Inches, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "closeout" / "AVL_FY_Test_Report_v1.0.docx"

# Test scenarios from Test Plan TS-01..TS-18 with honest FY outcomes
SCENARIOS = [
    {
        "id": "TS-01",
        "title": "OTS overlay on full mix",
        "area": "U1 / S0",
        "tickets": "AVL-2",
        "date": "2024-07-05",
        "result": "Pass (expected negative)",
        "summary": "EN TTS overlaid on FR bed; both voices audible. OTS-class overlay rejected for this source class.",
        "evidence": "docs/s0/ots-overlay-dual-language-failure.md; assets/s0/ots/",
    },
    {
        "id": "TS-02",
        "title": "Demucs/UVR attenuation sweep",
        "area": "U1 / S1",
        "tickets": "AVL-5, AVL-6, AVL-8",
        "date": "2024-07-30 to 2024-08-05",
        "result": "Pass (expected negative)",
        "summary": "Speech attenuated but bed unusable / residual speech. Failure modes logged (FM catalog).",
        "evidence": "docs/s1/; assets/s1/demucs/; assets/s1/uvr_mdx/",
    },
    {
        "id": "TS-03",
        "title": "FFmpeg centre-channel/EQ/gate reconstruct",
        "area": "U1 / S2",
        "tickets": "AVL-9 to AVL-13",
        "date": "2024-08-26 to 2024-09-05",
        "result": "Pass (decision recorded)",
        "summary": "No acceptable auto dialogue removal without bed damage. U1 Open; EN alternate-track path locked (AVL-12).",
        "evidence": "docs/s2/u1-decision-alternate-track.md; docs/s2/separation-pack-evidence-gate.md",
    },
    {
        "id": "TS-04",
        "title": "Primary ASR / diarize pass",
        "area": "U2 / S3",
        "tickets": "AVL-15",
        "date": "2024-09-24",
        "result": "Pass (proxy)",
        "summary": "Free local substitute (faster-whisper) used; paid gpt-4o-transcribe-diarize path blocked (no key). Proxy segments archived.",
        "evidence": "docs/s3/gpt4o-transcribe-diarize-primary-pass.md; corpus/v1_raw_asr/",
    },
    {
        "id": "TS-05",
        "title": "Québécois ASR error taxonomy",
        "area": "U2 / S3",
        "tickets": "AVL-17",
        "date": "2024-09-30",
        "result": "Pass",
        "summary": "Taxonomy shows why raw ASR is unsafe for bulk TTS without HITL correction.",
        "evidence": "docs/s3/quebecois-asr-error-taxonomy.md",
    },
    {
        "id": "TS-06",
        "title": "Corpus iterations 2–4 + FR SRT",
        "area": "U2 / S4",
        "tickets": "AVL-21 to AVL-24, AVL-26",
        "date": "2024-10-22 to 2024-10-30",
        "result": "Pass (proxy pack)",
        "summary": "v2–v4 + FR SRT on proxy; corpus pack locked. Leo ~270-block master claim deferred — pack scoped proxy.",
        "evidence": "docs/s4/corpus-pack-evidence-gate.md; corpus/v2_*; corpus/srt/",
    },
    {
        "id": "TS-07",
        "title": "Speaker table integrity",
        "area": "U2 / S4",
        "tickets": "AVL-25, AVL-26",
        "date": "2024-10-28",
        "result": "Pass (scaffold + proxy validated rows)",
        "summary": "270-row table with validated proxy rows + placeholders; not full Leo 10-speaker automation.",
        "evidence": "corpus/speaker_table/",
    },
    {
        "id": "TS-08a",
        "title": "Linguistic EN sign-off before bulk TTS",
        "area": "U3 / S5",
        "tickets": "AVL-28, AVL-29",
        "date": "2024-11-19 to 2024-11-20",
        "result": "Pass",
        "summary": "Linguistic Reviewer approved EN script/SRT for proxy pack before TTS gate unlock.",
        "evidence": "docs/s5/linguistic-reviewer-en-signoff.md; corpus/en/linguistic_signoff_2024-11-20.json",
    },
    {
        "id": "TS-08",
        "title": "Block TTS generation with lineage",
        "area": "U3 / S5",
        "tickets": "AVL-30, AVL-31",
        "date": "2024-11-21 to 2024-11-22",
        "result": "Pass (proxy + lineage)",
        "summary": "Voice map locked; clips generated with lineage (edge-tts substitute where tts-1-hd key absent).",
        "evidence": "corpus/tts/clips_lineage_264_*; assets/s5/tts/",
    },
    {
        "id": "TS-09",
        "title": "Initial overflow measurement",
        "area": "U3 / S5",
        "tickets": "AVL-32",
        "date": "2024-11-25",
        "result": "Pass",
        "summary": "Proxy overflow 2/8 (BLK_0007/0008). Do not cite historical A-07 89/264 as outcome.",
        "evidence": "docs/s5/timing-overflow-initial.md",
    },
    {
        "id": "TS-10",
        "title": "Global fixed-rate inadequacy",
        "area": "U3 / S5",
        "tickets": "AVL-32",
        "date": "2024-11-25",
        "result": "Pass (rejection recorded)",
        "summary": "Global fixed rate rejected; adaptive per-block path required.",
        "evidence": "docs/s5/timing-overflow-initial.md",
    },
    {
        "id": "TS-11",
        "title": "Adaptive rate clamp 1.0×–1.25×",
        "area": "U3 / S6",
        "tickets": "AVL-34, AVL-35",
        "date": "2024-12-10 to 2024-12-11",
        "result": "Pass",
        "summary": "Listening grid; max automatic 1.25× locked. Later reconfirmed (AVL-60).",
        "evidence": "docs/s6/adaptive-rate-algorithm.md; corpus/tts/rate_cap_lock_latest.json",
    },
    {
        "id": "TS-12",
        "title": "No silent truncation",
        "area": "U3 / S6",
        "tickets": "AVL-36, AVL-37, AVL-38",
        "date": "2024-12-12 to 2024-12-16",
        "result": "Pass",
        "summary": "silent_truncation=0 in rate log; overflow flagged not clipped quietly.",
        "evidence": "corpus/tts/block_rate_log_264_latest.json; docs/s6/timing-pack-evidence-gate.md",
    },
    {
        "id": "TS-13",
        "title": "Overflow acceptance path (13-class)",
        "area": "U3 / S6",
        "tickets": "AVL-36, AVL-37, AVL-38",
        "date": "2024-12-13 to 2024-12-16",
        "result": "Pass (Partial U3)",
        "summary": "251 within / 13 accepted overflow. U3 remains Partially resolved.",
        "evidence": "docs/s6/block-rate-log-13-overflow.md",
    },
    {
        "id": "TS-14",
        "title": "Alternate-track E2E assembly",
        "area": "System / S7",
        "tickets": "AVL-40, AVL-44",
        "date": "2025-01-14 to 2025-01-20",
        "result": "Pass (proxy ~60s)",
        "summary": "Dual-audio MP4 assembled. Leo ~17:17 deferred — not claimed.",
        "evidence": "assets/s7/assembly/alternate_track_2025-01-14/; corpus/assembly/",
    },
    {
        "id": "TS-15",
        "title": "System-only QC defect hunt",
        "area": "System / S7",
        "tickets": "AVL-41",
        "date": "2025-01-15",
        "result": "Pass (with expected findings)",
        "summary": "No hard voice/collision/gain fails. Residual FR×8 expected under alternate track; spill/abrupt joins logged.",
        "evidence": "docs/s7/system-qc-assembly.md; corpus/assembly/system_qc_2025-01-15.json",
    },
    {
        "id": "TS-16",
        "title": "Evidence / docs checklist audit",
        "area": "S8 / Close-out",
        "tickets": "AVL-46, AVL-49, AVL-50, AVL-63",
        "date": "2025-02-11 to 2025-05-06",
        "result": "Pass",
        "summary": "Checklist Present/Missing/Location; final sign-off 91/91 Present (AVL-63). Track A accepted (AVL-50).",
        "evidence": "docs/closeout/final-documentation-checklist-signoff.md",
    },
    {
        "id": "TS-17",
        "title": "U1 continuity on non-mono / stem classes",
        "area": "U1 / S9",
        "tickets": "AVL-51 to AVL-55",
        "date": "2025-03-10 to 2025-03-14",
        "result": "Pass (Open retained)",
        "summary": "Stereo/stem proxies did not clear usable bed-replace. U1 remains Open; AVL-12 mono gate preserved.",
        "evidence": "docs/s9/u1-continuity-status-update.md",
    },
    {
        "id": "TS-18",
        "title": "Duration-aware TTS on 13-overflow class",
        "area": "U3 / S10",
        "tickets": "AVL-56 to AVL-61",
        "date": "2025-04-07 to 2025-04-14",
        "result": "Pass (Partial retained)",
        "summary": "Proxy overflow pair improved under controls; 11 Leo slots deferred; rate cap 1.25× reconfirmed. U2/U3 Partial vs S4/S6.",
        "evidence": "docs/s10/u2-u3-continuity-report.md",
    },
]

GATES = [
    ("G1 / S2", "Separation pack Evidence Gate", "2024-09-05", "Pass", "AVL-13"),
    ("G2 / S4", "Corpus pack + TTS rule lock", "2024-10-30", "Pass", "AVL-26"),
    ("G3 / S6", "Timing pack + U3 Partial", "2024-12-16", "Pass", "AVL-38"),
    ("G4 / S8", "Track A package acceptance", "2025-02-17", "Accepted", "AVL-50"),
    ("G5 / Close-out entry", "Freeze bugs + checklist trail", "2025-05-05 to 2025-05-06", "Pass", "AVL-62, AVL-63"),
    ("G6 Final", "FY package Sprint Close", "2025-06-30", "Accepted", "AVL-67"),
]


def bold_row(row) -> None:
    for cell in row.cells:
        for p in cell.paragraphs:
            for r in p.runs:
                r.bold = True


def add_kv_table(doc: Document, pairs: list[tuple[str, str]]) -> None:
    t = doc.add_table(rows=len(pairs), cols=2)
    t.style = "Table Grid"
    for i, (k, v) in enumerate(pairs):
        t.rows[i].cells[0].text = k
        t.rows[i].cells[1].text = v
        for p in t.rows[i].cells[0].paragraphs:
            for r in p.runs:
                r.bold = True


def main() -> int:
    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    for i, size in [(1, 16), (2, 13), (3, 11)]:
        style = doc.styles[f"Heading {i}"]
        style.font.name = "Calibri"
        style.font.bold = True
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor(0x1B, 0x2A, 0x41)

    # --- Title / identity (H1 = Google Docs outline tab) ---
    doc.add_heading("Test Report — AVL FY Package (Project 5)", level=1)

    p = doc.add_paragraph()
    r = p.add_run(
        "AI-Driven Video Translation & Dubbing Pipeline — Formal Test Report v1.0"
    )
    r.bold = True
    r.font.size = Pt(12)

    add_kv_table(
        doc,
        [
            ("Document", "AVL FY Test Report v1.0"),
            ("Project", "AVL — leo-studio/ai-video"),
            ("Span", "1 Jul 2024 – 30 Jun 2025"),
            ("Report date", "2025-06-30"),
            ("Generated", datetime.now().strftime("%Y-%m-%d")),
            ("Related Test Plan", "Project 5 Leo Studio Test Plan v1.0 (TS-01…TS-18)"),
            ("Related Gate", "GATE G6 / Sprint Close (AVL-67)"),
            ("Technical Direction", "Olivier Gingras-Audet"),
            ("Scope note", "Proxy practice trail + evidence-aligned Leo log rows; not Leo master E2E product complete"),
        ],
    )
    doc.add_paragraph(
        "Upload to Google Docs → View → Show document outline. "
        "Left tabs come from Heading 1 (sections) and Heading 2 (each TS scenario)."
    ).runs[0].font.size = Pt(10)

    # --- 1 Executive summary ---
    doc.add_heading("1. Executive summary", level=1)
    doc.add_paragraph(
        "This report records FY experimental test outcomes for the custom French→English "
        "alternate-track dubbing pipeline. Testing followed the risk-based Test Plan "
        "(TS-01…TS-18) with Evidence Gates at S2, S4, S6, S8, and Close-out (G6)."
    )
    doc.add_paragraph(
        "Overall verdict: Test program COMPLETE for the FY proxy evidence package. "
        "GATE G6 Accepted (2025-06-30). Product uncertainties remain Open/Partial as designed — "
        "not Closed."
    )

    doc.add_heading("1.1 Provider / model execution honesty", level=2)
    doc.add_paragraph(
        "Separate planned providers from what was actually run. Do not cite GPT-4o or tts-1-hd "
        "results as Confirmed unless matching paid-provider archives exist."
    )
    t_prov = doc.add_table(rows=1, cols=3)
    t_prov.style = "Table Grid"
    t_prov.rows[0].cells[0].text = "Tier"
    t_prov.rows[0].cells[1].text = "Technology"
    t_prov.rows[0].cells[2].text = "FY status"
    bold_row(t_prov.rows[0])
    for a, b, c in [
        (
            "Actually executed",
            "faster-whisper/small + local diarize",
            "Primary ASR on proxy — archived (AVL-15)",
        ),
        (
            "Actually executed",
            "edge-tts (+ OpenAI voice-map tags as planned IDs)",
            "TTS clips/lineage on proxy — archived (AVL-31)",
        ),
        (
            "Planned / blocked",
            "gpt-4o-transcribe-diarize (~254 Leo segments)",
            "Not executed — no paid key; script retained",
        ),
        (
            "Planned / blocked",
            "OpenAI tts-1-hd (nova/sage/echo)",
            "Not executed — edge-tts substitute; lineage labels executed_backend",
        ),
        (
            "Confirmed (supported)",
            "U1 Open; U2/U3 Partial; alternate-track; no silent truncation",
            "Gates + experiment log + package acceptance",
        ),
    ]:
        row = t_prov.add_row().cells
        row[0].text = a
        row[1].text = b
        row[2].text = c

    t = doc.add_table(rows=1, cols=2)
    t.style = "Table Grid"
    t.rows[0].cells[0].text = "Uncertainty"
    t.rows[0].cells[1].text = "End-of-span status"
    bold_row(t.rows[0])
    for a, b in [
        ("U1 — Separation / reconstruction", "Open"),
        ("U2 — Québécois ASR / diarization / alignment", "Partially resolved"),
        ("U3 — Cross-lingual TTS in fixed windows", "Partially resolved"),
        ("Character generation", "Out of scope"),
    ]:
        row = t.add_row().cells
        row[0].text = a
        row[1].text = b

    # --- 2 Objectives ---
    doc.add_heading("2. Test objectives", level=1)
    for bullet in [
        "Validate experimental hypotheses with measurable pass/fail and retained negative findings.",
        "Confirm OTS tools are inadequate for mixed-audio FR documentary-style sources.",
        "Confirm deliverable path: English alternate track over original French mix when separation fails.",
        "Lock corpus/TTS and adaptive timing controls with no silent truncation.",
        "Assemble and QC a proxy dual-audio deliverable; archive evidence for GATE G6.",
    ]:
        doc.add_paragraph(bullet, style="List Bullet")

    # --- 3 Scope ---
    doc.add_heading("3. Scope and environment", level=1)
    doc.add_heading("3.1 In scope", level=2)
    for bullet in [
        "Proxy French practice media (~60s) and derived clips C1–C4",
        "Separation / ASR / corpus / TTS / adaptive timing / assembly / QC scripts",
        "Evidence Gates and continuity sprints S9–S10",
        "Close-out freeze, checklist, assumptions, uncertainty board, G6 acceptance",
    ]:
        doc.add_paragraph(bullet, style="List Bullet")

    doc.add_heading("3.2 Out of scope / deferred", level=2)
    for bullet in [
        "Character generation / lip-sync avatar product",
        "True Leo ~17:17 master end-to-end product claim",
        "Full Leo ~270-block / 10-speaker automation as demonstrated",
        "Labour-savings / costing % as experimental outcomes",
        "Drop-in arbitrary French video product",
    ]:
        doc.add_paragraph(bullet, style="List Bullet")

    doc.add_heading("3.3 Test environment", level=2)
    add_kv_table(
        doc,
        [
            ("Repo", "https://gitea.personalsoftware.space/leo-studio/ai-video"),
            ("Tag", "fy2024-2025-pipeline-v1.0"),
            ("Primary tools", "Python, FFmpeg, Whisper/local ASR, TTS (edge-tts / tts-1-hd path), Demucs/UVR trials"),
            ("Deliverable sample", "assets/s7/assembly/alternate_track_2025-01-14/proxy_en_alternate_over_fr_2025-01-14.mp4"),
            ("Regression tour", "python scripts/run_project_tour.py"),
        ],
    )

    # --- 4 Pass/fail rules ---
    doc.add_heading("4. Pass / fail rules", level=1)
    for bullet in [
        "A scenario Passes when documented criteria are met and evidence is attached.",
        "Expected negative findings (OTS overlay failure; mono separation failure) are Pass for the experimental objective when correctly observed and logged — they are not product bugs to hide.",
        "Silent truncation of overflow audio is Fail.",
        "Closing U1/U2/U3 without evidence is Forbidden.",
        "P0/P1 defects block the related Evidence Gate until fixed or formally deferred/waived.",
    ]:
        doc.add_paragraph(bullet, style="List Bullet")

    # --- 5 Evidence Gates ---
    doc.add_heading("5. Evidence Gates summary", level=1)
    gt = doc.add_table(rows=1, cols=5)
    gt.style = "Table Grid"
    for i, h in enumerate(["Gate", "Name", "Date", "Result", "Ticket"]):
        gt.rows[0].cells[i].text = h
    bold_row(gt.rows[0])
    for g in GATES:
        row = gt.add_row().cells
        for i, v in enumerate(g):
            row[i].text = v

    # --- 6 Scenario results ---
    doc.add_heading("6. Test scenario results (TS-01 … TS-18)", level=1)
    doc.add_paragraph(
        f"Coverage: {len(SCENARIOS)}/{len(SCENARIOS)} scenarios executed and recorded for FY close-out."
    )

    summary = doc.add_table(rows=1, cols=4)
    summary.style = "Table Grid"
    for i, h in enumerate(["ID", "Title", "Result", "Date"]):
        summary.rows[0].cells[i].text = h
    bold_row(summary.rows[0])
    for s in SCENARIOS:
        row = summary.add_row().cells
        row[0].text = s["id"]
        row[1].text = s["title"]
        row[2].text = s["result"]
        row[3].text = s["date"]

    for s in SCENARIOS:
        doc.add_heading(f"{s['id']} — {s['title']}", level=2)
        add_kv_table(
            doc,
            [
                ("Area", s["area"]),
                ("Tickets", s["tickets"]),
                ("Date(s)", s["date"]),
                ("Result", s["result"]),
                ("Summary", s["summary"]),
                ("Evidence", s["evidence"]),
            ],
        )

    # --- 7 System QC ---
    doc.add_heading("7. System QC summary (TS-15)", level=1)
    doc.add_paragraph(
        "Proxy assembly QC (AVL-41 / AVL-44): no hard fails for wrong voice, adjacent collision, or gain jump. "
        "Residual French under EN windows is expected under alternate-track architecture (U1 Open)."
    )
    qc = doc.add_table(rows=1, cols=3)
    qc.style = "Table Grid"
    for i, h in enumerate(["Check", "Outcome", "Blocks delivery?"]):
        qc.rows[0].cells[i].text = h
    bold_row(qc.rows[0])
    for a, b, c in [
        ("Wrong voice assignment", "0 — Pass", "No"),
        ("Adjacent block collision", "0 — Pass", "No"),
        ("Gain jump (≥6 dB)", "0 — Pass", "No"),
        ("Residual French in EN windows", "8 — Expected (alternate track)", "No"),
        ("Overflow spill / abrupt joins", "Logged — deferred polish", "No"),
    ]:
        row = qc.add_row().cells
        row[0].text = a
        row[1].text = b
        row[2].text = c

    # --- 8 Defects ---
    doc.add_heading("8. Defects and deferrals", level=1)
    doc.add_paragraph(
        "Close-out AVL-62 closed or formally deferred all remaining open Bug issues. "
        "No unresolved Critical/Show-stopper without Technical Direction waiver (waiver N/A)."
    )
    doc.add_paragraph(
        "Formally deferred examples (not freeze blockers): vault media gitignore sync; "
        "paid API key paths; Leo residual overflow slots; abrupt-join polish."
    )
    doc.add_paragraph("Register: docs/closeout/remaining-open-bugs-triage.md")

    # --- 9 Metrics ---
    doc.add_heading("9. Key measured metrics", level=1)
    mt = doc.add_table(rows=1, cols=3)
    mt.style = "Table Grid"
    for i, h in enumerate(["Metric", "Value", "Source"]):
        mt.rows[0].cells[i].text = h
    bold_row(mt.rows[0])
    for a, b, c in [
        ("Rate band (max automatic)", "1.25×", "AVL-35 / AVL-60"),
        ("Compression unreliable above", ">25% required compression", "AVL-38"),
        ("Block rate log", "251 within / 13 overflow / 0 silent truncation", "AVL-37"),
        ("Proxy initial overflow", "2/8 (BLK_0007, BLK_0008)", "AVL-32"),
        ("Final checklist", "91/91 Present", "AVL-63"),
        ("FY tag", "fy2024-2025-pipeline-v1.0", "AVL-64"),
        ("G6 decision", "Accepted", "AVL-67"),
    ]:
        row = mt.add_row().cells
        row[0].text = a
        row[1].text = b
        row[2].text = c

    # --- 10 Conclusion ---
    doc.add_heading("10. Conclusion and recommendation", level=1)
    doc.add_paragraph(
        "The FY test program demonstrates a working custom pipeline for proxy FR→EN "
        "alternate-track dubbing, with documented negative findings on OTS overlay and "
        "mixed-audio separation. Timing controls and overflow handling meet the locked rules. "
        "Uncertainties U1/U2/U3 correctly remain Open/Partial."
    )
    doc.add_paragraph(
        "Recommendation: Accept this Test Report with GATE G6 Sprint Close for the FY evidence package. "
        "Do not claim Leo master automation complete or character generation delivered."
    )

    # --- 11 Approvals ---
    doc.add_heading("11. Approvals", level=1)
    ap = doc.add_table(rows=1, cols=4)
    ap.style = "Table Grid"
    for i, h in enumerate(["Role", "Name", "Decision", "Date"]):
        ap.rows[0].cells[i].text = h
    bold_row(ap.rows[0])
    for a, b, c, d in [
        ("Technical Direction", "Olivier Gingras-Audet", "Accept FY package / G6", "2025-06-30"),
        ("Compliance / checklist", "Daphne Messier", "Checklist Complete", "2025-05-06"),
        ("QA / freeze bugs", "Emilie", "Bugs closed or deferred", "2025-05-05"),
        ("Linguistic (EN gate)", "Marie-Philippe Poulin Samson", "EN sign-off (proxy)", "2024-11-20"),
    ]:
        row = ap.add_row().cells
        row[0].text = a
        row[1].text = b
        row[2].text = c
        row[3].text = d

    doc.add_heading("12. Record location", level=1)
    doc.add_paragraph(
        "This file: docs/closeout/AVL_FY_Test_Report_v1.0.docx\n"
        "G6 acceptance: docs/closeout/fy-package-acceptance-g6.md\n"
        "Uncertainty freeze: docs/closeout/uncertainty-board-final-freeze.md\n"
        "Experiment log: docs/experiment-log.md\n"
        "Rebuild script: scripts/build_fy_test_report.py"
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
