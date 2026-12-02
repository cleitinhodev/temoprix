"""Time units and conventions.

Every unit is defined by an *exact* number of seconds (a :class:`Fraction`).
Calendar-like units (month, quarter, semester, year, decade, century,
millennium) depend on the chosen :class:`YearMode`:

* ``GREGORIAN`` - mean Gregorian year, 365.2425 days (default). A month is
  1/12 of it = 30.436875 days.
* ``JULIAN``    - Julian year, 365.25 days (used in astronomy; light-year).
  Month = 30.4375 days.
* ``COMMON``    - common (non-leap) year, 365 days. Month = 30.416666... days.
* ``COMMERCIAL``- commercial/banking year, 360 days. Month = 30 days.

Exact calendar arithmetic between real dates (e.g. "Jan 31 + 1 month") is
done in :mod:`temoprix.core.dates`, not here.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from enum import Enum
from fractions import Fraction

F = Fraction


class YearMode(str, Enum):
    GREGORIAN = "gregorian"
    JULIAN = "julian"
    COMMON = "common"
    COMMERCIAL = "commercial"


YEAR_DAYS: dict[YearMode, Fraction] = {
    YearMode.GREGORIAN: F(3652425, 10000),
    YearMode.JULIAN: F(36525, 100),
    YearMode.COMMON: F(365),
    YearMode.COMMERCIAL: F(360),
}

DAY = F(86400)


@dataclass(frozen=True)
class Unit:
    key: str
    symbol: str
    name_pt: str
    plural_pt: str
    name_en: str
    plural_en: str
    #: Fixed length in seconds; ``None`` when it depends on the year mode.
    fixed_seconds: Fraction | None = None
    #: Length as a multiple of one year (for calendar units).
    years: Fraction | None = None
    aliases: tuple[str, ...] = ()

    def seconds(self, mode: YearMode = YearMode.GREGORIAN) -> Fraction:
        if self.fixed_seconds is not None:
            return self.fixed_seconds
        assert self.years is not None
        return self.years * YEAR_DAYS[YearMode(mode)] * DAY

    @property
    def is_calendar(self) -> bool:
        return self.fixed_seconds is None

    def name(self, lang: str = "pt", plural: bool = True) -> str:
        if lang == "en":
            return self.plural_en if plural else self.name_en
        return self.plural_pt if plural else self.name_pt


def _u(key, symbol, npt, ppt, nen, pen, *, s=None, y=None, aliases=()):
    return Unit(key, symbol, npt, ppt, nen, pen,
                fixed_seconds=None if s is None else F(s),
                years=None if y is None else F(y), aliases=tuple(aliases))


UNITS: tuple[Unit, ...] = (
    _u("fs", "fs", "femtossegundo", "femtossegundos", "femtosecond", "femtoseconds",
       s=F(1, 10**15), aliases=("fs", "femtossegundo", "femtossegundos", "femtosegundo",
                                "femtosegundos", "femtosecond", "femtoseconds")),
    _u("ps", "ps", "picossegundo", "picossegundos", "picosecond", "picoseconds",
       s=F(1, 10**12), aliases=("ps", "picossegundo", "picossegundos", "picosegundo",
                                "picosegundos", "picosecond", "picoseconds")),
    _u("ns", "ns", "nanossegundo", "nanossegundos", "nanosecond", "nanoseconds",
       s=F(1, 10**9), aliases=("ns", "nanossegundo", "nanossegundos", "nanosegundo",
                               "nanosegundos", "nanosecond", "nanoseconds", "nsec")),
    _u("us", "µs", "microssegundo", "microssegundos", "microsecond", "microseconds",
       s=F(1, 10**6), aliases=("us", "µs", "μs", "microssegundo", "microssegundos",
                               "microsegundo", "microsegundos", "microsecond",
                               "microseconds", "usec")),
    _u("ms", "ms", "milissegundo", "milissegundos", "millisecond", "milliseconds",
       s=F(1, 1000), aliases=("ms", "milissegundo", "milissegundos", "milisegundo",
                              "milisegundos", "millisecond", "milliseconds", "msec")),
    _u("cs", "cs", "centésimo", "centésimos", "centisecond", "centiseconds",
       s=F(1, 100), aliases=("cs", "centesimo", "centesimos", "centissegundo",
                             "centissegundos", "centisecond", "centiseconds")),
    _u("ds", "ds", "décimo", "décimos", "decisecond", "deciseconds",
       s=F(1, 10), aliases=("ds", "decimo", "decimos", "decissegundo", "decissegundos",
                            "decisecond", "deciseconds")),
    _u("s", "s", "segundo", "segundos", "second", "seconds",
       s=1, aliases=("s", "seg", "segs", "segundo", "segundos", "sec", "secs",
                     "second", "seconds")),
    _u("min", "min", "minuto", "minutos", "minute", "minutes",
       s=60, aliases=("m", "min", "mins", "minuto", "minutos", "minute", "minutes")),
    _u("h", "h", "hora", "horas", "hour", "hours",
       s=3600, aliases=("h", "hr", "hrs", "hora", "horas", "hour", "hours")),
    _u("d", "d", "dia", "dias", "day", "days",
       s=86400, aliases=("d", "dia", "dias", "day", "days")),
    _u("wk", "sem", "semana", "semanas", "week", "weeks",
       s=7 * 86400, aliases=("w", "wk", "wks", "sem", "semana", "semanas", "week", "weeks")),
    _u("fortnight", "qz", "quinzena", "quinzenas", "fortnight", "fortnights",
       s=14 * 86400, aliases=("qz", "quinzena", "quinzenas", "fortnight", "fortnights")),
    _u("month", "mês", "mês", "meses", "month", "months",
       y=F(1, 12), aliases=("mo", "mes", "meses", "month", "months", "mth")),
    _u("bimester", "bim", "bimestre", "bimestres", "bimester", "bimesters",
       y=F(1, 6), aliases=("bim", "bimestre", "bimestres", "bimester", "bimesters")),
    _u("quarter", "tri", "trimestre", "trimestres", "quarter", "quarters",
       y=F(1, 4), aliases=("tri", "trimestre", "trimestres", "quarter", "quarters", "qtr")),
    _u("semester", "smt", "semestre", "semestres", "semester", "semesters",
       y=F(1, 2), aliases=("smt", "semestre", "semestres", "semester", "semesters")),
    _u("year", "a", "ano", "anos", "year", "years",
       y=1, aliases=("a", "y", "yr", "yrs", "ano", "anos", "year", "years")),
    _u("decade", "déc", "década", "décadas", "decade", "decades",
       y=10, aliases=("dec", "decada", "decadas", "decade", "decades")),
    _u("century", "séc", "século", "séculos", "century", "centuries",
       y=100, aliases=("sc", "seculo", "seculos", "century", "centuries", "cent")),
    _u("millennium", "mil", "milênio", "milênios", "millennium", "millennia",
       y=1000, aliases=("mil", "milenio", "milenios", "millennium", "millennia",
                        "millenniums", "ka")),
)

BY_KEY: dict[str, Unit] = {u.key: u for u in UNITS}


def normalize_token(text: str) -> str:
    """Lower-case, strip accents and unify the micro sign."""
    text = text.strip().lower().replace("µ", "u").replace("μ", "u")
    text = unicodedata.normalize("NFKD", text)
    return "".join(c for c in text if not unicodedata.combining(c))


_ALIASES: dict[str, Unit] = {}
for _unit in UNITS:
    for _alias in _unit.aliases + (_unit.key, _unit.symbol):
        _ALIASES.setdefault(normalize_token(_alias), _unit)


def find_unit(token: str) -> Unit | None:
    """Resolve a unit name/alias/symbol in PT or EN (accents optional)."""
    norm = normalize_token(token)
    if norm in _ALIASES:
        return _ALIASES[norm]
    if norm.endswith(".") and norm[:-1] in _ALIASES:
        return _ALIASES[norm[:-1]]
    return None


def get(key: str) -> Unit:
    return BY_KEY[key]


def convert(value: Fraction | int, from_unit: Unit | str, to_unit: Unit | str,
            mode: YearMode = YearMode.GREGORIAN) -> Fraction:
    """Convert ``value`` between units exactly."""
    fu = BY_KEY[from_unit] if isinstance(from_unit, str) else from_unit
    tu = BY_KEY[to_unit] if isinstance(to_unit, str) else to_unit
    return F(value) * fu.seconds(mode) / tu.seconds(mode)


#: Units used to break a duration into a readable list (largest first).
BREAKDOWN_FULL = ("millennium", "century", "year", "month", "wk", "d", "h", "min",
                  "s", "ms", "us", "ns")
BREAKDOWN_DAYS = ("d", "h", "min", "s", "ms", "us", "ns")
