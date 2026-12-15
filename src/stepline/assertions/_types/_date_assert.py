"""Assertions for dates and datetimes."""

from datetime import MAXYEAR, MINYEAR, UTC, date, datetime, timedelta, tzinfo
from typing import Self

from stepline.assertions._object_assert import ObjectAssert

_DAY_NAMES = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def _now(tz: tzinfo | None) -> datetime:
    """
    Return the current point in time, in its own function so that tests can replace the clock.

    Args:
        tz: The time zone of the result, or `None` for a naive datetime in local time.

    Returns:
        The current point in time.
    """
    return datetime.now(tz)


def _today() -> date:
    """
    Return the current local date, in its own function so that tests can replace the clock.

    Returns:
        Today's date.
    """
    return date.today()


def _day(value: date) -> date:
    """
    Return the calendar day of a value, without the time of a datetime.

    Args:
        value: A date or a datetime.

    Returns:
        The value itself for a date, its date for a datetime.
    """
    return value.date() if isinstance(value, datetime) else value


def _is_aware(value: datetime) -> bool:
    """
    Tell whether a datetime knows its offset from UTC.

    Args:
        value: The datetime to look at.

    Returns:
        `True` for an aware datetime, `False` for a naive one.
    """
    return value.utcoffset() is not None


def _check_comparable(actual: date, other: date) -> None:
    """
    Make sure that two values can be compared, as Python cannot compare dates with datetimes or naive with aware ones.

    Args:
        actual: The checked value.
        other: The value to compare it with.

    Raises:
        ValueError: If one value is a date and the other a datetime, or one datetime is naive and the other aware.
    """
    if isinstance(actual, datetime) != isinstance(other, datetime):
        raise ValueError("cannot compare a date with a datetime")
    if isinstance(actual, datetime) and isinstance(other, datetime) and _is_aware(actual) != _is_aware(other):
        raise ValueError("cannot compare a naive datetime with an aware one")


def _current_time(actual: date, now: date | None) -> date:
    """
    Return the current time to compare a value with, of the same kind as the value.

    Args:
        actual: The checked value.
        now: The current time given by the test, or `None` to read the clock.

    Returns:
        The given time, or today for a date, the current local time for a naive datetime and the current point in
        time for an aware datetime.

    Raises:
        ValueError: If the given time cannot be compared with the value.
    """
    if now is not None:
        _check_comparable(actual, now)
        return now
    if isinstance(actual, datetime):
        return _now(UTC if _is_aware(actual) else None)
    return _today()


def _current_day(actual: date) -> date:
    """
    Return the current day to compare a value with, for an aware datetime in its own time zone.

    Args:
        actual: The checked value.

    Returns:
        Today in the time zone of an aware datetime, otherwise today in local time.
    """
    if isinstance(actual, datetime) and _is_aware(actual):
        return _now(actual.tzinfo).date()
    return _today()


