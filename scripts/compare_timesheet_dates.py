#!/usr/bin/env python3
"""Compare AI-Video-Report.csv timesheet dates to calendar + experiment-log."""
from __future__ import annotations

import csv
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "docs" / "closeout" / "AI-Video-Report.csv"
CAL_PATH = ROOT / "docs" / "sprint-calendar.md"
LOG_PATH = ROOT / "docs" / "experiment-log.md"


def main() -> int:
    cal_dates: dict[str, str] = {}
    for line in CAL_PATH.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*(AVL-\d+)\s*\|\s*(\d{4}-\d{2}-\d{2})", line)
        if m:
            cal_dates[m.group(1)] = m.group(2)

    log_dates: dict[str, str] = {}
    for line in LOG_PATH.read_text(encoding="utf-8").splitlines():
        m = re.match(
            r"\|\s*(\d{4}-\d{2}-\d{2})\s*\|\s*[^|]+\|\s*(AVL-\d+)\s*\|",
            line,
        )
        if m:
            log_dates[m.group(2)] = m.group(1)

    with CSV_PATH.open(encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        date_cols: list[tuple[int, str]] = []
        for i, h in enumerate(header):
            if re.match(r"\d{1,2} \w+ \d{4}", h):
                dt = datetime.strptime(h.split(" 00:00")[0], "%d %b %Y")
                date_cols.append((i, dt.strftime("%Y-%m-%d")))

        tickets: dict[str, dict] = {}
        for row in reader:
            if len(row) < 2:
                continue
            item = row[1].strip()
            if not item.startswith("AVL-"):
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
            tickets[item] = {
                "person": row[0],
                "days": days,
                "all_dates": [d for d, _ in days],
            }

    conflicts = []
    missing_csv = []
    # Known: AVL-14 has evidence/card date but no YouTrack spent-time row.
    KNOWN_MISSING = {"AVL-14"}
    print("ticket | calendar | experiment-log | csv_spent_days | status")
    print("-" * 90)
    for ticket in sorted(cal_dates, key=lambda t: int(t.split("-")[1])):
        cal = cal_dates[ticket]
        # Calendar may annotate e.g. "2024-09-23 (no hours...)"
        cal_iso = re.match(r"(\d{4}-\d{2}-\d{2})", cal)
        cal_day = cal_iso.group(1) if cal_iso else cal
        log = log_dates.get(ticket, "—")
        if ticket not in tickets:
            missing_csv.append(ticket)
            status = (
                "KNOWN_MISSING_FROM_TIMESHEET"
                if ticket in KNOWN_MISSING
                else "MISSING_FROM_TIMESHEET"
            )
            print(f"{ticket} | {cal_day} | {log} | MISSING | {status}")
            continue
        csv_dates = tickets[ticket]["all_dates"]
        ok_cal = cal_day in csv_dates
        ok_log = log == "—" or log in csv_dates
        # Also flag if calendar != log (docs already inconsistent)
        cal_log_mismatch = log != "—" and cal_day != log
        if not ok_cal or not ok_log or cal_log_mismatch:
            status = "CONFLICT"
            conflicts.append(
                {
                    "ticket": ticket,
                    "calendar": cal_day,
                    "log": log,
                    "csv": csv_dates,
                    "person": tickets[ticket]["person"],
                    "ok_cal": ok_cal,
                    "ok_log": ok_log,
                    "cal_log_mismatch": cal_log_mismatch,
                }
            )
        else:
            status = "OK"
        print(f"{ticket} | {cal_day} | {log} | {','.join(csv_dates)} | {status}")

    print()
    print(f"Calendar tickets: {len(cal_dates)}")
    print(f"CSV tickets: {len(tickets)}")
    print(f"Missing from CSV: {missing_csv}")
    print(f"Conflicts: {len(conflicts)}")
    for c in conflicts:
        reasons = []
        if not c["ok_cal"]:
            reasons.append(f"calendar {c['calendar']} not in CSV days")
        if not c["ok_log"]:
            reasons.append(f"log {c['log']} not in CSV days")
        if c["cal_log_mismatch"]:
            reasons.append("calendar != experiment-log")
        print(f"  {c['ticket']}: CSV={c['csv']} | {'; '.join(reasons)}")

    extra = [t for t in tickets if t not in cal_dates]
    if extra:
        print(f"CSV tickets not in calendar: {extra}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
