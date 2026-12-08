"""Glue: input -> validation -> computation. Returns a Summary; prints nothing."""
from __future__ import annotations

from pathlib import Path

from .csv_input import file_sha256, read_csv
from .config import SIGNAL_COUNT
from .models import Rejection, Summary
from .stats import compute_stats, room_counts
from .validation import count_missing, validate_header, validate_row


def process_csv(path) -> Summary:
    header_cells, records = read_csv(path)
    header = validate_header(header_cells)

    accepted, rejected = [], []
    missing = [0] * SIGNAL_COUNT
    for line, cells in records:
        row, reasons = validate_row(line, cells, header)
        if reasons:
            rejected.append(Rejection(line=line, reasons=tuple(reasons)))
        else:
            accepted.append(row)
        for i, n in enumerate(count_missing(cells, header)):
            missing[i] += n

    return Summary(
        source=Path(path).name,
        sha256=file_sha256(path),
        rows_read=len(records),
        accepted=accepted,
        rejected=rejected,
        stats=compute_stats(accepted, missing),
        room_counts=room_counts(accepted),
    )