class DateAssert(ObjectAssert[date]):
    """
    Assertions for dates and points in time: `date` and `datetime` values.

    `assert_that` returns this class for both types, because `datetime` is a subclass of `date`.

    The date checks, grouped by what they look at:

    - Order: `is_before`, `is_after`, `is_on_or_before`, `is_on_or_after`
    - Ranges: `is_between`, `is_strictly_between`
    - Closeness: `is_close_to`
    - Calendar: `has_year`, `has_month`, `has_day`, `is_weekday`, `is_weekend`, `is_same_day_as`
    - Relative to now: `is_in_the_past`, `is_in_the_future`, `is_today`

    Python cannot compare a `date` with a `datetime`, or a naive `datetime` with an aware one. The checks that compare
    two values raise a `ValueError` for such a pair instead of converting one of them, because any conversion would
    have to guess a time or a time zone. Convert the value yourself, for example with `datetime.date()`. Only
    `is_same_day_as` and `is_today` compare calendar days and accept both kinds. Aware datetimes are compared as points
    in time, whatever their time zones.

    The checks relative to now read the clock unless the current time is given with `now` or `today`. Pass it in tests
    that must not depend on the clock, for example around midnight.

    All generic checks of `ObjectAssert` are available as well. Every check returns the assertion itself, so checks
    can be chained. A failed check raises `AssertionFailedError`.

    Examples:
        ```python
        assert_that(order.created_at, description="created").is_before(order.shipped_at)
        assert_that(invoice.due_date).is_between(date(2026, 12, 1), date(2026, 12, 31)).is_weekday()
        assert_that(token.expires_at).is_in_the_future(now=frozen_now)
        ```
    """

    def is_before(self, other: date) -> Self:
        """
        Check that the value is earlier than the given one.

        The same value does not pass. Aware datetimes are compared as points in time, so the same moment written in
        another time zone is not earlier.

        Examples:
            ```python
            assert_that(order.created_at).is_before(order.shipped_at)
            ```

        Args:
            other: The value that the checked value must be before.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is the same or later.
            ValueError: If one value is a date and the other a datetime, or one datetime is naive and the other aware.
        """
        __tracebackhide__ = True

        _check_comparable(self._actual, other)

        if self._actual >= other:
            self._fail(check="to be before", expected=other)
        return self

    def is_after(self, other: date) -> Self:
        """
        Check that the value is later than the given one.

        The same value does not pass. Aware datetimes are compared as points in time, so the same moment written in
        another time zone is not later.

        Examples:
            ```python
            assert_that(order.shipped_at).is_after(order.created_at)
            ```

        Args:
            other: The value that the checked value must be after.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is the same or earlier.
            ValueError: If one value is a date and the other a datetime, or one datetime is naive and the other aware.
        """
        __tracebackhide__ = True

        _check_comparable(self._actual, other)

        if self._actual <= other:
            self._fail(check="to be after", expected=other)
        return self

    def is_on_or_before(self, other: date) -> Self:
        """
        Check that the value is earlier than or the same as the given one.

        Unlike `is_before`, the same value passes, also the same moment written in another time zone.

        Examples:
            ```python
            assert_that(report.period_end).is_on_or_before(date(2026, 12, 31))
            ```

        Args:
            other: The value that the checked value must not be after.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is later.
            ValueError: If one value is a date and the other a datetime, or one datetime is naive and the other aware.
        """
        __tracebackhide__ = True

        _check_comparable(self._actual, other)

        if self._actual > other:
            self._fail(check="to be on or before", expected=other)
        return self

    def is_on_or_after(self, other: date) -> Self:
        """
        Check that the value is later than or the same as the given one.

        Unlike `is_after`, the same value passes, also the same moment written in another time zone.

        Examples:
            ```python
            assert_that(subscription.renewed_on).is_on_or_after(subscription.started_on)
            ```

        Args:
            other: The value that the checked value must not be before.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is earlier.
            ValueError: If one value is a date and the other a datetime, or one datetime is naive and the other aware.
        """
        __tracebackhide__ = True

        _check_comparable(self._actual, other)

        if self._actual < other:
            self._fail(check="to be on or after", expected=other)
        return self

    def is_between(self, lower: date, upper: date) -> Self:
        """
        Check that the value lies within a range, with both bounds included.

        The value passes if it is on or after `lower` and on or before `upper`, so the bounds themselves pass.

        Examples:
            ```python
            assert_that(invoice.due_date).is_between(date(2026, 12, 1), date(2026, 12, 31))
            ```

        Args:
            lower: The earliest value of the range.
            upper: The latest value of the range.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value lies outside the range.
            ValueError: If `lower` is after `upper`, or a bound cannot be compared with the value.
        """
        __tracebackhide__ = True

        _check_comparable(self._actual, lower)
        _check_comparable(self._actual, upper)

        if lower > upper:
            raise ValueError("lower bound must be less than or equal to upper bound")

        if not lower <= self._actual <= upper:
            self._fail(check=f"to be between {lower!r} and {upper!r}")
        return self

    def is_strictly_between(self, lower: date, upper: date) -> Self:
        """
        Check that the value lies within a range, with both bounds excluded.

        The value passes if it is after `lower` and before `upper`, so the bounds themselves fail.

        Examples:
            ```python
            assert_that(event.starts_at).is_strictly_between(opening, closing)
            ```

        Args:
            lower: The bound that the value must be after.
            upper: The bound that the value must be before.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is a bound or lies outside the range.
            ValueError: If `lower` is after `upper`, or a bound cannot be compared with the value.
        """
        __tracebackhide__ = True

        _check_comparable(self._actual, lower)
        _check_comparable(self._actual, upper)

        if lower > upper:
            raise ValueError("lower bound must be less than or equal to upper bound")

        if not lower < self._actual < upper:
            self._fail(check=f"to be strictly between {lower!r} and {upper!r}")
        return self

    def is_close_to(self, expected: date, *, tolerance: timedelta) -> Self:
        """
        Check that the value is at most the tolerance away from the given one, in either direction.

        A distance equal to the tolerance passes. Useful for points in time that are set by the tested code, such as a
        creation time, which can only be checked within a few seconds.

        Examples:
            ```python
            assert_that(user.created_at).is_close_to(started_at, tolerance=timedelta(seconds=5))
            ```

        Args:
            expected: The value that the checked value must be close to.
            tolerance: The largest distance that counts as close. Must not be negative.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is further away than the tolerance.
            ValueError: If the tolerance is negative, or the values cannot be compared.
        """
        __tracebackhide__ = True

        _check_comparable(self._actual, expected)

        if tolerance.total_seconds() < 0:
            raise ValueError("tolerance must not be negative")

        if abs(self._actual - expected) > tolerance:
            self._fail(check=f"to be within {tolerance!r} of", expected=expected)
        return self

    def has_year(self, expected: int) -> Self:
        """
        Check that the value is in the given year.

        Examples:
            ```python
            assert_that(report.period_start).has_year(2026)
            ```

        Args:
            expected: The year that the value must be in.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is in another year.
            ValueError: If the year is outside 1 to 9999, the years that Python dates support.
        """
        __tracebackhide__ = True

        if expected < MINYEAR or expected > MAXYEAR:
            raise ValueError(f"year must be from {MINYEAR} to {MAXYEAR}")

        if self._actual.year != expected:
            self._fail(check="to have the year", expected=expected, found=self._actual.year)
        return self

    def has_month(self, expected: int) -> Self:
        """
        Check that the value is in the given month, counted from 1 for January to 12 for December.

        Examples:
            ```python
            assert_that(invoice.issued_on).has_month(12)
            ```

        Args:
            expected: The month that the value must be in.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is in another month.
            ValueError: If the month is outside 1 to 12.
        """
        __tracebackhide__ = True

        if expected < 1 or expected > 12:
            raise ValueError("month must be from 1 to 12")

        if self._actual.month != expected:
            self._fail(check="to have the month", expected=expected, found=self._actual.month)
        return self

    def has_day(self, expected: int) -> Self:
        """
        Check that the value is on the given day of the month.

        Examples:
            ```python
            assert_that(salary.paid_on).has_day(28)
            ```

        Args:
            expected: The day of the month that the value must be on.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is on another day of the month.
            ValueError: If the day is outside 1 to 31.
        """
        __tracebackhide__ = True

        if expected < 1 or expected > 31:
            raise ValueError("day must be from 1 to 31")

        if self._actual.day != expected:
            self._fail(check="to have the day", expected=expected, found=self._actual.day)
        return self

    def is_weekday(self) -> Self:
        """
        Check that the value is on a weekday, from Monday to Friday.

        Public holidays are not taken into account. The failure message names the day in English, whatever the locale.

        Examples:
            ```python
            assert_that(delivery.scheduled_on).is_weekday()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is on a Saturday or a Sunday.
        """
        __tracebackhide__ = True

        if self._actual.weekday() >= 5:
            self._fail(check="to be a weekday", details={"day": _DAY_NAMES[self._actual.weekday()]})
        return self

    def is_weekend(self) -> Self:
        """
        Check that the value is on a weekend, on a Saturday or a Sunday.

        The failure message names the day in English, whatever the locale.

        Examples:
            ```python
            assert_that(maintenance.window_start).is_weekend()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is on a weekday.
        """
        __tracebackhide__ = True

        if self._actual.weekday() < 5:
            self._fail(check="to be on a weekend", details={"day": _DAY_NAMES[self._actual.weekday()]})
        return self

    def is_same_day_as(self, other: date) -> Self:
        """
        Check that the value is on the same calendar day as the given one, whatever the time.

        Dates and datetimes can be mixed, because only the calendar days are compared. An aware datetime counts on the
        day of its own time zone. The failure message compares the two days without their times.

        Examples:
            ```python
            assert_that(order.shipped_at).is_same_day_as(order.created_at)
            ```

        Args:
            other: A value on the day that the checked value must be on.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is on another day.
        """
        __tracebackhide__ = True

        actual_day = _day(self._actual)
        expected_day = _day(other)

        if actual_day != expected_day:
            self._fail(check="to be on the same day as", expected=expected_day, found=actual_day)
        return self

    def is_in_the_past(self, *, now: date | None = None) -> Self:
        """
        Check that the value is earlier than the current time.

        Without `now`, a date is compared with today, a naive datetime with the current local time and an aware
        datetime with the current point in time. Pass `now` in tests that must not depend on the clock. The failure
        message names the current time that the value was compared with.

        Examples:
            ```python
            assert_that(order.created_at).is_in_the_past()
            assert_that(order.created_at).is_in_the_past(now=frozen_now)
            ```

        Args:
            now: The current time to compare with, of the same kind as the value, or `None` to read the clock.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is the current time or later.
            ValueError: If `now` cannot be compared with the value.
        """
        __tracebackhide__ = True

        current = _current_time(self._actual, now)

        if self._actual >= current:
            self._fail(check="to be in the past", details={"now": current})
        return self

    def is_in_the_future(self, *, now: date | None = None) -> Self:
        """
        Check that the value is later than the current time.

        Without `now`, the clock is read as for `is_in_the_past`. Pass `now` in tests that must not depend on the clock.
        The failure message names the current time that the value was compared with.

        Examples:
            ```python
            assert_that(token.expires_at).is_in_the_future()
            assert_that(token.expires_at).is_in_the_future(now=frozen_now)
            ```

        Args:
            now: The current time to compare with, of the same kind as the value, or `None` to read the clock.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is the current time or earlier.
            ValueError: If `now` cannot be compared with the value.
        """
        __tracebackhide__ = True

        current = _current_time(self._actual, now)

        if self._actual <= current:
            self._fail(check="to be in the future", details={"now": current})
        return self

    def is_today(self, *, today: date | None = None) -> Self:
        """
        Check that the value is on the current day, whatever the time.

        Without `today`, the day is taken from the clock, for an aware datetime in its own time zone. Pass `today` in
        tests that must not depend on the clock, as the result changes at midnight. The failure message names the day
        that the value was compared with.

        Examples:
            ```python
            assert_that(report.generated_on).is_today()
            assert_that(report.generated_on).is_today(today=date(2026, 12, 14))
            ```

        Args:
            today: The current day to compare with, or `None` to read the clock.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is on another day.
        """
        __tracebackhide__ = True

        current = today if today is not None else _current_day(self._actual)

        if _day(self._actual) != current:
            self._fail(check="to be today", details={"today": current})
        return self
