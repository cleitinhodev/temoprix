"""Time-of-day arithmetic with midnight wrap-around."""

from __future__ import annotations

import re
from fractions import Fraction

from .duration import Duration
from .parsing import ParseError

DAY = 86400

_CLOCK = re.compile(
    r"^\s*(\d{1,2})(?:\s*[:hH.]\s*(\d{1,2}))?(?:\s*[:mM]\s*(\d{1,2})(?:[.,](\d{1,9}))?)?\s*[sS]?\s*"
    r"(am|pm|a\.m\.|p\.m\.)?\s*$", re.IGNORECASE)
_COMPACT = re.compile(r"^\s*(\d{2})(\d{2})(\d{2})?\s*$")


def parse_time_of_day(text: str) -> Fraction:
    """Parse ``07:30``, ``7h30``, ``7:30:15``, ``0730``, ``7:30 pm``, ``19`` -> seconds since 00:00.

    ``24:00`` is accepted (end of day)."""
    if text is None or not text.strip():
        raise ParseError("empty")
    m = _COMPACT.match(text)
    if m:
        h, mi, s = int(m.group(1)), int(m.group(2)), int(m.group(3) or 0)
        frac = Fraction(0)
        ampm = None
    else:
        m = _CLOCK.match(text)
        if not m:
            raise ParseError("invalid_time", text)
        h = int(m.group(1))
        mi = int(m.group(2) or 0)
        s = int(m.group(3) or 0)
        frac = Fraction(int(m.group(4)), 10 ** len(m.group(4))) if m.group(4) else Fraction(0)
        ampm = (m.group(5) or "").lower().replace(".", "") or None
    if ampm:
        if not 1 <= h <= 12:
            raise ParseError("invalid_time", text)
        h = h % 12 + (12 if ampm == "pm" else 0)
    if mi > 59 or s > 59 or h > 24 or (h == 24 and (mi or s or frac)):
        raise ParseError("invalid_time", text)
    return Fraction(h * 3600 + mi * 60 + s) + frac


def format_time_of_day(seconds, with_seconds: bool = False, twelve_hour: bool = False) -> str:
    s = int(Fraction(seconds) % DAY)
    h, rem = divmod(s, 3600)
    m, sec = divmod(rem, 60)
    if twelve_hour:
        suffix = "AM" if h < 12 else "PM"
        h12 = h % 12 or 12
        base = f"{h12:02d}:{m:02d}" + (f":{sec:02d}" if with_seconds else "")
        return f"{base} {suffix}"
    return f"{h:02d}:{m:02d}" + (f":{sec:02d}" if with_seconds else "")


def interval(start, end, wrap: bool = True) -> Duration:
    """Duration from ``start`` to ``end`` (seconds of day). With ``wrap`` an end
    earlier than the start means the next day (23:00 -> 01:00 = 2 h)."""
    diff = Fraction(end) - Fraction(start)
    if wrap and diff < 0:
        diff += DAY
    return Duration(diff)


def shift(time_of_day, delta: Duration) -> tuple[Fraction, int]:
    """Add a (signed) duration to a time of day. Returns ``(new_time, day_offset)``."""
    total = Fraction(time_of_day) + delta.seconds
    days = total // DAY
    return total - days * DAY, int(days)
