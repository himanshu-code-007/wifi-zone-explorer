"""Output: format results as text or JSON. No computation beyond rounding."""
from __future__ import annotations

import json

from .config import MAX_DBM, MIN_DBM
from .models import Ranking, Summary


def _fmt(value, spec=""):
    return "-" if value is None else format(value, spec)


def summary_to_dict(summary: Summary) -> dict:
    return {
        "source": summary.source,
        "sha256": summary.sha256,
        "bounds_dbm": {"min": MIN_DBM, "max": MAX_DBM},
        "rows_read": summary.rows_read,
        "rows_accepted": len(summary.accepted),
        "rows_rejected": len(summary.rejected),
        "signals": [
            {
                "name": s.name,
                "count": s.count,
                "min": s.minimum,
                "max": s.maximum,
                "mean": None if s.mean is None else round(s.mean, 2),
                "missing": s.missing,
            }
            for s in summary.stats
        ],
        "room_counts": (
            None if summary.room_counts is None
            else {str(k): v for k, v in summary.room_counts.items()}
        ),
        "rejected": [{"line": r.line, "reasons": list(r.reasons)} for r in summary.rejected],
    }


def format_summary_json(summary: Summary) -> str:
    return json.dumps(summary_to_dict(summary), indent=2)


def format_summary_text(summary: Summary) -> str:
    lines = [
        "Wi-Fi Zone Explorer - CSV report",
        f"File:   {summary.source}",
        f"SHA-256: {summary.sha256}",
        f"Rule:   whole numbers, {MIN_DBM} to {MAX_DBM} dBm",
        "",
        f"Rows read:     {summary.rows_read}",
        f"Rows accepted: {len(summary.accepted)}",
        f"Rows rejected: {len(summary.rejected)}",
        "",
        "Per-signal summary (stats use accepted rows; missing counts cover all rows read)",
        f"{'signal':<10}{'count':>6}{'min':>7}{'max':>7}{'mean':>9}{'missing':>9}",
    ]
    for s in summary.stats:
        lines.append(
            f"{s.name:<10}{s.count:>6}{_fmt(s.minimum):>7}{_fmt(s.maximum):>7}"
            f"{_fmt(s.mean, '.2f'):>9}{s.missing:>9}"
        )
    if summary.room_counts is not None:
        lines += ["", "Accepted rows per room"]
        lines += [f"  room {room}: {n}" for room, n in summary.room_counts.items()]
    if summary.rejected:
        lines += ["", "Rejected rows"]
        for r in summary.rejected:
            lines.append(f"  line {r.line}: " + "; ".join(r.reasons))
    return "\n".join(lines) + "\n"


def ranking_to_dict(values, ranking: Ranking) -> dict:
    return {
        "readings": list(values),
        "strongest": {
            "signal": ranking.strongest.name,
            "value": ranking.strongest.value,
            "tied_with": list(ranking.strongest.tied_with),
        },
        "weakest": {
            "signal": ranking.weakest.name,
            "value": ranking.weakest.value,
            "tied_with": list(ranking.weakest.tied_with),
        },
        "order": list(ranking.order),
    }


def format_ranking_json(values, ranking: Ranking) -> str:
    return json.dumps(ranking_to_dict(values, ranking), indent=2)


def _extreme_line(label, extreme) -> str:
    text = f"{label} {extreme.name} ({extreme.value} dBm)"
    if extreme.tied_with:
        text += f"  [tie with {', '.join(extreme.tied_with)}; lowest number wins]"
    return text


def format_ranking_text(values, ranking: Ranking) -> str:
    return "\n".join(
        [
            "Readings: " + " ".join(str(v) for v in values),
            _extreme_line("Strongest:", ranking.strongest),
            _extreme_line("Weakest:  ", ranking.weakest),
            "Order:    " + " > ".join(ranking.order),
        ]
    ) + "\n"
