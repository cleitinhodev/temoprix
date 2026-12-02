"""Formatting helpers for exact numbers and durations."""

from __future__ import annotations

from decimal import Decimal, localcontext
from fractions import Fraction

from .duration import Duration
from .units import BY_KEY, YearMode

F = Fraction


def round_half_up(value: Fraction, digits: int = 0) -> Fraction:
    """Round a fraction to ``digits`` decimals, halves away from zero."""
    scale = 10 ** digits
    scaled = abs(value) * scale
    n = (scaled + F(1, 2)).__floor__()
    result = F(n, scale)
    return -result if value < 0 else result


def _group(int_part: str, sep: str) -> str:
    out = []
    while len(int_part) > 3:
        out.insert(0, int_part[-3:])
        int_part = int_part[:-3]
    out.insert(0, int_part)
    return sep.join(out)


def format_number(value, decimals: int = 10, decimal_sep: str = ",",
                  group: bool = True, sci_low: Fraction = F(1, 10**6),
                  sci_high: Fraction = F(10**15), sig_digits: int = 12,
                  approx_mark: bool = False) -> str:
    """Format an exact number for humans.

    * up to ``decimals`` decimal places, trailing zeros removed;
    * scientific notation (``1,5E-20``) for very small / very large values;
    * optional ``≈`` prefix when the shown value is not exact.
    """
    value = F(value)
    thousands = "." if decimal_sep == "," else ","
    if value == 0:
        return "0"
    a = abs(value)
    if a < sci_low or a >= sci_high:
        with localcontext() as ctx:
            ctx.prec = sig_digits
            d = Decimal(value.numerator) / Decimal(value.denominator)
        mantissa, _, exp = f"{d:E}".partition("E")
        if "." in mantissa:
            mantissa = mantissa.rstrip("0").rstrip(".")
        exact = F(Decimal(f"{mantissa}E{exp}")) == value
        text = f"{mantissa}E{int(exp)}".replace(".", decimal_sep)
        return ("≈ " if approx_mark and not exact else "") + text
    rounded = round_half_up(value, decimals)
    exact = rounded == value
    sign = "-" if rounded < 0 else ""
    r = abs(rounded)
    int_part = r.numerator // r.denominator
    frac = r - int_part
    frac_digits = ""
    if frac:
        frac_digits = str((frac * 10 ** decimals).numerator).rjust(decimals, "0").rstrip("0")
    int_text = _group(str(int_part), thousands) if group else str(int_part)
    text = sign + int_text + (decimal_sep + frac_digits if frac_digits else "")
    if text in ("-0", ""):
        text = "0"
    return ("≈ " if approx_mark and not exact else "") + text


def format_clock(d: Duration, frac_digits: int | None = None, show_days: bool = False,
                 decimal_sep: str = ",", plus_sign: bool = False) -> str:
    """``[-][D d ]HH:MM:SS[,fff]`` with zero padding and unlimited hours.

    ``frac_digits=None`` shows the needed fraction digits (max 9, rounded);
    an integer forces exactly that many digits.
    """
    s = abs(d.seconds)
    digits = 9 if frac_digits is None else frac_digits
    s = round_half_up(s, digits)
    whole = s.numerator // s.denominator
    frac = s - whole
    days = 0
    if show_days:
        days, whole = divmod(whole, 86400)
    h, rem = divmod(whole, 3600)
    m, sec = divmod(rem, 60)
    text = f"{h:02d}:{m:02d}:{sec:02d}"
    if days:
        text = f"{days}d {text}"
    if digits:
        frac_str = str((frac * 10 ** digits).numerator).rjust(digits, "0")
        if frac_digits is None:
            frac_str = frac_str.rstrip("0")
        if frac_str:
            text += decimal_sep + frac_str
    if d.seconds < 0 and (s != 0):
        text = "-" + text
    elif plus_sign and d.seconds > 0:
        text = "+" + text
    return text


def format_hm(d: Duration) -> str:
    """``HH:MM`` rounded to the nearest minute (sign kept)."""
    minutes = round_half_up(abs(d.seconds) / 60)
    h, m = divmod(int(minutes), 60)
    return ("-" if d.seconds < 0 and minutes else "") + f"{h:02d}:{m:02d}"


def format_verbose(d: Duration, keys=("year", "month", "d", "h", "min", "s", "ms", "us", "ns"),
                   lang: str = "pt", mode: YearMode = YearMode.GREGORIAN,
                   decimal_sep: str = ",", max_parts: int | None = None) -> str:
    """Readable text such as ``1 dia, 2 horas e 3 minutos``."""
    parts = d.breakdown(keys, mode=mode, keep_remainder=True)
    pieces = []
    for unit, value in parts:
        if value == 0:
            continue
        shown = format_number(value, decimals=3, decimal_sep=decimal_sep)
        if shown == "0":
            continue
        plural = value != 1
        pieces.append(f"{shown} {unit.name(lang, plural)}")
    if max_parts:
        pieces = pieces[:max_parts]
    if not pieces:
        smallest = BY_KEY[keys[-1]]
        return f"0 {smallest.name(lang, True)}"
    joiner = " e " if lang == "pt" else " and "
    text = pieces[0] if len(pieces) == 1 else ", ".join(pieces[:-1]) + joiner + pieces[-1]
    return ("-" if d.seconds < 0 else "") + text


def format_compact(d: Duration, keys=("d", "h", "min", "s", "ms", "us", "ns"),
                   mode: YearMode = YearMode.GREGORIAN, decimal_sep: str = ",") -> str:
    """Compact text such as ``2d 3h 4min 5s``."""
    parts = d.breakdown(keys, mode=mode, keep_remainder=True)
    pieces = []
    for unit, value in parts:
        if value:
            shown = format_number(value, decimals=3, decimal_sep=decimal_sep, group=False)
            if shown != "0":
                pieces.append(f"{shown}{unit.symbol}")
    if not pieces:
        return "0s"
    return ("-" if d.seconds < 0 else "") + " ".join(pieces)
