"""Plain data containers shared between modules."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class Row:
    line: int
    readings: Tuple[int, ...]
    room: Optional[int] = None


@dataclass(frozen=True)
class Rejection:
    line: int
    reasons: Tuple[str, ...]


@dataclass(frozen=True)
class SignalStats:
    name: str
    count: int
    minimum: Optional[int]
    maximum: Optional[int]
    mean: Optional[float]
    missing: int


@dataclass(frozen=True)
class Extreme:
    name: str
    value: int
    tied_with: Tuple[str, ...]  # other signals sharing the value, in index order


@dataclass(frozen=True)
class Ranking:
    strongest: Extreme
    weakest: Extreme
    order: Tuple[str, ...]  # strongest -> weakest, ties by lowest index


@dataclass(frozen=True)
class Summary:
    source: str
    sha256: str
    rows_read: int
    accepted: List[Row]
    rejected: List[Rejection]
    stats: List[SignalStats]
    room_counts: Optional[Dict[int, int]]
