"""Exact, signed durations backed by :class:`fractions.Fraction` seconds."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import total_ordering
from typing import Iterable

from .units import BY_KEY, Unit, YearMode

F = Fraction


@total_ordering
@dataclass(frozen=True)
class Duration:
    """A signed amount of time, stored as an exact number of seconds."""

    seconds: Fraction = F(0)

    def __post_init__(self):
        object.__setattr__(self, "seconds", F(self.seconds))

    # -- constructors -----------------------------------------------------
    @classmethod
    def of(cls, value, unit: Unit | str = "s", mode: YearMode = YearMode.GREGORIAN) -> "Duration":
        u = BY_KEY[unit] if isinstance(unit, str) else unit
        return cls(F(value) * u.seconds(mode))

    @classmethod
    def from_parts(cls, mode: YearMode = YearMode.GREGORIAN, negative: bool = False,
                   **parts) -> "Duration":
        """``Duration.from_parts(h=1, min=30)``; keys are unit keys."""
        total = F(0)
        for key, value in parts.items():
            if value:
                total += F(value) * BY_KEY[key].seconds(mode)
        return cls(-total if negative else total)

    @classmethod
    def sum(cls, items: Iterable["Duration"]) -> "Duration":
        total = F(0)
        for d in items:
            total += d.seconds
        return cls(total)

    # -- arithmetic -------------------------------------------------------
    def __add__(self, other: "Duration") -> "Duration":
        return Duration(self.seconds + other.seconds)

    def __sub__(self, other: "Duration") -> "Duration":
        return Duration(self.seconds - other.seconds)

    def __neg__(self) -> "Duration":
        return Duration(-self.seconds)

    def __abs__(self) -> "Duration":
        return Duration(abs(self.seconds))

    def __mul__(self, factor) -> "Duration":
        if isinstance(factor, Duration):
            raise TypeError("cannot multiply two durations")
        return Duration(self.seconds * F(factor))

    __rmul__ = __mul__

    def __truediv__(self, other):
        """Duration / number -> Duration ; Duration / Duration -> Fraction (ratio)."""
        if isinstance(other, Duration):
            if other.seconds == 0:
                raise ZeroDivisionError("division by a zero duration")
            return self.seconds / other.seconds
        other = F(other)
        if other == 0:
            raise ZeroDivisionError("division by zero")
        return Duration(self.seconds / other)

    def __mod__(self, other: "Duration") -> "Duration":
        return Duration(self.seconds % other.seconds)

    def __lt__(self, other: "Duration") -> bool:
        return self.seconds < other.seconds

    def __bool__(self) -> bool:
        return self.seconds != 0

    # -- queries ----------------------------------------------------------
    @property
    def sign(self) -> int:
        return (self.seconds > 0) - (self.seconds < 0)

    def total(self, unit: Unit | str, mode: YearMode = YearMode.GREGORIAN) -> Fraction:
        u = BY_KEY[unit] if isinstance(unit, str) else unit
        return self.seconds / u.seconds(mode)

    def breakdown(self, keys: Iterable[str], mode: YearMode = YearMode.GREGORIAN,
                  keep_remainder: bool = True) -> list[tuple[Unit, Fraction]]:
        """Greedy decomposition of ``|self|`` into the given units (largest first).

        Every component but the last is an integer; the last one keeps the
        (possibly fractional) remainder when ``keep_remainder`` is true.
        """
        units = sorted((BY_KEY[k] for k in keys), key=lambda u: u.seconds(mode), reverse=True)
        rest = abs(self.seconds)
        out: list[tuple[Unit, Fraction]] = []
        for i, unit in enumerate(units):
            size = unit.seconds(mode)
            if i == len(units) - 1 and keep_remainder:
                out.append((unit, rest / size))
                rest = F(0)
            else:
                n = rest // size
                out.append((unit, F(n)))
                rest -= n * size
        return out

    def hms(self) -> tuple[int, int, int, int, Fraction]:
        """Return ``(sign, hours, minutes, seconds, fraction_of_second)``."""
        s = abs(self.seconds)
        whole = s.numerator // s.denominator
        frac = s - whole
        h, rem = divmod(whole, 3600)
        m, sec = divmod(rem, 60)
        return self.sign or 1, h, m, sec, frac

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return f"Duration({self.seconds})"


ZERO = Duration(0)
