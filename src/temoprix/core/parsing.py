"""Flexible, forgiving parser for durations and numbers.

Accepted examples (PT and EN, accents optional, ``,`` or ``.`` as decimal):

* ``1:30`` (h:mm), ``1:30:15`` (h:mm:ss), ``2:01:30:15`` (d:hh:mm:ss),
  ``00:00:01,5`` / ``00:00:01.250``
* ``1h30m``, ``1h30`` (bare number after a unit = next smaller unit),
  ``90 min``, ``2d 3h``, ``1,5 h``, ``2 anos 3 meses``, ``3 weeks``
* ``500 ms``, ``250µs``, ``10 ns``, ``1e-9 s``
* ``-1:00`` and ``- 2h`` (negative), ``2h + 30min - 5min``
* a bare number uses the ``default_unit`` (hours by default)
"""

from __future__ import annotations

import re
from fractions import Fraction

from .duration import Duration
from .units import BY_KEY, UNITS, Unit, YearMode, find_unit

F = Fraction


class ParseError(ValueError):
    """Raised for invalid input. ``code`` is stable; ``detail`` is the offending text."""

    def __init__(self, code: str, detail: str = ""):
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code
        self.detail = detail


_NUMBER = r"\d+(?:[.,]\d+)*(?:[eE][+-]?\d+)?|[.,]\d+(?:[eE][+-]?\d+)?"
_NUMBER_RE = re.compile(rf"^\s*([+-]?)\s*({_NUMBER})\s*$")
_CLOCK_RE = re.compile(r"(?<![\w.,])(\d+(?:[.,]\d+)?(?::\d+(?:[.,]\d+)?){1,3})(?![\w:])")
_TOKEN_RE = re.compile(r"(\d+(?:[.,]\d+)*(?:[eE][+-]?\d+)?(?:\s*/\s*\d+(?:[.,]\d+)?)?)\s*([^\W\d_]+\.?|µs|μs)?", re.UNICODE)

# next smaller unit for "1h30" style inputs
_NEXT_SMALLER = {"millennium": "century", "century": "decade", "decade": "year",
                 "year": "month", "semester": "month", "quarter": "month",
                 "bimester": "month", "month": "d", "fortnight": "d", "wk": "d",
                 "d": "h", "h": "min", "min": "s", "s": "ms", "ds": "cs", "cs": "ms",
                 "ms": "us", "us": "ns", "ns": "ps", "ps": "fs"}

_CONNECTORS = {"e", "and", "mais", "plus", "+", ",", ";", "&"}


def parse_number(text: str) -> Fraction:
    """Parse ``1,5`` / ``1.5`` / ``1.234,5`` / ``1,234.5`` / ``1e-3`` / ``1/3`` exactly."""
    if text is None:
        raise ParseError("empty")
    raw = text.strip().replace(" ", "").replace("\u00a0", "").replace("_", "")
    if not raw:
        raise ParseError("empty")
    if raw.count("/") == 1:
        a, b = raw.split("/")
        den = parse_number(b)
        if den == 0:
            raise ParseError("division_by_zero", text)
        return parse_number(a) / den
    m = _NUMBER_RE.match(raw)
    if not m:
        raise ParseError("invalid_number", text)
    sign, body = m.groups()
    return -_number_body(body) if sign == "-" else _number_body(body)


def _number_body(body: str) -> Fraction:
    mantissa, exp = body, ""
    em = re.search(r"[eE]([+-]?\d+)$", body)
    if em:
        mantissa, exp = body[:em.start()], em.group(1)
    dots, commas = mantissa.count("."), mantissa.count(",")
    if dots and commas:
        dec = "." if mantissa.rfind(".") > mantissa.rfind(",") else ","
        thousands = "," if dec == "." else "."
        mantissa = mantissa.replace(thousands, "").replace(dec, ".")
    elif dots > 1 or commas > 1:
        mantissa = mantissa.replace(".", "").replace(",", "")
    else:
        mantissa = mantissa.replace(",", ".")
    value = F(mantissa)
    if exp:
        value *= F(10) ** int(exp)
    return value


