import pytest

from wifizone.errors import InputError
from wifizone.pipeline import process_csv
from wifizone.report import format_summary_json, format_summary_text


def by_name(summary):
    return {s.name: s for s in summary.stats}


def test_valid_fixture(fx):
    s = process_csv(fx("valid.csv"))
    assert (s.rows_read, len(s.accepted), len(s.rejected)) == (4, 4, 0)
    # Hand-checked: column 1 is -50,-52,-54,-56 -> min -56, max -50, mean -212/4 = -53
    s1 = by_name(s)["signal_1"]
    assert (s1.count, s1.minimum, s1.maximum, s1.mean, s1.missing) == (4, -56, -50, -53.0, 0)
    # Column 6 is -40,-42,-44,-46 -> mean -43; column 5 is -90..-96 -> mean -93
    assert by_name(s)["signal_6"].mean == -43.0
    assert by_name(s)["signal_5"].mean == -93.0
    assert s.room_counts == {1: 1, 2: 1, 3: 1, 4: 1}


def test_empty_file(fx):
    with pytest.raises(InputError) as info:
        process_csv(fx("empty.csv"))
    assert str(info.value) == "empty.csv: file is empty"


def test_header_only_file_gives_empty_statistics(fx):
    s = process_csv(fx("header_only.csv"))
    assert (s.rows_read, len(s.accepted)) == (0, 0)
    assert all(x.count == 0 and x.mean is None and x.minimum is None for x in s.stats)
    row = next(l for l in format_summary_text(s).splitlines() if l.startswith("signal_1"))
    assert row.split() == ["signal_1", "0", "-", "-", "-", "0"]


def test_bad_header(fx):
    with pytest.raises(InputError) as info:
        process_csv(fx("bad_header.csv"))
    assert str(info.value) == (
        "invalid header: missing column(s): signal_7; "
        "duplicate column(s): 'signal_1'; unexpected column(s): 'foo'"
    )


def test_missing_file():
    with pytest.raises(InputError, match="file not found"):
        process_csv("does_not_exist.csv")


def test_wrong_column_counts_have_line_numbers(fx):
    s = process_csv(fx("wrong_columns.csv"))
    assert [(r.line, r.reasons) for r in s.rejected] == [
        (3, ("expected 7 columns, got 6",)),
        (4, ("expected 7 columns, got 8",)),
    ]
    assert len(s.accepted) == 1


def test_missing_values_are_rejected_and_counted(fx):
    s = process_csv(fx("missing_values.csv"))
    assert [r.line for r in s.rejected] == [3, 4, 5]
    assert s.rejected[0].reasons == ("signal_2: value is missing",)
    assert s.rejected[2].reasons == ("signal_1: value is missing", "signal_2: value is missing")
    assert [x.missing for x in s.stats] == [1, 2, 0, 0, 0, 0, 1]


def test_nonnumeric_values(fx):
    s = process_csv(fx("nonnumeric.csv"))
    assert [(r.line, r.reasons[0]) for r in s.rejected] == [
        (2, "signal_2: 'abc' is not a whole number (example: -62)"),
        (3, "signal_1: '-50.5' is not a whole number (example: -62)"),
        (4, "signal_6: '-4O' is not a whole number (example: -62)"),
    ]
    assert len(s.accepted) == 1


def test_out_of_range_boundaries(fx):
    s = process_csv(fx("out_of_range.csv"))
    assert [r.line for r in s.rejected] == [2, 3]  # -121 and 1 are out
    assert [row.line for row in s.accepted] == [4, 5]  # -120 and 0 are in
    assert by_name(s)["signal_1"].minimum == -120
    assert by_name(s)["signal_2"].maximum == 0


def test_ties_do_not_affect_validation(fx):
    s = process_csv(fx("ties.csv"))
    assert (len(s.accepted), len(s.rejected)) == (3, 0)


def test_room_errors(fx):
    s = process_csv(fx("rooms.csv"))
    assert [(r.line, r.reasons) for r in s.rejected] == [
        (3, ("room: 0 is not a valid zone (expected one of 1, 2, 3, 4)",)),
        (4, ("room: 5 is not a valid zone (expected one of 1, 2, 3, 4)",)),
        (5, ("room: 'x' is not a whole number (example: -62)",)),
        (6, ("room: value is missing",)),
    ]
    assert s.room_counts == {1: 2}


def test_mixed_file_hand_checked(fx):
    s = process_csv(fx("mixed.csv"))
    assert (s.rows_read, len(s.accepted), len(s.rejected)) == (8, 3, 5)
    assert [(r.line, r.reasons) for r in s.rejected] == [
        (3, ("expected 7 columns, got 6",)),
        (5, ("signal_3: value is missing",)),
        (6, ("signal_4: 'abc' is not a whole number (example: -62)",)),
        (7, ("signal_1: -150 is out of range [-120, 0] dBm", "signal_7: 5 is out of range [-120, 0] dBm")),
        (8, ("blank line",)),
    ]
    stats = by_name(s)
    # Accepted lines 2, 4, 9. Column 1 = -40,-44,-48 -> mean -44; column 7 = -100,-104,-108 -> mean -104.
    assert (stats["signal_1"].minimum, stats["signal_1"].maximum, stats["signal_1"].mean) == (-48, -40, -44.0)
    assert (stats["signal_7"].minimum, stats["signal_7"].maximum, stats["signal_7"].mean) == (-108, -100, -104.0)
    assert stats["signal_4"].mean == -74.0
    assert [x.missing for x in s.stats] == [0, 0, 1, 0, 0, 0, 0]


def test_report_is_reproducible(fx):
    first = format_summary_text(process_csv(fx("mixed.csv")))
    second = format_summary_text(process_csv(fx("mixed.csv")))
    assert first == second
    assert format_summary_json(process_csv(fx("mixed.csv"))) == format_summary_json(process_csv(fx("mixed.csv")))
