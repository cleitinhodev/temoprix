from fractions import Fraction as F

import pytest

from temoprix.core.clock import format_time_of_day, interval, parse_time_of_day, shift
from temoprix.core.duration import Duration
from temoprix.core.parsing import ParseError


@pytest.mark.parametrize("text,secs", [
    ("07:30", 27000), ("7h30", 27000), ("7:30:15", 27015), ("0730", 27000), ("073015", 27015),
    ("19", 68400), ("7:30 pm", 70200), ("12:00 am", 0), ("12:00 PM", 43200), ("24:00", 86400),
    ("7:30:15,5", F(54031, 2)),
])
def test_parse_time(text, secs):
    assert parse_time_of_day(text) == secs


@pytest.mark.parametrize("bad", ["", "25:00", "7:61", "13:00 pm", "abc", "24:01"])
def test_parse_time_errors(bad):
    with pytest.raises(ParseError):
        parse_time_of_day(bad)


def test_interval_wraps_midnight():
    assert interval(parse_time_of_day("23:00"), parse_time_of_day("01:00")).total("h") == 2
    assert interval(parse_time_of_day("08:00"), parse_time_of_day("17:30")).total("h") == F(19, 2)
    assert interval(parse_time_of_day("23:00"), parse_time_of_day("01:00"), wrap=False).total("h") == -22


def test_shift():
    t, days = shift(parse_time_of_day("23:00"), Duration.of(3, "h"))
    assert format_time_of_day(t) == "02:00" and days == 1
    t, days = shift(parse_time_of_day("01:00"), Duration.of(-2, "h"))
    assert format_time_of_day(t) == "23:00" and days == -1
    t, days = shift(0, Duration.of(50, "h"))
    assert format_time_of_day(t) == "02:00" and days == 2


def test_format_time():
    assert format_time_of_day(70215, with_seconds=True) == "19:30:15"
    assert format_time_of_day(70200, twelve_hour=True) == "07:30 PM"
    assert format_time_of_day(0, twelve_hour=True) == "12:00 AM"
