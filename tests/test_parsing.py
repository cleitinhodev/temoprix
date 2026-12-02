from fractions import Fraction as F

import pytest

from temoprix.core.parsing import ParseError, parse_duration, parse_number, try_parse_duration
from temoprix.core.units import YearMode


@pytest.mark.parametrize("text,seconds", [
    ("1:30", 5400), ("1:30:15", 5415), ("2:01:30:15", 2 * 86400 + 5415),
    ("00:00:01,5", F(3, 2)), ("00:00:01.250", F(5, 4)), ("100000:00:00", 360000000),
    ("1h30m", 5400), ("1h30", 5400), ("1h 30min 15s", 5415), ("90 min", 5400),
    ("90min", 5400), ("2d 3h", 2 * 86400 + 3 * 3600), ("1,5 h", 5400), ("1.5h", 5400),
    ("1,5", 5400),  # default unit hours
    ("500 ms", F(1, 2)), ("250µs", F(250, 10**6)), ("250 us", F(250, 10**6)),
    ("10 ns", F(10, 10**9)), ("1e-9 s", F(1, 10**9)), ("3 ps", F(3, 10**12)),
    ("7 fs", F(7, 10**15)), ("-1:00", -3600), ("- 2h", -7200), ("−2h", -7200),
    ("2h + 30min - 5min", 2 * 3600 + 25 * 60), ("1 hora e 30", 5400),
    ("1 hora e 30 minutos", 5400), ("1 hour and 30 minutes", 5400),
    ("3 semanas", 21 * 86400), ("1 quinzena", 14 * 86400), ("2 dias, 3 horas", 2 * 86400 + 10800),
    ("1d 02:00:00", 86400 + 7200), ("2 min 30", 150), ("1/3 h", 1200),
])
def test_parse_duration(text, seconds):
    assert parse_duration(text).seconds == F(seconds)


def test_parse_calendar_units():
    assert parse_duration("1 ano", mode=YearMode.COMMON).seconds == 365 * 86400
    assert parse_duration("2 meses", mode=YearMode.COMMERCIAL).seconds == 60 * 86400
    assert parse_duration("1 século", mode=YearMode.JULIAN).seconds == F("36525") * 86400
    assert parse_duration("1 milênio").total("year") == 1000
    assert parse_duration("1 década").total("year") == 10


def test_default_unit():
    assert parse_duration("90", default_unit="min").seconds == 5400
    assert parse_duration("2", default_unit="d").seconds == 172800


@pytest.mark.parametrize("bad", ["", "   ", "abc", "1 parsec", "1:xx", "h"])
def test_parse_errors(bad):
    with pytest.raises(ParseError):
        parse_duration(bad)


def test_try_parse():
    assert try_parse_duration("nope") is None
    assert try_parse_duration("1h").seconds == 3600


@pytest.mark.parametrize("text,value", [
    ("1,5", F(3, 2)), ("1.5", F(3, 2)), ("1.234,5", F("1234.5")), ("1,234.5", F("1234.5")),
    ("1.000.000", 1000000), ("-2", -2), ("+3", 3), (",5", F(1, 2)), ("1e3", 1000),
    ("2,5e-3", F("0.0025")), ("1/3", F(1, 3)), (" 1 000 ", 1000),
])
def test_parse_number(text, value):
    assert parse_number(text) == value


@pytest.mark.parametrize("bad", ["", "x", "1/0", "1,2,3a"])
def test_parse_number_errors(bad):
    with pytest.raises(ParseError):
        parse_number(bad)


def test_parse_error_code():
    with pytest.raises(ParseError) as exc:
        parse_duration("5 parsecs")
    assert exc.value.code == "unknown_unit"
    assert exc.value.detail == "parsecs"
