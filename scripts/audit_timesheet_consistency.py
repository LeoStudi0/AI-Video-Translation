#!/usr/bin/env python3
"""Deep scan: CSV timesheet vs owners + dated mentions in docs."""
from __future__ import annotations

import csv
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "docs" / "closeout" / "AI-Video-Report.csv"
CAL_PATH = ROOT / "docs" / "sprint-calendar.md"
LOG_PATH = ROOT / "docs" / "experiment-log.md"
DOCS = ROOT / "docs"


def parse_csv():
    with CSV_PATH.open(encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        date_cols = []
        for i, h in enumerate(header):
            if re.match(r"\d{1,2} \w+ \d{4}", h):
                dt = datetime.strptime(h.split(" 00:00")[0], "%d %b %Y")
                date_cols.append((i, dt.strftime("%Y-%m-%d")))
        tickets = {}
        for row in reader:
            if len(row) < 2 or not row[1].strip().startswith("AVL-"):
                continue
            days = []
            for i, d in date_cols:
                if i >= len(row):
                    continue
                try:
                    v = float(row[i] or 0)
                except ValueError:
                    v = 0.0
                if v > 0:
                    days.append((d, v))
            tickets[row[1].strip()] = {
                "person": row[0].strip().lower(),
                "summary": row[2] if len(row) > 2 else "",
                "days": days,
                "all_dates": [d for d, _ in days],
                "primary": days[-1][0] if days else None,  # last spent day
                "first": days[0][0] if days else None,
            }
        return tickets


def parse_calendar_owners():
    """Extract ticket -> (date, owner) from sprint-calendar if present."""
    text = CAL_PATH.read_text(encoding="utf-8")
    dates = {}
    for line in text.splitlines():
        m = re.match(r"\|\s*(AVL-\d+)\s*\|\s*(\d{4}-\d{2}-\d{2})\s*\|", line)
        if m:
            dates[m.group(1)] = m.group(2)
    # owners often in experiment-log
    owners = {}
    for line in LOG_PATH.read_text(encoding="utf-8").splitlines():
        # | date | person | AVL-N | ...
        m = re.match(
            r"\|\s*(\d{4}-\d{2}-\d{2})\s*\|\s*([^|]+)\|\s*(AVL-\d+)\s*\|",
            line,
        )
        if m:
            owners[m.group(3)] = m.group(2).strip().lower()
            dates.setdefault(m.group(3), m.group(1))
    return dates, owners


NAME_MAP = {
    "emil": ["emil", "emil karachun"],
    "daphne": ["daphne", "daphne messier"],
    "olivier": ["olivier", "olivier gingras-audet", "olivier gingras"],
    "emmanuel": ["emmanuel", "emmanuel campeau"],
    "marie-philippe": [
        "marie-philippe",
        "marie-philippe poulin samson",
        "marie philippe",
        "mps",
    ],
    "emilie": ["emilie"],
}


def names_match(csv_person: str, log_person: str) -> bool:
    csv_p = csv_person.lower().strip()
    log_p = log_person.lower().strip()
    if csv_p in log_p or log_p in csv_p:
        return True
    for key, aliases in NAME_MAP.items():
        if csv_p == key or csv_p in aliases:
            return any(a in log_p for a in aliases) or key in log_p
    return False


def scan_doc_date_mentions(tickets: dict):
    """Find AVL-N near a YYYY-MM-DD that isn't a CSV spent day."""
    issues = []
    # Patterns like AVL-12 ... 2024-09-03 or Date: 2024-09-03 with AVL nearby
    date_re = re.compile(r"\b(20\d{2}-\d{2}-\d{2})\b")
    ticket_re = re.compile(r"\b(AVL-\d+)\b")
    skip_dirs = {"closeout"}  # still scan closeout but carefully
    for path in DOCS.rglob("*"):
        if path.suffix.lower() not in {".md", ".json", ".txt", ".yml", ".yaml"}:
            continue
        if "node_modules" in path.parts:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        # For each ticket mention, collect nearby dates (same line or ±2 lines)
        lines = text.splitlines()
        for i, line in enumerate(lines):
            tickets_in_line = ticket_re.findall(line)
            if not tickets_in_line:
                continue
            window = "\n".join(lines[max(0, i - 2) : i + 3])
            dates = date_re.findall(window)
            for t in tickets_in_line:
                if t not in tickets:
                    continue
                allowed = set(tickets[t]["all_dates"])
                # also allow calendar primary which should equal spent
                for d in dates:
                    # ignore year-only sprint ranges that aren't work days for that ticket
                    if d not in allowed:
                        # filter common false positives: sprint window headers, "as of", generic
                        if re.search(
                            rf"{re.escape(t)}[^\n]{{0,80}}{d}|{d}[^\n]{{0,80}}{re.escape(t)}|"
                            rf"(Date recorded|Card date|date used|Completed|Signed|Recorded|"
                            rf"evidence date|as of|frozen|tag date).{{0,40}}{d}",
                            window,
                            re.I,
                        ):
                            issues.append(
                                {
                                    "file": str(path.relative_to(ROOT)),
                                    "line": i + 1,
                                    "ticket": t,
                                    "date": d,
                                    "allowed": sorted(allowed),
                                    "snippet": line.strip()[:120],
                                }
                            )
    return issues


def main():
    tickets = parse_csv()
    dates, owners = parse_calendar_owners()

    print("=== Owner mismatches (CSV vs experiment-log) ===")
    owner_conflicts = []
    for t, info in sorted(tickets.items(), key=lambda x: int(x[0].split("-")[1])):
        log_owner = owners.get(t)
        if not log_owner:
            print(f"{t}: CSV={info['person']} | log=MISSING")
            continue
        if not names_match(info["person"], log_owner):
            owner_conflicts.append((t, info["person"], log_owner))
            print(f"CONFLICT {t}: CSV={info['person']} | log={log_owner}")
    if not owner_conflicts:
        print("(none)")

    print()
    print("=== Multi-day CSV tickets (primary vs all spent days) ===")
    for t, info in sorted(tickets.items(), key=lambda x: int(x[0].split("-")[1])):
        if len(info["all_dates"]) > 1:
            print(f"{t}: {info['all_dates']} hours={info['days']}")

    print()
    print("=== AVL-14 ===")
    print(f"In CSV: {'AVL-14' in tickets}")
    print(f"Calendar date: {dates.get('AVL-14')}")
    print(f"Log owner: {owners.get('AVL-14')}")

    print()
    print("=== Scanning docs for conflicting ticket dates ===")
    issues = scan_doc_date_mentions(tickets)
    # Deduplicate by file+ticket+date
    seen = set()
    unique = []
    for iss in issues:
        key = (iss["file"], iss["ticket"], iss["date"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(iss)
    print(f"Potential conflicts: {len(unique)}")
    # Group by ticket
    by_t = defaultdict(list)
    for iss in unique:
        by_t[iss["ticket"]].append(iss)
    for t in sorted(by_t, key=lambda x: int(x.split("-")[1])):
        print(f"\n{t} CSV days={tickets[t]['all_dates']}")
        for iss in by_t[t][:8]:
            print(f"  {iss['file']}:{iss['line']} date={iss['date']} | {iss['snippet']}")
        if len(by_t[t]) > 8:
            print(f"  ... +{len(by_t[t]) - 8} more")


if __name__ == "__main__":
    main()
