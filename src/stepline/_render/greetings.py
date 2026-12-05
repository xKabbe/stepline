"""Greetings for special days, shown in the header of a test run."""

from datetime import date, timedelta

_FIRST_RELEASE = date(2026, 11, 19)
"""The day stepline was first released on PyPI, as version 0.0.1."""


def greeting_for(today: date) -> str | None:
    """
    Find the greeting for a special day.

    Special days are the Advent season, Christmas, New Year's Eve and Day, Easter Sunday and Monday, Pi Day, Halloween,
    the birthday of stepline and Programmers' Day, the 256th day of the year.

    Args:
        today: The date to find the greeting for.

    Returns:
        The greeting, or `None` if the date is not a special day.
    """
    if today.month == 12 and today.day == 31:
        return "🎆 Last test run of the year. Make it a green one!"
    if today.month == 12 and 24 <= today.day <= 26:
        return "🎄 Merry Christmas! May all your tests be green. ✨"
    if today.month == 12:
        return "🕯️ Happy Advent! Only green tests under the tree this year."

    if today.month == 1 and today.day == 1:
        return "🥂 Happy New Year! Fresh year, fresh tests."
    if today.month == 3 and today.day == 14:
        return "🥧 Happy Pi Day! assert_that(math.pi).is_close_to(3.14159, tolerance=1e-5)"
    if today.month == 10 and today.day == 31:
        return "🎃 Happy Halloween! No flaky tests tonight, please."

    if today.month == _FIRST_RELEASE.month and today.day == _FIRST_RELEASE.day:
        return f"🎂 stepline turns {today.year - _FIRST_RELEASE.year} today! Thanks for testing with it."
    if today in [_easter(today.year), _easter(today.year) + timedelta(days=1)]:
        return "🐣 Happy Easter! Hope you find all the bugs before your users do."
    if today.timetuple().tm_yday == 256:
        return "💾 Happy Programmers' Day! Day 256, the largest power of two in a year."

    return None


def _easter(year: int) -> date:
    """
    Calculate Easter Sunday in the Gregorian calendar, with the anonymous Gregorian algorithm.

    Args:
        year: The year to calculate Easter Sunday for.

    Returns:
        The date of Easter Sunday.
    """
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7  # noqa: E741
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return date(year, month, day + 1)
