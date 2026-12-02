from datetime import datetime, timedelta

from temoprix.core import timezones as TZ


def test_convert_sao_paulo_to_tokyo():
    src, dst = TZ.convert(datetime(2026, 12, 2, 9, 0), "America/Sao_Paulo", "Asia/Tokyo")
    assert dst.local.replace(tzinfo=None) == datetime(2026, 12, 2, 21, 0)
    assert src.offset == "UTC-03:00" and dst.offset == "UTC+09:00"


def test_dst_new_york():
    _, dst = TZ.convert(datetime(2026, 7, 1, 12, 0), "UTC", "America/New_York")
    assert dst.local.hour == 8 and dst.dst
    _, dst = TZ.convert(datetime(2026, 1, 1, 12, 0), "UTC", "America/New_York")
    assert dst.local.hour == 7 and not dst.dst


def test_gap_and_overlap():
    gap = TZ.localize(datetime(2026, 3, 8, 2, 30), "America/New_York")
    assert gap.nonexistent
    overlap = TZ.localize(datetime(2026, 11, 1, 1, 30), "America/New_York")
    assert overlap.ambiguous and not overlap.nonexistent
    normal = TZ.localize(datetime(2026, 6, 1, 12, 0), "America/New_York")
    assert not normal.ambiguous and not normal.nonexistent


def test_offsets():
    assert TZ.format_offset(timedelta(hours=5, minutes=30)) == "UTC+05:30"
    assert TZ.format_offset(timedelta(hours=-3)) == "UTC-03:00"
    diff = TZ.offset_difference("America/Sao_Paulo", "Asia/Kolkata", datetime(2026, 12, 2, 12, 0))
    assert diff == timedelta(hours=8, minutes=30)


def test_zone_list():
    zones = TZ.all_zones()
    assert "America/Sao_Paulo" in zones and "Asia/Tokyo" in zones
    for z, _, _ in TZ.COMMON_ZONES:
        TZ.zone(z)
    assert TZ.now_in("UTC").offset == "UTC+00:00"
