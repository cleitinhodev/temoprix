"""Work-hours / timesheet calculations (punch clock, overtime, pay)."""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction

from .clock import interval, parse_time_of_day
from .duration import Duration
from .parsing import ParseError


@dataclass
class WorkDay:
    label: str
    #: list of (in, out) as text, e.g. [("08:00", "12:00"), ("13:00", "17:00")]
    punches: list[tuple[str, str]] = field(default_factory=list)
    #: extra unpaid break (e.g. "15 min" coffee) - already parsed duration
    extra_break: Duration = field(default_factory=Duration)
    #: per-day overrides (e.g. Saturday 4 h, Sunday 0 h paid at +100 %)
    expected: Duration | None = None
    overtime_percent: Fraction | int | None = None

    def worked(self) -> Duration:
        total = Fraction(0)
        for start, end in self.punches:
            if not (start or "").strip() and not (end or "").strip():
                continue
            if not (start or "").strip() or not (end or "").strip():
                raise ParseError("incomplete_pair", f"{start} - {end}")
            total += interval(parse_time_of_day(start), parse_time_of_day(end)).seconds
        total -= self.extra_break.seconds
        return Duration(max(total, Fraction(0)))


@dataclass(frozen=True)
class DayResult:
    label: str
    worked: Duration
    balance: Duration     # worked - expected (positive = overtime)
    overtime: Duration
    missing: Duration


@dataclass(frozen=True)
class SheetResult:
    days: list[DayResult]
    total: Duration
    expected: Duration
    balance: Duration
    overtime: Duration
    missing: Duration
    regular: Duration
    pay_regular: Fraction
    pay_overtime: Fraction
    pay_total: Fraction


def summarize(days: list[WorkDay], expected_per_day: Duration, hourly_rate=0,
              overtime_percent=50, skip_empty_days: bool = True) -> SheetResult:
    """Totals, hour bank (balance), overtime and pay.

    * a day with no punches does not count as expected work when
      ``skip_empty_days`` is true (weekends/days off);
    * regular hours = worked hours capped at the daily expectation;
    * overtime is paid with ``overtime_percent`` added (50 -> 1.5x).
    """
    rate = Fraction(hourly_rate)
    out: list[DayResult] = []
    total = expected = overtime = missing = regular = Fraction(0)
    pay_overtime = Fraction(0)
    for day in days:
        worked = day.worked()
        has_punch = any((a or "").strip() or (b or "").strip() for a, b in day.punches)
        day_expected = day.expected if day.expected is not None else expected_per_day
        exp = day_expected.seconds if (has_punch or not skip_empty_days) else Fraction(0)
        bal = worked.seconds - exp
        ot = max(bal, Fraction(0))
        miss = max(-bal, Fraction(0))
        out.append(DayResult(day.label, worked, Duration(bal), Duration(ot), Duration(miss)))
        total += worked.seconds
        expected += exp
        overtime += ot
        missing += miss
        regular += worked.seconds - ot
        pct = overtime_percent if day.overtime_percent is None else day.overtime_percent
        pay_overtime += ot / 3600 * rate * (1 + Fraction(pct) / 100)
    pay_regular = regular / 3600 * rate
    return SheetResult(out, Duration(total), Duration(expected), Duration(total - expected),
                       Duration(overtime), Duration(missing), Duration(regular),
                       pay_regular, pay_overtime, pay_regular + pay_overtime)


def decimal_hours(d: Duration) -> Fraction:
    return d.seconds / 3600


def hours_to_hm(hours) -> Duration:
    """Decimal hours (e.g. 1.75) -> Duration (01:45:00)."""
    return Duration(Fraction(hours) * 3600)
