import pytest

from wifizone.ranking import rank


def test_unique_strongest_and_weakest():
    r = rank([-70, -45, -60, -80, -55, -90, -65])
    assert (r.strongest.name, r.strongest.value, r.strongest.tied_with) == ("signal_2", -45, ())
    assert (r.weakest.name, r.weakest.value, r.weakest.tied_with) == ("signal_6", -90, ())


def test_strongest_is_closest_to_zero_not_largest_magnitude():
    assert rank([-30, -100, -100, -100, -100, -100, -100]).strongest.name == "signal_1"


def test_tie_goes_to_lowest_number_and_lists_the_others():
    r = rank([-50, -50, -60, -70, -70, -80, -80])
    assert r.strongest.name == "signal_1"
    assert r.strongest.tied_with == ("signal_2",)
    assert r.weakest.name == "signal_6"
    assert r.weakest.tied_with == ("signal_7",)


def test_all_equal_readings():
    r = rank([-60] * 7)
    assert r.strongest.name == r.weakest.name == "signal_1"
    assert len(r.strongest.tied_with) == 6


def test_order_is_strongest_first_with_ties_by_index():
    r = rank([-70, -45, -70, -80, -45, -90, -65])
    assert r.order == ("signal_2", "signal_5", "signal_7", "signal_1", "signal_3", "signal_4", "signal_6")


@pytest.mark.parametrize("bad", [[], [-1] * 6, [-1] * 8])
def test_wrong_length_is_a_programming_error(bad):
    with pytest.raises(ValueError):
        rank(bad)
