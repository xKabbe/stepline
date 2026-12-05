"""Tests for the greetings on special days."""

from datetime import date

import pytest

from stepline._render.greetings import greeting_for


@pytest.mark.parametrize(
    ("today", "greeting"),
    [
        pytest.param(date(2026, 12, 31), "🎆 Last test run of the year. Make it a green one!", id="new-years-eve"),
        pytest.param(date(2027, 1, 1), "🥂 Happy New Year! Fresh year, fresh tests.", id="new-years-day"),
        pytest.param(date(2026, 12, 24), "🎄 Merry Christmas! May all your tests be green. ✨", id="christmas-eve"),
        pytest.param(date(2026, 12, 25), "🎄 Merry Christmas! May all your tests be green. ✨", id="christmas-day"),
        pytest.param(date(2026, 12, 26), "🎄 Merry Christmas! May all your tests be green. ✨", id="boxing-day"),
        pytest.param(
            date(2026, 12, 1), "🕯️ Happy Advent! Only green tests under the tree this year.", id="advent-first-day"
        ),
        pytest.param(
            date(2026, 12, 23), "🕯️ Happy Advent! Only green tests under the tree this year.", id="advent-last-day"
        ),
        pytest.param(
            date(2026, 3, 14), "🥧 Happy Pi Day! assert_that(math.pi).is_close_to(3.14159, tolerance=1e-5)", id="pi-day"
        ),
        pytest.param(date(2026, 10, 31), "🎃 Happy Halloween! No flaky tests tonight, please.", id="halloween"),
    ],
)
def test_returns_the_greeting_for_each_special_day(today: date, greeting: str) -> None:
    """
    Every special day has its greeting, including the first and last day of a period such as Advent.

    Args:
        today: A special day.
        greeting: The greeting for that day.
    """
    assert greeting_for(today=today) == greeting


@pytest.mark.parametrize(
    "today",
    [
        pytest.param(date(2026, 11, 30), id="day-before-advent"),
        pytest.param(date(2027, 1, 2), id="day-after-new-year"),
        pytest.param(date(2026, 3, 13), id="day-before-pi-day"),
        pytest.param(date(2026, 3, 15), id="day-after-pi-day"),
        pytest.param(date(2027, 3, 27), id="easter-saturday"),
        pytest.param(date(2027, 3, 30), id="easter-tuesday"),
        pytest.param(date(2027, 9, 12), id="day-before-programmers-day"),
        pytest.param(date(2028, 9, 13), id="day-after-programmers-day-in-leap-year"),
    ],
)
def test_returns_no_greeting_on_ordinary_days(today: date) -> None:
    """
    Ordinary days have no greeting, also those right next to a special day.

    Args:
        today: An ordinary day.
    """
    assert greeting_for(today=today) is None


@pytest.mark.parametrize(
    "today",
    [
        pytest.param(date(2027, 3, 28), id="easter-sunday-2027"),
        pytest.param(date(2027, 3, 29), id="easter-monday-2027"),
        pytest.param(date(2028, 4, 16), id="easter-sunday-2028"),
        pytest.param(date(2028, 4, 17), id="easter-monday-2028"),
        pytest.param(date(2029, 4, 1), id="easter-sunday-2029"),
        pytest.param(date(2029, 4, 2), id="easter-monday-2029"),
        pytest.param(date(2030, 4, 21), id="easter-sunday-2030"),
        pytest.param(date(2030, 4, 22), id="easter-monday-2030"),
        pytest.param(date(2031, 4, 13), id="easter-sunday-2031"),
        pytest.param(date(2031, 4, 14), id="easter-monday-2031"),
        pytest.param(date(2032, 3, 28), id="easter-sunday-2032"),
        pytest.param(date(2032, 3, 29), id="easter-monday-2032"),
        pytest.param(date(2033, 4, 17), id="easter-sunday-2033"),
        pytest.param(date(2033, 4, 18), id="easter-monday-2033"),
        pytest.param(date(2034, 4, 9), id="easter-sunday-2034"),
        pytest.param(date(2034, 4, 10), id="easter-monday-2034"),
        pytest.param(date(2035, 3, 25), id="easter-sunday-2035"),
        pytest.param(date(2035, 3, 26), id="easter-monday-2035"),
        pytest.param(date(2036, 4, 13), id="easter-sunday-2036"),
        pytest.param(date(2036, 4, 14), id="easter-monday-2036"),
    ],
)
def test_finds_easter_on_its_moving_date(today: date) -> None:
    """
    Easter Sunday and Monday have a greeting, although Easter falls on another date every year.

    Args:
        today: An Easter Sunday or Monday.
    """
    assert greeting_for(today=today) == "🐣 Happy Easter! Hope you find all the bugs before your users do."


@pytest.mark.parametrize(
    "today",
    [
        pytest.param(date(2027, 9, 13), id="programmers-day-2027"),
        pytest.param(date(2028, 9, 12), id="programmers-day-2028"),
    ],
)
def test_finds_programmers_day_on_the_256th_day_also_in_leap_years(today: date) -> None:
    """
    Programmers' Day is the 256th day of the year, which is one day earlier in a leap year.

    Args:
        today: The 256th day of a year.
    """
    assert greeting_for(today=today) == "💾 Happy Programmers' Day! Day 256, the largest power of two in a year."


@pytest.mark.parametrize(
    ("today", "years"),
    [
        pytest.param(date(2027, 11, 19), 1, id="1st-birthday"),
        pytest.param(date(2030, 11, 19), 4, id="4th-birthday"),
    ],
)
def test_counts_the_years_on_the_birthday_of_stepline(today: date, years: int) -> None:
    """
    The birthday greeting names the age of stepline, counted from its first release.

    Args:
        today: A birthday of stepline.
        years: The age of stepline on that day.
    """
    assert greeting_for(today=today) == f"🎂 stepline turns {years} today! Thanks for testing with it."
