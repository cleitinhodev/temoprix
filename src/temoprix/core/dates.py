"""Calendar-correct date & datetime arithmetic (proleptic Gregorian calendar)."""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Iterable

WEEKDAYS_PT = ("segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
               "sexta-feira", "sábado", "domingo")
WEEKDAYS_EN = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
MONTHS_PT = ("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
             "agosto", "setembro", "outubro", "novembro", "dezembro")
MONTHS_EN = ("January", "February", "March", "April", "May", "June", "July",
             "August", "September", "October", "November", "December")


def weekday_name(d: date, lang: str = "pt") -> str:
    return (WEEKDAYS_EN if lang == "en" else WEEKDAYS_PT)[d.weekday()]


def month_name(month: int, lang: str = "pt") -> str:
    return (MONTHS_EN if lang == "en" else MONTHS_PT)[month - 1]


def is_leap(year: int) -> bool:
    return calendar.isleap(year)


def days_in_month(year: int, month: int) -> int:
    return calendar.monthrange(year, month)[1]


def add_months(d, months: int):
    """Add calendar months, clamping the day (31 Jan + 1 month = 28/29 Feb).

    Works for :class:`date` and :class:`datetime`.
    """
    index = d.year * 12 + (d.month - 1) + months
    year, month0 = divmod(index, 12)
    if not 1 <= year <= 9999:
        raise OverflowError("date out of range")
    day = min(d.day, days_in_month(year, month0 + 1))
    return d.replace(year=year, month=month0 + 1, day=day)


def add_years(d, years: int):
    return add_months(d, 12 * years)


@dataclass(frozen=True)
class CalendarDelta:
    """Difference expressed in calendar units, all fields non-negative."""

    sign: int
    years: int
    months: int
    days: int
    hours: int = 0
    minutes: int = 0
    seconds: int = 0
    microseconds: int = 0

    @property
    def weeks_and_days(self) -> tuple[int, int]:
        return divmod(self.days, 7)

    @property
    def total_months(self) -> int:
        return self.years * 12 + self.months


def _as_datetime(x) -> datetime:
    if isinstance(x, datetime):
        return x
    return datetime.combine(x, time())


