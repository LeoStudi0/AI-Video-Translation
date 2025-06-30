# Timesheet date consistency (Close-out)

**Authority:** `docs/closeout/AI-Video-Report.csv` (YouTrack spent-time export).  
**Aligned docs:** `docs/sprint-calendar.md`, `docs/experiment-log.md`  
**Check scripts:** `python scripts/compare_timesheet_dates.py`

## Rule

For every ticket with a spent-time row in the CSV, the calendar **Date used** and experiment-log **Date recorded** must equal that ticket’s spent day in the CSV.

Git **author dates** may differ; they are not spent-time dates. Prefer card/timesheet dates for project narrative; keep git dates only where documenting commits.

## Reconciliation result

| Check | Result |
|-------|--------|
| AVL-1…AVL-13, AVL-15…AVL-67 card dates vs CSV | **Match** (66/66 tickets with hours) |
| Multi-day spent rows in CSV | **None** — each ticket has a single spent day |
| AVL-14 in CSV | **Missing** — no Item row; no hours on 2024-09-23 for any ticket |
| Person totals on 2024-09-23 | **0 h** project-wide |

## Known non-conflicts (documented)

| Item | Timesheet / card | Other source | How resolved |
|------|------------------|--------------|--------------|
| AVL-2 | 2024-07-05 | Git author 2024-07-03 | Both shown in `docs/s8/gitea-commit-artifact-index.md` |
| AVL-3 | 2024-07-08 / Olivier 24h | Git author Emil 2024-07-07 | Owner + date follow timesheet; git noted separately |
| AVL-4 | 2024-07-29 | Git author 2024-08-29 | Both retained; no git rewrite |
| AVL-14 | No hours | Evidence dated 2024-09-23 | Kept as S3 planning/evidence date; flagged “no hours in timesheet CSV” |
| AVL-62 | **Present** in `AI-Video-Report.csv` (Emilie, 8h on **2025-05-05**) | Some external `timesheet.xlsx` exports may omit Close-out rows | Prefer this CSV for ticket hours; if an xlsx lacks AVL-62, treat as export gap — evidence still exists under `docs/closeout/remaining-open-bugs-triage.md` |

## Provider / model honesty (cross-doc)

Plans and BRD historical figures that say **gpt-4o → 254** or **tts-1-hd × 264** are **Planned / historical**, not FY-confirmed paid runs. FY Test Report and README record **Actually executed:** faster-whisper + edge-tts (proxy). See `docs/closeout/AVL_FY_Test_Report_v1.0.docx` §1.1.

## Immutable S8 machine JSON

`docs/s8/gitea_commit_artifact_index_2025-02-13.json` and corpus twins keep `commit.date` as **git author date** (freeze). Human index table above is the timesheet-aligned view.

## If CSV is re-exported

1. Replace `docs/closeout/AI-Video-Report.csv`.
2. Run `python scripts/compare_timesheet_dates.py`.
3. Update any failing calendar / experiment-log rows to match the new spent days.
4. If AVL-14 gains hours, remove the “no hours” annotations.
