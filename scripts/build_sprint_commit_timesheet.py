#!/usr/bin/env python3
"""Build AVL sprint/commit timesheet Word doc (Google Docs outline-ready)."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
import re
import subprocess

from docx import Document
from docx.shared import Pt, Inches, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "closeout" / "AVL_Sprint_Commit_Timesheet_S0_to_Closeout.docx"

SPRINTS = [
    ("S0", "OTS Baseline", "2024-07-01", "2024-07-12"),
    ("S1", "Separation A", "2024-07-29", "2024-08-09"),
    ("S2", "Separation B", "2024-08-26", "2024-09-06"),
    ("S3", "ASR Diarization", "2024-09-23", "2024-10-04"),
    ("S4", "Corpus Gate", "2024-10-21", "2024-11-01"),
    ("S5", "TTS Linguistic", "2024-11-18", "2024-11-29"),
    ("S6", "Adaptive Timing", "2024-12-09", "2024-12-20"),
    ("S7", "Assembly", "2025-01-13", "2025-01-24"),
    ("S8", "Evidence Pack", "2025-02-10", "2025-02-21"),
    ("S9", "U1 Continuity", "2025-03-10", "2025-03-21"),
    ("S10", "U2 U3 Continuity", "2025-04-07", "2025-04-18"),
    ("Close-out", "Close-out / GATE G6", "2025-05-05", "2025-06-30"),
]

CARD_DATES = {
    1: "2024-07-01",
    2: "2024-07-05",
    3: "2024-07-08",
    4: "2024-07-29",
    5: "2024-07-30",
    6: "2024-07-31",
    7: "2024-08-01",
    8: "2024-08-05",
    9: "2024-08-26",
    10: "2024-08-28",
    11: "2024-09-01",
    12: "2024-09-03",
    13: "2024-09-05",
    14: "2024-09-23",
    15: "2024-09-24",
    16: "2024-09-26",
    17: "2024-09-30",
    18: "2024-10-02",
    19: "2024-10-03",
    20: "2024-10-21",
    21: "2024-10-22",
    22: "2024-10-23",
    23: "2024-10-24",
    24: "2024-10-25",
    25: "2024-10-28",
    26: "2024-10-30",
    27: "2024-11-18",
    28: "2024-11-19",
    29: "2024-11-20",
    30: "2024-11-21",
    31: "2024-11-22",
    32: "2024-11-25",
    33: "2024-12-09",
    34: "2024-12-10",
    35: "2024-12-11",
    36: "2024-12-12",
    37: "2024-12-13",
    38: "2024-12-16",
    39: "2025-01-13",
    40: "2025-01-14",
    41: "2025-01-15",
    42: "2025-01-16",
    43: "2025-01-17",
    44: "2025-01-20",
    45: "2025-02-10",
    46: "2025-02-11",
    47: "2025-02-12",
    48: "2025-02-13",
    49: "2025-02-14",
    50: "2025-02-17",
    51: "2025-03-10",
    52: "2025-03-11",
    53: "2025-03-12",
    54: "2025-03-13",
    55: "2025-03-14",
    56: "2025-04-07",
    57: "2025-04-08",
    58: "2025-04-09",
    59: "2025-04-10",
    60: "2025-04-11",
    61: "2025-04-14",
    62: "2025-05-05",
    63: "2025-05-06",
    64: "2025-05-07",
    65: "2025-05-08",
    66: "2025-05-09",
    67: "2025-06-30",
}


def ticket_sprint(n: int) -> str | None:
    if 1 <= n <= 3:
        return "S0"
    if 4 <= n <= 8:
        return "S1"
    if 9 <= n <= 13:
        return "S2"
    if 14 <= n <= 19:
        return "S3"
    if 20 <= n <= 26:
        return "S4"
    if 27 <= n <= 32:
        return "S5"
    if 33 <= n <= 38:
        return "S6"
    if 39 <= n <= 44:
        return "S7"
    if 45 <= n <= 50:
        return "S8"
    if 51 <= n <= 55:
        return "S9"
    if 56 <= n <= 61:
        return "S10"
    if 62 <= n <= 67:
        return "Close-out"
    return None


def bold_cells(row) -> None:
    for cell in row.cells:
        for p in cell.paragraphs:
            for r in p.runs:
                r.bold = True


def main() -> int:
    log = subprocess.check_output(
        ["git", "log", "--pretty=format:%H|%h|%ad|%an|%ae|%s", "--date=short", "--reverse"],
        text=True,
        cwd=str(ROOT),
    ).strip().splitlines()

    commits = []
    for line in log:
        full, short, day, author, email, subject = line.split("|", 5)
        m = re.search(r"AVL-(\d+)", subject)
        ticket_n = int(m.group(1)) if m else None
        commits.append(
            {
                "full": full,
                "short": short,
                "date": day,
                "author": author,
                "email": email,
                "subject": subject,
                "ticket_n": ticket_n,
                "ticket": f"AVL-{ticket_n}" if ticket_n else None,
                "sprint": ticket_sprint(ticket_n) if ticket_n else None,
                "card_date": CARD_DATES.get(ticket_n) if ticket_n else None,
            }
        )

    by_sprint = {s[0]: [] for s in SPRINTS}
    for c in commits:
        if c["sprint"] in by_sprint:
            by_sprint[c["sprint"]].append(c)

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

    # Heading 1 entries become Google Docs left outline tabs
    doc.add_heading("AVL Project Timesheet — Commits by Sprint", level=1)

    p = doc.add_paragraph()
    run = p.add_run(
        "AI-Driven Video Translation & Dubbing Pipeline (Project 5 / AVL)"
    )
    run.bold = True
    run.font.size = Pt(12)

    meta = doc.add_paragraph()
    meta.add_run(
        f"Repository: leo-studio/ai-video\n"
        f"Span: 1 Jul 2024 – 30 Jun 2025\n"
        f"Generated: {datetime.now().strftime('%Y-%m-%d')}\n"
        f"Total commits listed: {len(commits)}\n"
        "How to get left tabs in Google Docs: File → Open → upload this .docx. "
        "Then View → Show outline (or open Document outline). "
        "Tabs are Heading 1 (each sprint) and Heading 2 (each commit)."
    ).font.size = Pt(10)

    doc.add_heading("Overview — Sprint windows", level=1)
    doc.add_paragraph(
        "Authoritative sprint calendar dates. Commit author dates are listed under each sprint. "
        "Card dates (YouTrack documentation dates) are shown beside each ticket when available."
    )

    t = doc.add_table(rows=1, cols=4)
    t.style = "Table Grid"
    hdr = t.rows[0].cells
    for i, h in enumerate(["Sprint", "Name", "Start", "End"]):
        hdr[i].text = h
    bold_cells(t.rows[0])
    for sid, name, start, end in SPRINTS:
        row = t.add_row().cells
        row[0].text = sid
        row[1].text = name
        row[2].text = start
        row[3].text = end

    doc.add_paragraph()
    sum_t = doc.add_table(rows=1, cols=3)
    sum_t.style = "Table Grid"
    sh = sum_t.rows[0].cells
    for i, h in enumerate(["Sprint", "Commits", "Commit date range"]):
        sh[i].text = h
    bold_cells(sum_t.rows[0])
    for sid, name, start, end in SPRINTS:
        rows = by_sprint[sid]
        row = sum_t.add_row().cells
        row[0].text = f"{sid} — {name}"
        row[1].text = str(len(rows))
        if rows:
            dates = [c["date"] for c in rows]
            row[2].text = f"{min(dates)} → {max(dates)}"
        else:
            row[2].text = "—"

    doc.add_heading("Notes", level=2)
    doc.add_paragraph(
        "• Spent-time authority: docs/closeout/AI-Video-Report.csv. Card Date matches that timesheet.\n"
        "• AVL-1 (source characterization, card date 2024-07-01) has no discrete AVL-1 commit in this clone log.\n"
        "• AVL-3 timesheet owner is Olivier (2024-07-08); git commit author is Emil (2024-07-07).\n"
        "• AVL-4 commit author date is 2024-08-29 while the timesheet/card date is 2024-07-29 (recorded as-is from git).\n"
        "• AVL-14 has evidence dated 2024-09-23 but no spent-time row in AI-Video-Report.csv.\n"
        "• Commit Date = git author date. Card Date = timesheet spent day / sprint-calendar Date used."
    )

    for sid, name, start, end in SPRINTS:
        doc.add_heading(f"{sid} — {name} ({start} to {end})", level=1)
        rows = by_sprint[sid]
        ip = doc.add_paragraph(f"Commits in this sprint: {len(rows)}")
        ip.runs[0].italic = True

        if not rows:
            doc.add_paragraph("No commits mapped to this sprint.")
            continue

        st = doc.add_table(rows=1, cols=5)
        st.style = "Table Grid"
        hdr = st.rows[0].cells
        for i, h in enumerate(["Ticket", "Card date", "Commit date", "Author", "SHA"]):
            hdr[i].text = h
        bold_cells(st.rows[0])
        for c in rows:
            cells = st.add_row().cells
            cells[0].text = c["ticket"] or "—"
            cells[1].text = c["card_date"] or "—"
            cells[2].text = c["date"]
            cells[3].text = c["author"]
            cells[4].text = c["short"]

        for c in rows:
            label = c["ticket"] or "Commit"
            doc.add_heading(f"{label} — {c['date']}", level=2)
            detail = doc.add_table(rows=6, cols=2)
            detail.style = "Table Grid"
            pairs = [
                ("Ticket", c["ticket"] or "—"),
                ("Card date (calendar)", c["card_date"] or "—"),
                ("Commit date (git)", c["date"]),
                ("Author", f"{c['author']} ({c['email']})"),
                ("Commit SHA", f"{c['short']} / {c['full'][:12]}"),
                ("Subject", c["subject"]),
            ]
            for i, (k, v) in enumerate(pairs):
                detail.rows[i].cells[0].text = k
                detail.rows[i].cells[1].text = v
                for p in detail.rows[i].cells[0].paragraphs:
                    for r in p.runs:
                        r.bold = True

    doc.add_heading("Appendix — All commits chronological", level=1)
    doc.add_paragraph(
        "Complete list sorted by git history order (author date as recorded)."
    )
    app = doc.add_table(rows=1, cols=6)
    app.style = "Table Grid"
    ah = app.rows[0].cells
    for i, h in enumerate(["#", "Commit date", "Sprint", "Ticket", "Author", "Subject"]):
        ah[i].text = h
    bold_cells(app.rows[0])
    for i, c in enumerate(commits, 1):
        cells = app.add_row().cells
        cells[0].text = str(i)
        cells[1].text = c["date"]
        cells[2].text = c["sprint"] or "—"
        cells[3].text = c["ticket"] or "—"
        cells[4].text = c["author"]
        cells[5].text = c["subject"][:90]

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(f"Wrote {OUT}")
    print(f"Commits: {len(commits)}")
    for sid, *_ in SPRINTS:
        print(f"  {sid}: {len(by_sprint[sid])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
