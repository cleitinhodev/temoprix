from fractions import Fraction as F

import pytest

from temoprix.core.duration import Duration
from temoprix.core.units import YearMode


def test_construct_and_total():
    d = Duration.from_parts(h=1, min=30)
    assert d.seconds == 5400
    assert d.total("h") == F(3, 2)
    assert d.total("min") == 90


def test_signed_arithmetic():
    a, b = Duration.of(1, "h"), Duration.of(2, "h")
    assert (a - b).seconds == -3600
    assert (a - b).sign == -1
    assert abs(a - b) == a
    assert -a == Duration(-3600)


def test_mul_div():
    d = Duration.of(90, "min")
    assert (d * 3).total("h") == F(9, 2)
    assert (3 * d).total("h") == F(9, 2)
    assert (d / 4).seconds == 1350
    assert d / Duration.of(30, "min") == 3
    with pytest.raises(ZeroDivisionError):
        d / 0
    with pytest.raises(ZeroDivisionError):
        d / Duration(0)
    with pytest.raises(TypeError):
        d * d


def test_sum_and_no_limit():
    huge = Duration.sum([Duration.of(99999, "h"), Duration.of(99999, "h")])
    assert huge.total("h") == 199998  # the old app wiped the fields above 100000 h


def test_breakdown():
    d = Duration.from_parts(d=2, h=3, min=4, s=5, ms=6)
    parts = dict((u.key, v) for u, v in d.breakdown(("d", "h", "min", "s", "ms")))
    assert parts == {"d": 2, "h": 3, "min": 4, "s": 5, "ms": 6}


def test_breakdown_remainder_fraction():
    d = Duration(F(3601, 2))  # 1800.5 s
    parts = d.breakdown(("min", "s"))
    assert parts[0][1] == 30 and parts[1][1] == F(1, 2)


def test_breakdown_calendar_units():
    d = Duration.of(1, "year", YearMode.COMMERCIAL)
    parts = dict((u.key, v) for u, v in d.breakdown(("year", "month", "d"), YearMode.COMMERCIAL))
    assert parts == {"year": 1, "month": 0, "d": 0}


def test_hms():
    sign, h, m, s, frac = Duration(-F(36615, 10)).hms()
    assert (sign, h, m, s, frac) == (-1, 1, 1, 1, F(1, 2))


def test_ordering():
    assert Duration(1) < Duration(2)
    assert max(Duration(5), Duration(-7)) == Duration(5)
