#!/usr/bin/env python3
"""Shared helpers for evidence snapshot writers (AVL-51)."""
from __future__ import annotations

from pathlib import Path


def write_dated_immutable(
    dated: Path,
    latest: Path,
    payload: str,
    *,
    force: bool = False,
    twins: list[Path] | None = None,
) -> dict:
    """
    Always refresh `latest`. Do not overwrite an existing dated snapshot
    unless force=True (protects S8 evidence freeze artifacts).
    """
    dated.parent.mkdir(parents=True, exist_ok=True)
    latest.parent.mkdir(parents=True, exist_ok=True)
    kept = False
    if dated.exists() and not force:
        kept = True
    else:
        dated.write_text(payload, encoding="utf-8")
    latest.write_text(payload, encoding="utf-8")
    for twin in twins or []:
        twin.parent.mkdir(parents=True, exist_ok=True)
        if twin.exists() and twin.resolve() == dated.resolve():
            continue
        # Twin dated docs/s8 copies follow same immutability as primary dated
        if twin.name == dated.name and twin.exists() and not force:
            pass
        elif twin.name == dated.name and not twin.exists():
            twin.write_text(payload, encoding="utf-8")
        elif twin.name != dated.name:
            twin.write_text(payload, encoding="utf-8")
        elif force:
            twin.write_text(payload, encoding="utf-8")
    return {"dated": str(dated), "latest": str(latest), "dated_kept_immutable": kept}