def calendar_diff(start, end) -> CalendarDelta:
    """``end - start`` as years/months/days/h/m/s (like ``dateutil.relativedelta``).

    Months are counted from ``start`` with day clamping; the result satisfies
    ``add_period(start, years, months, days, ...) == end`` when sign is +1.
    """
    a, b = _as_datetime(start), _as_datetime(end)
    sign = 1
    if b < a:
        a, b = b, a
        sign = -1
    months = (b.year - a.year) * 12 + (b.month - a.month)
    candidate = add_months(a, months)
    while candidate > b:
        months -= 1
        candidate = add_months(a, months)
    rest = b - candidate
    secs = rest.seconds
    return CalendarDelta(sign, months // 12, months % 12, rest.days,
                         secs // 3600, (secs % 3600) // 60, secs % 60, rest.microseconds)


def add_period(d, years: int = 0, months: int = 0, weeks: int = 0, days: int = 0,
               hours: int = 0, minutes: int = 0, seconds: int = 0, subtract: bool = False):
    """Add (or subtract) a period: years/months first (clamped), then the rest."""
    k = -1 if subtract else 1
    out = add_months(d, k * (12 * years + months))
    delta = timedelta(weeks=weeks, days=days, hours=hours, minutes=minutes, seconds=seconds)
    if isinstance(out, datetime):
        return out + k * delta
    if delta.seconds or delta.microseconds:
        return _as_datetime(out) + k * delta
    return out + k * delta


@dataclass(frozen=True)
class DateInfo:
    date: date
    weekday: int          # 0 = Monday
    day_of_year: int
    days_in_year: int
    days_left_in_year: int
    iso_year: int
    iso_week: int
    iso_weekday: int
    quarter: int
    semester: int
    leap_year: bool
    days_in_month: int
    julian_day: int       # Julian Day Number at noon
    unix_timestamp: int   # seconds at 00:00 UTC


def date_info(d: date) -> DateInfo:
    iso = d.isocalendar()
    diy = 366 if is_leap(d.year) else 365
    doy = d.timetuple().tm_yday
    jdn = d.toordinal() + 1721425
    unix = (d - date(1970, 1, 1)).days * 86400
    return DateInfo(d, d.weekday(), doy, diy, diy - doy, iso[0], iso[1], iso[2],
                    (d.month - 1) // 3 + 1, 1 if d.month <= 6 else 2, is_leap(d.year),
                    days_in_month(d.year, d.month), jdn, unix)


# --------------------------------------------------------------------------
# Holidays & business days
# --------------------------------------------------------------------------

def easter(year: int) -> date:
    """Gregorian Easter Sunday (anonymous Gregorian / Meeus algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l_ = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_) // 451
    month, day = divmod(h + l_ - 7 * m + 114, 31)
    return date(year, month, day + 1)


def brazil_holidays(year: int, include_optional: bool = False) -> dict[date, str]:
    """Brazilian national holidays (and optionally the usual *pontos facultativos*)."""
    e = easter(year)
    hol = {
        date(year, 1, 1): "Confraternização Universal",
        e - timedelta(days=2): "Sexta-feira Santa",
        date(year, 4, 21): "Tiradentes",
        date(year, 5, 1): "Dia do Trabalho",
        date(year, 9, 7): "Independência do Brasil",
        date(year, 10, 12): "Nossa Senhora Aparecida",
        date(year, 11, 2): "Finados",
        date(year, 11, 15): "Proclamação da República",
        date(year, 12, 25): "Natal",
    }
    if year >= 2024:
        hol[date(year, 11, 20)] = "Dia Nacional de Zumbi e da Consciência Negra"
    if include_optional:
        hol[e - timedelta(days=48)] = "Carnaval (segunda-feira)"
        hol[e - timedelta(days=47)] = "Carnaval (terça-feira)"
        hol[e - timedelta(days=46)] = "Quarta-feira de Cinzas (até 14h)"
        hol[e + timedelta(days=60)] = "Corpus Christi"
        hol[date(year, 10, 28)] = "Dia do Servidor Público"
        hol[date(year, 12, 24)] = "Véspera de Natal"
        hol[date(year, 12, 31)] = "Véspera de Ano-Novo"
    return dict(sorted(hol.items()))


def parse_holiday_lines(text: str, years: Iterable[int]) -> set[date]:
    """Parse custom holidays: one per line, ``dd/mm/aaaa`` or ``dd/mm`` (every year)
    or ISO ``aaaa-mm-dd``. Anything after the date is a free comment."""
    out: set[date] = set()
    years = list(years)
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        token = line.split()[0]
        try:
            if "-" in token and len(token.split("-")[0]) == 4:
                y, m, dd = (int(p) for p in token.split("-"))
                out.add(date(y, m, dd))
            else:
                parts = [int(p) for p in token.replace(".", "/").split("/")]
                if len(parts) == 3:
                    out.add(date(parts[2], parts[1], parts[0]))
                elif len(parts) == 2:
                    for y in years:
                        try:
                            out.add(date(y, parts[1], parts[0]))
                        except ValueError:
                            pass
        except ValueError:
            continue
    return out


def is_business_day(d: date, holidays: set[date] | frozenset = frozenset(),
                    weekend: tuple[int, ...] = (5, 6)) -> bool:
    return d.weekday() not in weekend and d not in holidays


def business_days_between(start: date, end: date, holidays=frozenset(),
                          include_start: bool = False, include_end: bool = True,
                          weekend: tuple[int, ...] = (5, 6)) -> int:
    """Count business days between two dates (signed if ``end < start``)."""
    sign = 1
    if end < start:
        start, end = end, start
        sign = -1
        include_start, include_end = include_end, include_start
    first = start if include_start else start + timedelta(days=1)
    last = end if include_end else end - timedelta(days=1)
    if last < first:
        return 0
    total_days = (last - first).days + 1
    full_weeks, extra = divmod(total_days, 7)
    count = full_weeks * (7 - len(weekend))
    for i in range(extra):
        if (first + timedelta(days=full_weeks * 7 + i)).weekday() not in weekend:
            count += 1
    for h in holidays:
        if first <= h <= last and h.weekday() not in weekend:
            count -= 1
    return sign * count


def add_business_days(start: date, n: int, holidays=frozenset(),
                      weekend: tuple[int, ...] = (5, 6)) -> date:
    """Move ``n`` business days forward (or backward when negative)."""
    step = 1 if n >= 0 else -1
    remaining = abs(n)
    d = start
    while remaining:
        d += timedelta(days=step)
        if is_business_day(d, holidays, weekend):
            remaining -= 1
    return d


def weekday_counts(start: date, end: date) -> list[int]:
    """How many Mondays..Sundays there are in ``[start, end]`` (inclusive)."""
    if end < start:
        start, end = end, start
    total = (end - start).days + 1
    weeks, extra = divmod(total, 7)
    counts = [weeks] * 7
    for i in range(extra):
        counts[(start.weekday() + i) % 7] += 1
    return counts


# --------------------------------------------------------------------------
# Age
# --------------------------------------------------------------------------

ZODIAC = (  # (month, day) start, PT, EN
    ((1, 20), "Aquário", "Aquarius"), ((2, 19), "Peixes", "Pisces"),
    ((3, 21), "Áries", "Aries"), ((4, 20), "Touro", "Taurus"),
    ((5, 21), "Gêmeos", "Gemini"), ((6, 21), "Câncer", "Cancer"),
    ((7, 23), "Leão", "Leo"), ((8, 23), "Virgem", "Virgo"),
    ((9, 23), "Libra", "Libra"), ((10, 23), "Escorpião", "Scorpio"),
    ((11, 22), "Sagitário", "Sagittarius"), ((12, 22), "Capricórnio", "Capricorn"),
)

CHINESE_PT = ("Rato", "Boi", "Tigre", "Coelho", "Dragão", "Serpente", "Cavalo",
              "Cabra", "Macaco", "Galo", "Cão", "Porco")
CHINESE_EN = ("Rat", "Ox", "Tiger", "Rabbit", "Dragon", "Snake", "Horse",
              "Goat", "Monkey", "Rooster", "Dog", "Pig")


def zodiac_sign(d: date, lang: str = "pt") -> str:
    md = (d.month, d.day)
    sign = ZODIAC[-1]  # Capricorn (Dec 22 - Jan 19)
    for entry in ZODIAC:
        if md >= entry[0]:
            sign = entry
    return sign[2] if lang == "en" else sign[1]


def chinese_zodiac(year: int, lang: str = "pt") -> str:
    """Animal by Gregorian year (approximation: ignores the lunar new year date)."""
    return (CHINESE_EN if lang == "en" else CHINESE_PT)[(year - 4) % 12]


@dataclass(frozen=True)
class AgeInfo:
    years: int
    months: int
    days: int
    total_days: int
    total_weeks: int
    total_months: int
    total_hours: int
    next_birthday: date
    days_to_next_birthday: int
    next_age: int
    born_weekday: int


def birthday_in_year(birth: date, year: int) -> date:
    """Birthday in ``year``; 29 Feb falls on 28 Feb in common years."""
    return add_years(birth, year - birth.year)


def age(birth: date, on: date) -> AgeInfo:
    if on < birth:
        raise ValueError("reference date before birth")
    cd = calendar_diff(birth, on)
    total_days = (on - birth).days
    nb = birthday_in_year(birth, on.year)
    if nb < on:
        nb = birthday_in_year(birth, on.year + 1)
    elif nb == on:
        pass
    next_age = nb.year - birth.year
    return AgeInfo(cd.years, cd.months, cd.days, total_days, total_days // 7,
                   cd.total_months, total_days * 24, nb, (nb - on).days, next_age,
                   birth.weekday())
