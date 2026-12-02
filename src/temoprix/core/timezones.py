"""Time-zone conversion based on :mod:`zoneinfo` (IANA database, ``tzdata`` on Windows)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from zoneinfo import ZoneInfo, available_timezones

#: Friendly shortlist (IANA id, PT label, EN label)
COMMON_ZONES: tuple[tuple[str, str, str], ...] = (
    ("America/Sao_Paulo", "Brasília / São Paulo", "Brasília / São Paulo"),
    ("America/Manaus", "Manaus (AM)", "Manaus (Brazil)"),
    ("America/Rio_Branco", "Rio Branco (AC)", "Rio Branco (Brazil)"),
    ("America/Noronha", "Fernando de Noronha", "Fernando de Noronha"),
    ("America/Fortaleza", "Fortaleza", "Fortaleza"),
    ("America/Cuiaba", "Cuiabá (MT)", "Cuiabá (Brazil)"),
    ("Europe/Lisbon", "Lisboa", "Lisbon"),
    ("Europe/London", "Londres", "London"),
    ("Europe/Madrid", "Madri", "Madrid"),
    ("Europe/Paris", "Paris", "Paris"),
    ("Europe/Berlin", "Berlim", "Berlin"),
    ("Europe/Moscow", "Moscou", "Moscow"),
    ("Africa/Luanda", "Luanda", "Luanda"),
    ("Africa/Maputo", "Maputo", "Maputo"),
    ("America/New_York", "Nova York", "New York"),
    ("America/Chicago", "Chicago", "Chicago"),
    ("America/Denver", "Denver", "Denver"),
    ("America/Los_Angeles", "Los Angeles", "Los Angeles"),
    ("America/Mexico_City", "Cidade do México", "Mexico City"),
    ("America/Buenos_Aires", "Buenos Aires", "Buenos Aires"),
    ("America/Santiago", "Santiago", "Santiago"),
    ("America/Bogota", "Bogotá", "Bogotá"),
    ("Asia/Dubai", "Dubai", "Dubai"),
    ("Asia/Kolkata", "Índia (Kolkata)", "India (Kolkata)"),
    ("Asia/Shanghai", "China (Xangai)", "China (Shanghai)"),
    ("Asia/Tokyo", "Tóquio", "Tokyo"),
    ("Asia/Seoul", "Seul", "Seoul"),
    ("Australia/Sydney", "Sydney", "Sydney"),
    ("Pacific/Auckland", "Auckland", "Auckland"),
    ("UTC", "UTC", "UTC"),
)


@lru_cache(maxsize=1)
def all_zones() -> list[str]:
    return sorted(z for z in available_timezones() if "/" in z or z == "UTC")


def zone(name: str):
    if name.upper() == "UTC":
        return timezone.utc
    return ZoneInfo(name)


def format_offset(delta: timedelta | None) -> str:
    if delta is None:
        return "UTC"
    total = int(delta.total_seconds())
    sign = "+" if total >= 0 else "-"
    total = abs(total)
    h, rem = divmod(total, 3600)
    m = rem // 60
    return f"UTC{sign}{h:02d}:{m:02d}"


@dataclass(frozen=True)
class ZoneTime:
    zone: str
    local: datetime
    offset: str
    abbreviation: str
    dst: bool
    nonexistent: bool  # local time skipped by a DST jump
    ambiguous: bool    # local time happens twice (DST end)


def localize(naive: datetime, zone_name: str) -> ZoneTime:
    """Attach a zone to a naive local datetime, flagging DST gaps/overlaps."""
    tz = zone(zone_name)
    aware0 = naive.replace(tzinfo=tz, fold=0)
    aware1 = naive.replace(tzinfo=tz, fold=1)
    ambiguous = aware0.utcoffset() != aware1.utcoffset()
    roundtrip = aware0.astimezone(timezone.utc).astimezone(tz).replace(tzinfo=None)
    nonexistent = roundtrip != naive
    return _zt(zone_name, aware0, nonexistent, ambiguous and not nonexistent)


def _zt(zone_name: str, aware: datetime, nonexistent=False, ambiguous=False) -> ZoneTime:
    dst = bool(aware.dst()) if aware.dst() is not None else False
    return ZoneTime(zone_name, aware, format_offset(aware.utcoffset()),
                    aware.tzname() or "", dst, nonexistent, ambiguous)


def convert(naive: datetime, from_zone: str, to_zone: str) -> tuple[ZoneTime, ZoneTime]:
    """Convert a wall-clock time in ``from_zone`` to ``to_zone``."""
    src = localize(naive, from_zone)
    dst_dt = src.local.astimezone(zone(to_zone))
    return src, _zt(to_zone, dst_dt)


def now_in(zone_name: str) -> ZoneTime:
    return _zt(zone_name, datetime.now(timezone.utc).astimezone(zone(zone_name)))


def offset_difference(a: str, b: str, at: datetime | None = None) -> timedelta:
    """How far zone ``b`` is ahead of zone ``a`` at instant ``at`` (UTC now by default)."""
    at = at or datetime.now(timezone.utc)
    if at.tzinfo is None:
        at = at.replace(tzinfo=timezone.utc)
    return at.astimezone(zone(b)).utcoffset() - at.astimezone(zone(a)).utcoffset()
