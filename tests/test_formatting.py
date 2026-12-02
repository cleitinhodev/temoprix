from fractions import Fraction as F

import pytest

from temoprix.core.duration import Duration
from temoprix.core.formatting import (format_clock, format_compact, format_hm,
                                      format_number, format_verbose, round_half_up)


@pytest.mark.parametrize("value,expected", [
    (0, "0"), (1, "1"), (F(3, 2), "1,5"), (F(1, 3), "0,3333333333"), (1234567, "1.234.567"),
    (F(-5, 4), "-1,25"), (F(1, 10**9), "1E-9"), (10**16, "1E16"),
])
def test_format_number(value, expected):
    assert format_number(value) == expected


def test_format_number_options():
    assert format_number(F(3, 2), decimal_sep=".") == "1.5"
    assert format_number(1234567, decimal_sep=".") == "1,234,567"
    assert format_number(1234567, group=False) == "1234567"
    assert format_number(F(2, 3), decimals=2) == "0,67"
    assert format_number(F(2, 3), decimals=2, approx_mark=True) == "≈ 0,67"
    assert format_number(F(1, 2), decimals=2, approx_mark=True) == "0,5"


def test_round_half_up():
    assert round_half_up(F(5, 2)) == 3
    assert round_half_up(F(-5, 2)) == -3
    assert round_half_up(F(1234, 1000), 2) == F(123, 100)


@pytest.mark.parametrize("seconds,expected", [
    (0, "00:00:00"), (5400, "01:30:00"), (3723, "01:02:03"), (-3600, "-01:00:00"),
    (F(3, 2), "00:00:01,5"), (360000000, "100000:00:00"), (F(1, 10**9), "00:00:00,000000001"),
])
def test_format_clock(seconds, expected):
    assert format_clock(Duration(seconds)) == expected


def test_format_clock_options():
    assert format_clock(Duration(F(3, 2)), frac_digits=3) == "00:00:01,500"
    assert format_clock(Duration(F(3, 2)), frac_digits=0) == "00:00:02"
    assert format_clock(Duration(90000), show_days=True) == "1d 01:00:00"
    assert format_clock(Duration(60), plus_sign=True) == "+00:01:00"
    assert format_clock(Duration(F(1, 2)), decimal_sep=".") == "00:00:00.5"
    assert format_clock(Duration(F(9999999999, 10**10)), frac_digits=3) == "00:00:01,000"


def test_format_hm():
    assert format_hm(Duration(5430)) == "01:31"
    assert format_hm(Duration(-5400)) == "-01:30"


def test_format_verbose():
    d = Duration.from_parts(d=1, h=2, min=3)
    assert format_verbose(d) == "1 dia, 2 horas e 3 minutos"
    assert format_verbose(d, lang="en") == "1 day, 2 hours and 3 minutes"
    assert format_verbose(Duration(0)) == "0 nanossegundos"
    assert format_verbose(Duration(-60)) == "-1 minuto"


def test_format_compact():
    assert format_compact(Duration.from_parts(d=2, h=3, min=4, s=5)) == "2d 3h 4min 5s"
    assert format_compact(Duration(0)) == "0s"
    assert format_compact(Duration(F(1, 1000))) == "1ms"
