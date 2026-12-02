from datetime import date, datetime

import pytest

from temoprix.core import dates as D


def test_add_months_clamps():
    assert D.add_months(date(2024, 1, 31), 1) == date(2024, 2, 29)
    assert D.add_months(date(2023, 1, 31), 1) == date(2023, 2, 28)
    assert D.add_months(date(2024, 3, 31), -1) == date(2024, 2, 29)
    assert D.add_months(date(2024, 12, 15), 1) == date(2025, 1, 15)
    assert D.add_months(date(2024, 1, 15), -13) == date(2022, 12, 15)
    assert D.add_years(date(2024, 2, 29), 1) == date(2025, 2, 28)
    assert D.add_years(date(2024, 2, 29), 4) == date(2028, 2, 29)


def test_add_months_overflow():
    with pytest.raises(OverflowError):
        D.add_months(date(9999, 12, 1), 1)


@pytest.mark.parametrize("a,b,ymd", [
    (date(2000, 1, 1), date(2026, 12, 2), (26, 11, 1)),
    (date(2024, 1, 31), date(2024, 3, 1), (0, 1, 1)),
    (date(2024, 2, 29), date(2025, 2, 28), (1, 0, 0)),
    (date(2023, 12, 25), date(2023, 12, 25), (0, 0, 0)),
    (date(2020, 5, 10), date(2021, 5, 9), (0, 11, 29)),
])
def test_calendar_diff(a, b, ymd):
    cd = D.calendar_diff(a, b)
    assert (cd.years, cd.months, cd.days) == ymd
    assert cd.sign == 1


def test_calendar_diff_negative_and_time():
    cd = D.calendar_diff(datetime(2024, 1, 2, 10, 30), datetime(2024, 1, 1, 8, 0))
    assert cd.sign == -1
    assert (cd.years, cd.months, cd.days, cd.hours, cd.minutes) == (0, 0, 1, 2, 30)


def test_calendar_diff_roundtrip():
    start = date(2019, 1, 31)
    for end in [date(2019, 2, 28), date(2019, 3, 30), date(2020, 2, 29), date(2023, 7, 4)]:
        cd = D.calendar_diff(start, end)
        assert D.add_period(start, years=cd.years, months=cd.months, days=cd.days) == end


def test_add_period():
    assert D.add_period(date(2024, 1, 31), months=1, days=1) == date(2024, 3, 1)
    assert D.add_period(date(2024, 3, 1), weeks=2) == date(2024, 3, 15)
    assert D.add_period(date(2024, 3, 15), months=1, subtract=True) == date(2024, 2, 15)
    assert D.add_period(datetime(2024, 1, 1, 23, 0), hours=2) == datetime(2024, 1, 2, 1, 0)
    assert D.add_period(date(2024, 1, 1), hours=36) == datetime(2024, 1, 2, 12, 0)


def test_date_info():
    info = D.date_info(date(2024, 12, 30))
    assert info.weekday == 0
    assert (info.iso_year, info.iso_week) == (2025, 1)
    assert info.day_of_year == 365 and info.days_in_year == 366
    assert info.leap_year and info.quarter == 4 and info.semester == 2
    assert D.date_info(date(2000, 1, 1)).julian_day == 2451545
    assert D.date_info(date(1970, 1, 2)).unix_timestamp == 86400


def test_leap_years():
    assert D.is_leap(2024) and D.is_leap(2000)
    assert not D.is_leap(1900) and not D.is_leap(2023)
    assert D.days_in_month(2024, 2) == 29


@pytest.mark.parametrize("year,expected", [
    (2024, date(2024, 3, 31)), (2025, date(2025, 4, 20)), (2026, date(2026, 4, 5)),
    (2000, date(2000, 4, 23)), (2019, date(2019, 4, 21)),
])
def test_easter(year, expected):
    assert D.easter(year) == expected


