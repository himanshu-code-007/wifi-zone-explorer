"""Ranking: strongest and weakest source with a documented tie rule.

Tie rule: signals are numbered 1..7. When several signals share the winning
value, the one with the LOWEST number is reported and the others are listed as
`tied_with`. This applies to both strongest and weakest. Stronger means closer
to 0 dBm (-40 is stronger than -70).
"""
from __future__ import annotations

from typing import Sequence

from .config import SIGNAL_COLUMNS
from .models import Extreme, Ranking


def _extreme(values: Sequence[int], names: Sequence[str], target: int) -> Extreme:
    holders = [names[i] for i, v in enumerate(values) if v == target]
    return Extreme(name=holders[0], value=target, tied_with=tuple(holders[1:]))


def rank(values: Sequence[int], names: Sequence[str] = SIGNAL_COLUMNS) -> Ranking:
    if len(values) != len(names) or not values:
        raise ValueError(f"need exactly {len(names)} values, got {len(values)}")
    order = sorted(range(len(values)), key=lambda i: (-values[i], i))
    return Ranking(
        strongest=_extreme(values, names, max(values)),
        weakest=_extreme(values, names, min(values)),
        order=tuple(names[i] for i in order),
    )
