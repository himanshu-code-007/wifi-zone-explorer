import pytest

from wifizone.errors import InputError
from wifizone.validation import (
    check_range,
    count_missing,
    validate_header,
    validate_readings,
    validate_row,
)
from wifizone.errors import ReadingError

HEADER = "signal_1,signal_2,signal_3,signal_4,signal_5,signal_6,signal_7".split(",")


def test_boundaries_are_accepted():
    values, errors = validate_readings(["-120", "0", "-60", "-60", "-60", "-60", "-60"])
    assert errors == []
    assert values == [-120, 0, -60, -60, -60, -60, -60]


@pytest.mark.parametrize("value", [-121, 1])
def test_just_outside_boundaries_is_rejected(value):
    with pytest.raises(ReadingError):
        check_range(value, "signal_1")


def test_out_of_range_message():
    _, errors = validate_readings(["-121", "-60", "-60", "-60", "-60", "-60", "-60"])
    assert errors == ["signal_1: -121 is out of range [-120, 0] dBm"]


def test_wrong_count_message():
    values, errors = validate_readings(["-1"] * 6)
    assert values is None
    assert errors == ["expected 7 readings, got 6"]


def test_all_problems_in_a_row_are_reported():
    _, errors = validate_readings(["", "x", "-60", "-60", "-60", "-60", "9"])
    assert errors == [
        "signal_1: value is missing",
        "signal_2: 'x' is not a whole number (example: -62)",
        "signal_7: 9 is out of range [-120, 0] dBm",
    ]


def test_header_accepts_any_order_and_optional_room():
    header = validate_header(["room"] + HEADER[::-1])
    assert header.width == 8
    assert header.room_position == 0
    assert header.signal_positions == (7, 6, 5, 4, 3, 2, 1)


def test_header_without_room():
    assert validate_header(HEADER).room_position is None


def test_header_problems_are_all_listed():
    cells = HEADER[:6] + ["foo", "signal_1"]
    with pytest.raises(InputError) as info:
        validate_header(cells)
    assert str(info.value) == (
        "invalid header: missing column(s): signal_7; "
        "duplicate column(s): 'signal_1'; unexpected column(s): 'foo'"
    )


def test_empty_header_row():
    with pytest.raises(InputError, match="header row is empty"):
        validate_header([])


def test_blank_row_reason():
    header = validate_header(HEADER)
    assert validate_row(8, [], header) == (None, ["blank line"])


def test_wrong_width_reason():
    header = validate_header(HEADER)
    assert validate_row(3, ["-1"] * 6, header)[1] == ["expected 7 columns, got 6"]


def test_room_rules():
    header = validate_header(HEADER + ["room"])
    good = ["-50"] * 7
    assert validate_row(2, good + ["3"], header)[0].room == 3
    assert validate_row(2, good + ["5"], header)[1] == ["room: 5 is not a valid zone (expected one of 1, 2, 3, 4)"]
    assert validate_row(2, good + [""], header)[1] == ["room: value is missing"]


def test_count_missing_ignores_wrong_width_rows():
    header = validate_header(HEADER)
    assert count_missing(["", "-1", "", "-1", "-1", "-1", ""], header) == [1, 0, 1, 0, 0, 0, 1]
    assert count_missing(["", "-1"], header) == [0] * 7