def test_brazil_holidays():
    h = D.brazil_holidays(2026)
    assert date(2026, 4, 3) in h  # Sexta-feira Santa
    assert date(2026, 11, 20) in h
    assert date(2026, 2, 16) not in h
    h2 = D.brazil_holidays(2026, include_optional=True)
    assert date(2026, 2, 16) in h2 and date(2026, 2, 17) in h2  # Carnaval
    assert date(2026, 6, 4) in h2  # Corpus Christi
    assert date(2023, 11, 20) not in D.brazil_holidays(2023)


def test_business_days():
    # Mon 2026-11-30 .. Fri 2026-12-04
    assert D.business_days_between(date(2026, 11, 30), date(2026, 12, 4)) == 4
    assert D.business_days_between(date(2026, 11, 30), date(2026, 12, 4), include_start=True) == 5
    assert D.business_days_between(date(2026, 12, 4), date(2026, 11, 30)) == -4
    # whole December 2026: 23 weekdays, Christmas on Friday
    hol = set(D.brazil_holidays(2026))
    assert D.business_days_between(date(2026, 12, 1), date(2026, 12, 31), include_start=True) == 23
    assert D.business_days_between(date(2026, 12, 1), date(2026, 12, 31), hol,
                                   include_start=True) == 22
    assert D.business_days_between(date(2026, 12, 5), date(2026, 12, 6), include_start=True) == 0


def test_business_days_brute_force():
    import random
    from datetime import timedelta
    rng = random.Random(42)
    hol = {date(2025, 1, 1) + timedelta(days=rng.randrange(400)) for _ in range(20)}
    for _ in range(200):
        a = date(2025, 1, 1) + timedelta(days=rng.randrange(400))
        b = a + timedelta(days=rng.randrange(60))
        brute = sum(1 for i in range(1, (b - a).days + 1)
                    if D.is_business_day(a + timedelta(days=i), hol))
        assert D.business_days_between(a, b, hol) == brute


def test_add_business_days():
    assert D.add_business_days(date(2026, 12, 4), 1) == date(2026, 12, 7)  # Fri -> Mon
    assert D.add_business_days(date(2026, 12, 7), -1) == date(2026, 12, 4)
    hol = set(D.brazil_holidays(2026))
    assert D.add_business_days(date(2026, 12, 24), 1, hol) == date(2026, 12, 28)
    assert D.add_business_days(date(2026, 12, 24), 0) == date(2026, 12, 24)


def test_custom_holidays():
    got = D.parse_holiday_lines("25/01 aniversário de SP\n2026-07-09\n# comentário\nlixo\n31/02",
                                [2026, 2027])
    assert got == {date(2026, 1, 25), date(2027, 1, 25), date(2026, 7, 9)}


def test_weekday_counts():
    counts = D.weekday_counts(date(2026, 12, 1), date(2026, 12, 31))
    assert sum(counts) == 31 and counts[1] == 5  # 5 Tuesdays


def test_names():
    assert D.weekday_name(date(2026, 12, 2)) == "quarta-feira"
    assert D.weekday_name(date(2026, 12, 2), "en") == "Wednesday"
    assert D.month_name(3) == "março"


def test_age():
    a = D.age(date(1990, 5, 15), date(2026, 12, 2))
    assert (a.years, a.months, a.days) == (36, 6, 17)
    assert a.next_birthday == date(2027, 5, 15) and a.next_age == 37
    assert a.total_days == (date(2026, 12, 2) - date(1990, 5, 15)).days
    today = D.age(date(2000, 12, 2), date(2026, 12, 2))
    assert today.days_to_next_birthday == 0 and today.years == 26
    leap = D.age(date(2004, 2, 29), date(2027, 1, 1))
    assert leap.next_birthday == date(2027, 2, 28)
    with pytest.raises(ValueError):
        D.age(date(2030, 1, 1), date(2026, 1, 1))


def test_zodiac():
    assert D.zodiac_sign(date(1990, 5, 15)) == "Touro"
    assert D.zodiac_sign(date(1990, 1, 5)) == "Capricórnio"
    assert D.zodiac_sign(date(1990, 12, 25), "en") == "Capricorn"
    assert D.zodiac_sign(date(1990, 3, 21)) == "Áries"
    assert D.chinese_zodiac(2024) == "Dragão"