def _parse_clock(text: str) -> Fraction:
    parts = text.split(":")
    nums = [_number_body(p) for p in parts]
    for n in nums[:-1]:
        if n.denominator != 1:
            raise ParseError("invalid_clock", text)
    if len(nums) == 2:      # h:mm
        h, m = nums
        return h * 3600 + m * 60
    if len(nums) == 3:      # h:mm:ss
        h, m, s = nums
        return h * 3600 + m * 60 + s
    d, h, m, s = nums       # d:hh:mm:ss
    return d * 86400 + h * 3600 + m * 60 + s


def _parse_term(text: str, default_unit: Unit, mode: YearMode) -> Fraction:
    """Parse a single signless term (clock or unit tokens)."""
    total = F(0)
    pos = 0
    work = text.strip()
    if not work:
        raise ParseError("empty")
    # clock fragments first
    clocks = list(_CLOCK_RE.finditer(work))
    for cm in clocks:
        total += _parse_clock(cm.group(1))
    if clocks:
        work = _CLOCK_RE.sub(" ", work)
    last_unit: Unit | None = None
    found_any = bool(clocks)
    while pos < len(work):
        ch = work[pos]
        if ch.isspace():
            pos += 1
            continue
        m = _TOKEN_RE.match(work, pos)
        if not m:
            # allow textual connectors between tokens
            word = re.match(r"[^\W\d_]+|[+,;&]", work[pos:], re.UNICODE)
            if word and word.group(0).lower() in _CONNECTORS:
                pos += word.end()
                continue
            raise ParseError("invalid", work[pos:].strip())
        number_text, unit_text = m.group(1), m.group(2)
        if "/" in number_text:
            num, den = (_number_body(x.strip()) for x in number_text.split("/"))
            if den == 0:
                raise ParseError("division_by_zero", number_text)
            value = num / den
        else:
            value = _number_body(number_text)
        if unit_text:
            unit = find_unit(unit_text)
            if unit is None:
                # "1h30e" etc. -> try trailing connector
                raise ParseError("unknown_unit", unit_text)
        elif last_unit is not None and last_unit.key in _NEXT_SMALLER:
            unit = BY_KEY[_NEXT_SMALLER[last_unit.key]]
        else:
            unit = default_unit
        total += value * unit.seconds(mode)
        last_unit = unit
        found_any = True
        pos = m.end()
        # skip a connector right after a token ("1h e 30min")
    if not found_any:
        raise ParseError("invalid", text)
    return total


_SPLIT_RE = re.compile(r"\s*([+-])\s*")


def parse_duration(text: str, default_unit: Unit | str = "h",
                   mode: YearMode = YearMode.GREGORIAN) -> Duration:
    """Parse free text into an exact :class:`Duration` (see module docstring)."""
    if text is None or not text.strip():
        raise ParseError("empty")
    du = BY_KEY[default_unit] if isinstance(default_unit, str) else default_unit
    s = text.strip().replace("\u2212", "-").replace("\u00a0", " ")
    # split on +/- that act as operators (not exponent signs like 1e-3)
    tokens: list[tuple[int, str]] = []
    sign = 1
    buf = ""
    i = 0
    while i < len(s):
        c = s[i]
        if c in "+-" and not (i > 0 and s[i - 1] in "eE" and i > 1 and s[i - 2].isdigit()):
            if buf.strip():
                tokens.append((sign, buf))
                buf = ""
                sign = 1
            sign = -sign if c == "-" else sign
            i += 1
            continue
        buf += c
        i += 1
    if buf.strip():
        tokens.append((sign, buf))
    if not tokens:
        raise ParseError("invalid", text)
    total = F(0)
    for sgn, term in tokens:
        total += sgn * _parse_term(term, du, mode)
    return Duration(total)


def try_parse_duration(text: str, default_unit="h", mode=YearMode.GREGORIAN):
    try:
        return parse_duration(text, default_unit, mode)
    except (ParseError, ValueError, ZeroDivisionError):
        return None


ALL_UNIT_KEYS = tuple(u.key for u in UNITS)
