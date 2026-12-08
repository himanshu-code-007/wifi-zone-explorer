"""Parsing: turn text into integers. Knows nothing about valid ranges."""
from __future__ import annotations

import re
from typing import List

from .errors import ReadingError

_WHOLE_NUMBER = re.compile(r"[+-]?[0-9]+")


def split_readings(text: str) -> List[str]:
    """Split command-line text into tokens.

    If the text contains a comma, split on commas only (so '-50,,-60' keeps an
    empty, i.e. missing, field). Otherwise split on whitespace.
    """
    text = text.strip()
    if not text:
        return []
    if "," in text:
        return [token.strip() for token in text.split(",")]
    return text.split()


def parse_reading(token: str, name: str) -> int:
    """Convert one token to an int, or raise ReadingError with an actionable message."""
    token = token.strip()
    if token == "":
        raise ReadingError(f"{name}: value is missing")
    if not _WHOLE_NUMBER.fullmatch(token):
        raise ReadingError(f"{name}: {token!r} is not a whole number (example: -62)")
    return int(token)
