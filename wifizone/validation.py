"""Validation: count, range, header and row rules. Uses parsing, never duplicates it."""
from __future__ import annotations

from collections import Counter
from typing import List, Optional, Sequence, Tuple

from dataclasses import dataclass

from .config import MAX_DBM, MIN_DBM, ROOM_COLUMN, SIGNAL_COLUMNS, VALID_ROOMS
from .errors import InputError, ReadingError
from .models import Row
from .parsing import parse_reading


def check_range(value: int, name: str) -> None:
    if not MIN_DBM <= value <= MAX_DBM:
        raise ReadingError(f"{name}: {value} is out of range [{MIN_DBM}, {MAX_DBM}] dBm")


def validate_readings(
    tokens: Sequence[str], names: Sequence[str] = SIGNAL_COLUMNS
) -> Tuple[Optional[List[int]], List[str]]:
    """Return (values, errors). values is None when there is any error.

    Every problem is reported, not just the first, so one run is enough to fix a row.
    """
    if len(tokens) != len(names):
        return None, [f"expected {len(names)} readings, got {len(tokens)}"]
    values: List[int] = []
    errors: List[str] = []
    for token, name in zip(tokens, names):
        try:
            value = parse_reading(token, name)
            check_range(value, name)
            values.append(value)
        except ReadingError as exc:
            errors.append(str(exc))
    return (None if errors else values), errors


# ---- CSV schema -----------------------------------------------------------

@dataclass(frozen=True)
class Header:
    width: int
    signal_positions: Tuple[int, ...]  # column index of signal_1 .. signal_7
    room_position: Optional[int]


def validate_header(cells: Sequence[str]) -> Header:
    names = [cell.strip() for cell in cells]
    if not any(names):
        raise InputError("invalid header: header row is empty")

    counts = Counter(names)
    allowed = set(SIGNAL_COLUMNS) | {ROOM_COLUMN}
    problems: List[str] = []

    missing = [name for name in SIGNAL_COLUMNS if name not in counts]
    if missing:
        problems.append("missing column(s): " + ", ".join(missing))
    duplicated = sorted(name for name, n in counts.items() if n > 1)
    if duplicated:
        problems.append("duplicate column(s): " + ", ".join(repr(n) for n in duplicated))
    unexpected = list(dict.fromkeys(n for n in names if n not in allowed))
    if unexpected:
        problems.append("unexpected column(s): " + ", ".join(repr(n) for n in unexpected))
    if problems:
        raise InputError("invalid header: " + "; ".join(problems))

    return Header(
        width=len(names),
        signal_positions=tuple(names.index(name) for name in SIGNAL_COLUMNS),
        room_position=names.index(ROOM_COLUMN) if ROOM_COLUMN in counts else None,
    )


def validate_row(line: int, cells: Sequence[str], header: Header) -> Tuple[Optional[Row], List[str]]:
    """Return (Row, []) for a good row or (None, reasons) for a bad one."""
    if not cells:
        return None, ["blank line"]
    if len(cells) != header.width:
        return None, [f"expected {header.width} columns, got {len(cells)}"]

    tokens = [cells[i] for i in header.signal_positions]
    values, errors = validate_readings(tokens)

    room: Optional[int] = None
    if header.room_position is not None:
        try:
            room = parse_reading(cells[header.room_position], ROOM_COLUMN)
            if room not in VALID_ROOMS:
                raise ReadingError(
                    f"{ROOM_COLUMN}: {room} is not a valid zone (expected one of "
                    + ", ".join(str(r) for r in VALID_ROOMS) + ")"
                )
        except ReadingError as exc:
            errors.append(str(exc))

    if errors:
        return None, errors
    return Row(line=line, readings=tuple(values), room=room), []


def count_missing(cells: Sequence[str], header: Header) -> List[int]:
    """1 per empty signal cell. Rows with the wrong width cannot be mapped, so count 0."""
    if len(cells) != header.width:
        return [0] * len(header.signal_positions)
    return [1 if cells[i].strip() == "" else 0 for i in header.signal_positions]
