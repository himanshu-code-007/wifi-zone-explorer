"""Input: read raw cells from disk. No value validation happens here."""
from __future__ import annotations

import csv
import hashlib
from pathlib import Path
from typing import List, Tuple

from .errors import InputError


def read_csv(path) -> Tuple[List[str], List[Tuple[int, List[str]]]]:
    """Return (header_cells, [(line_number, cells), ...]). Line numbers are 1-based."""
    path = Path(path)
    records: List[Tuple[int, List[str]]] = []
    reader = None
    try:
        with path.open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.reader(handle)
            while True:
                start = reader.line_num + 1
                try:
                    cells = next(reader)
                except StopIteration:
                    break
                records.append((start, cells))
    except FileNotFoundError:
        raise InputError(f"file not found: {path}") from None
    except IsADirectoryError:
        raise InputError(f"not a file: {path}") from None
    except PermissionError:
        raise InputError(f"permission denied: {path}") from None
    except UnicodeDecodeError:
        raise InputError(f"{path.name}: not valid UTF-8 text") from None
    except csv.Error as exc:
        line = reader.line_num if reader else 0
        raise InputError(f"{path.name}: malformed CSV near line {line}: {exc}") from None
    except OSError as exc:
        raise InputError(f"cannot read {path}: {exc.strerror}") from None

    if not records:
        raise InputError(f"{path.name}: file is empty")
    return records[0][1], records[1:]


def file_sha256(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
