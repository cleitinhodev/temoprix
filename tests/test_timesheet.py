from fractions import Fraction as F

import pytest

from temoprix.core.duration import Duration
from temoprix.core.parsing import ParseError
from temoprix.core.timesheet import WorkDay, decimal_hours, hours_to_hm, summarize


def test_workday():
    d = WorkDay("seg", [("08:00", "12:00"), ("13:00", "17:48")])
    assert d.worked().total("min") == 528


def test_night_shift_and_break():
    d = WorkDay("noite", [("22:00", "06:00")], extra_break=Duration.of(1, "h"))
    assert d.worked().total("h") == 7


def test_incomplete_pair():
    with pytest.raises(ParseError):
        WorkDay("x", [("08:00", "")]).worked()


def test_summarize():
    days = [
        WorkDay("seg", [("08:00", "12:00"), ("13:00", "18:00")]),   # 9h -> +1h
        WorkDay("ter", [("08:00", "12:00"), ("13:00", "16:00")]),   # 7h -> -1h
        WorkDay("qua", [("08:00", "12:00"), ("13:00", "19:30")]),   # 10.5h -> +2.5h
        WorkDay("sáb", [("", ""), ("", "")]),                       # day off
    ]
    r = summarize(days, Duration.of(8, "h"), hourly_rate=20, overtime_percent=50)
    assert r.total.total("h") == F(53, 2)
    assert r.expected.total("h") == 24
    assert r.balance.total("h") == F(5, 2)
    assert r.overtime.total("h") == F(7, 2)
    assert r.missing.total("h") == 1
    assert r.regular.total("h") == 23
    assert r.pay_regular == 460
    assert r.pay_overtime == 105
    assert r.pay_total == 565
    assert r.days[3].worked == Duration(0) and r.days[3].balance == Duration(0)


def test_decimal_hours():
    assert decimal_hours(Duration.from_parts(h=1, min=45)) == F(7, 4)
    assert hours_to_hm(F(7, 4)).seconds == 6300


def test_per_day_overrides():
    days = [
        WorkDay("sáb", [("08:00", "13:00")], expected=Duration.of(4, "h")),
        WorkDay("dom", [("08:00", "10:00")], expected=Duration(0), overtime_percent=100),
    ]
    r = summarize(days, Duration.of(8, "h"), hourly_rate=10, overtime_percent=50)
    assert r.expected.total("h") == 4
    assert r.overtime.total("h") == 3
    assert r.pay_regular == 40
    assert r.pay_overtime == 15 + 40
