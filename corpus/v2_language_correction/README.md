# v2 — Language correction

**Purpose:** Fix wording and linguistic errors (EC-JV, EC-CE, EC-RS, EC-HA, EC-OR).

**Status:** Complete (AVL-21, 2024-10-22) — proxy practice pass.

**Inputs:** `corpus/v1_raw_asr/` + AVL-17 taxonomy tags.

**Outputs:** `fr.srt`, `segments.json`, `language_corrections.json`, `review_notes.md`.

Keep `block_id` stable when text-only edits; note splits/merges for v3 if language pass forces them.
