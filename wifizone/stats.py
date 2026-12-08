"""Computation: per-signal statistics. Pure functions, no I/O."""
from __future__ import annotations

from collections import Counter
from typing import Dict, List, Optional, Sequence

from .config import SIGNAL_COLUMNS
from .models import Row, SignalStats


def compute_stats(rows: Sequence[Row], missing: Sequence[int]) -> List[SignalStats]:
    result = []
    for i, name in enumerate(SIGNAL_COLUMNS):
        column = [row.readings[i] for row in rows]
        result.append(
            SignalStats(
                name=name,
                count=len(column),
                minimum=min(column) if column else None,
                maximum=max(column) if column else None,
                mean=sum(column) / len(column) if column else None,
                missing=missing[i],
            )
        )
    return result


def room_counts(rows: Sequence[Row]) -> Optional[Dict[int, int]]:
    if not rows or rows[0].room is None:
        return None
    return dict(sorted(Counter(row.room for row in rows).items()))
