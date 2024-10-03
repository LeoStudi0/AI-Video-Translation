# v4 — Timing / boundary correction

**Purpose:** Fix start/end times and block boundaries (EC-TD).

**Inputs:** `corpus/v3_speaker_split_correction/` + AVL-18 drift CSV/XLSX vs picture.

Exit to S4 gate only when drift `fail` flags are cleared or explicitly deferred with notes.
