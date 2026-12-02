from fractions import Fraction as F

import pytest

from temoprix.core import units
from temoprix.core.units import UNITS, YearMode, convert, find_unit


def test_all_unit_keys_unique():
    keys = [u.key for u in UNITS]
    assert len(keys) == len(set(keys))


def test_units_sorted_ascending():
    secs = [u.seconds() for u in UNITS]
    assert secs == sorted(secs)


@pytest.mark.parametrize("a,b,value,expected", [
    ("h", "min", 1, 60),
    ("d", "h", 1, 24),
    ("wk", "d", 1, 7),
    ("fortnight", "wk", 1, 2),
    ("s", "ms", 1, 1000),
    ("ms", "us", 1, 1000),
    ("us", "ns", 1, 1000),
    ("ns", "ps", 1, 1000),
    ("ps", "fs", 1, 1000),
    ("s", "cs", 1, 100),
    ("s", "ds", 1, 10),
    ("year", "month", 1, 12),
    ("decade", "year", 1, 10),
    ("century", "year", 1, 100),
    ("millennium", "century", 1, 10),
    ("semester", "month", 1, 6),
    ("quarter", "month", 1, 3),
    ("bimester", "month", 1, 2),
])
def test_exact_ratios(a, b, value, expected):
    assert convert(value, a, b) == expected


def test_year_modes():
    assert convert(1, "year", "d", YearMode.GREGORIAN) == F("365.2425")
    assert convert(1, "year", "d", YearMode.JULIAN) == F("365.25")
    assert convert(1, "year", "d", YearMode.COMMON) == 365
    assert convert(1, "year", "d", YearMode.COMMERCIAL) == 360
    assert convert(1, "month", "d", YearMode.GREGORIAN) == F("30.436875")
    assert convert(1, "month", "d", YearMode.COMMERCIAL) == 30


def test_no_float_drift():
    # 0.1 s * 10 == 1 s exactly
    assert sum([convert(F(1, 10), "s", "s")] * 10) == 1
    assert convert(1, "fs", "millennium") * units.get("millennium").seconds() == F(1, 10**15)


@pytest.mark.parametrize("token,key", [
    ("h", "h"), ("Horas", "h"), ("hour", "h"), ("min", "min"), ("m", "min"),
    ("segundos", "s"), ("µs", "us"), ("μs", "us"), ("us", "us"), ("microssegundos", "us"),
    ("mês", "month"), ("meses", "month"), ("mo", "month"), ("ANOS", "year"),
    ("séculos", "century"), ("seculo", "century"), ("milênio", "millennium"),
    ("décadas", "decade"), ("semanas", "wk"), ("w", "wk"), ("dias", "d"),
    ("quinzena", "fortnight"), ("ns", "ns"), ("fs", "fs"), ("ps", "ps"),
    ("centésimos", "cs"), ("trimestre", "quarter"), ("semestres", "semester"),
])
def test_find_unit(token, key):
    assert find_unit(token).key == key


def test_find_unit_unknown():
    assert find_unit("parsecs") is None


def test_unit_names():
    assert units.get("h").name("pt", plural=False) == "hora"
    assert units.get("h").name("en") == "hours"
