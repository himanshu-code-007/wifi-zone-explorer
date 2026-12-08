import pytest

from wifizone.errors import ReadingError
from wifizone.parsing import parse_reading, split_readings


def test_split_on_whitespace():
    assert split_readings("-1 -2   -3") == ["-1", "-2", "-3"]


def test_split_on_commas_keeps_empty_fields():
    assert split_readings("-1,,-3") == ["-1", "", "-3"]


def test_split_empty_text_gives_no_tokens():
    assert split_readings("   ") == []


def test_parse_plain_negative():
    assert parse_reading("-45", "signal_1") == -45


def test_parse_strips_spaces_and_accepts_plus_sign():
    assert parse_reading(" +5 ", "signal_1") == 5


@pytest.mark.parametrize(
    "token, message",
    [
        ("", "signal_3: value is missing"),
        ("   ", "signal_3: value is missing"),
        ("abc", "signal_3: 'abc' is not a whole number (example: -62)"),
        ("-50.5", "signal_3: '-50.5' is not a whole number (example: -62)"),
        ("-4O", "signal_3: '-4O' is not a whole number (example: -62)"),
    ],
)
def test_parse_errors_have_stable_messages(token, message):
    with pytest.raises(ReadingError) as info:
        parse_reading(token, "signal_3")
    assert str(info.value) == message
