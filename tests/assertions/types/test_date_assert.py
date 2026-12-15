"""Tests for the assertions for dates and datetimes."""

from datetime import MAXYEAR, MINYEAR, UTC, date, datetime, timedelta, timezone, tzinfo

import pytest

from stepline._core.failure import NotSet
from stepline.assertions import DateAssert, ObjectAssert
from stepline.errors import AssertionFailedError

MONDAY = date(2026, 12, 14)
NOON = datetime(2026, 12, 14, 12, 0)
UTC_NOON = datetime(2026, 12, 14, 12, 0, tzinfo=UTC)
AUCKLAND = timezone(timedelta(hours=13), "NZDT")
BERLIN = timezone(timedelta(hours=1), "CET")
BERLIN_NOON = datetime(2026, 12, 14, 13, 0, tzinfo=BERLIN)

MIXED_KINDS = [
    pytest.param(MONDAY, NOON, id="date-and-datetime"),
    pytest.param(NOON, MONDAY, id="datetime-and-date"),
    pytest.param(NOON, UTC_NOON, id="naive-and-aware-datetime"),
    pytest.param(UTC_NOON, NOON, id="aware-and-naive-datetime"),
]


@pytest.fixture
def frozen_clock(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Freeze the clock of the date assertions at noon UTC on Monday, 14 December 2026, so that tests do not depend on it.

    Args:
        monkeypatch: The pytest fixture to replace the functions that read the clock.
    """

    def now(tz: tzinfo | None) -> datetime:
        """
        Return the frozen point in time, in the given time zone or as a naive datetime.

        Args:
            tz: The time zone, or `None` for a naive datetime.

        Returns:
            Noon UTC on 14 December 2026, converted to the time zone.
        """
        return UTC_NOON.astimezone(tz) if tz is not None else NOON

    monkeypatch.setattr("stepline.assertions._types._date_assert._now", now)
    monkeypatch.setattr("stepline.assertions._types._date_assert._today", lambda: MONDAY)


def test_assert_class_is_an_object_assert() -> None:
    """The assertion is an `ObjectAssert`, so all generic checks work on dates and datetimes."""
    assert issubclass(DateAssert, ObjectAssert)


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param(date(2026, 12, 13), MONDAY, id="date"),
        pytest.param(datetime(2026, 12, 14, 11, 59, 59), NOON, id="naive-datetime"),
        pytest.param(datetime(2026, 12, 14, 12, 30, tzinfo=BERLIN), UTC_NOON, id="aware-datetimes-in-other-zones"),
    ],
)
def test_assertion_is_before_passes_for_an_earlier_value(actual: date, other: date) -> None:
    """
    The check passes if the value is earlier, and aware datetimes are compared as points in time across time zones.

    Args:
        actual: A value earlier than the other one.
        other: The value that the checked value must be before.
    """
    DateAssert(actual).is_before(other)


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param(MONDAY, MONDAY, id="same-day"),
        pytest.param(date(2026, 12, 15), MONDAY, id="later-day"),
        pytest.param(BERLIN_NOON, UTC_NOON, id="same-point-in-time-in-other-zones"),
    ],
)
def test_assertion_is_before_fails_for_the_same_or_a_later_value(actual: date, other: date) -> None:
    """
    The check fails for the same or a later value, also for the same point in time written in another time zone.

    Args:
        actual: A value that is not earlier than the other one.
        other: The value that the checked value should be before.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        DateAssert(actual).is_before(other)

    assert error_info.value.failure.check == "to be before"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is other
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(("actual", "other"), MIXED_KINDS)
def test_assertion_is_before_rejects_values_of_another_kind(actual: date, other: date) -> None:
    """
    A date and a datetime, or a naive and an aware datetime, cannot be compared, so this is a mistake in the test.

    Args:
        actual: The checked value.
        other: A value of another kind.
    """
    with pytest.raises(ValueError, match="cannot compare a"):
        DateAssert(actual).is_before(other)


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param(date(2026, 12, 15), MONDAY, id="date"),
        pytest.param(datetime(2026, 12, 14, 12, 0, 1), NOON, id="naive-datetime"),
        pytest.param(datetime(2026, 12, 14, 13, 30, tzinfo=BERLIN), UTC_NOON, id="aware-datetimes-in-other-zones"),
    ],
)
def test_assertion_is_after_passes_for_a_later_value(actual: date, other: date) -> None:
    """
    The check passes if the value is later, and aware datetimes are compared as points in time across time zones.

    Args:
        actual: A value later than the other one.
        other: The value that the checked value must be after.
    """
    DateAssert(actual).is_after(other)


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param(MONDAY, MONDAY, id="same-day"),
        pytest.param(date(2026, 12, 13), MONDAY, id="earlier-day"),
        pytest.param(BERLIN_NOON, UTC_NOON, id="same-point-in-time-in-other-zones"),
    ],
)
def test_assertion_is_after_fails_for_the_same_or_an_earlier_value(actual: date, other: date) -> None:
    """
    The check fails for the same or an earlier value, also for the same point in time written in another time zone.

    Args:
        actual: A value that is not later than the other one.
        other: The value that the checked value should be after.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        DateAssert(actual).is_after(other)

    assert error_info.value.failure.check == "to be after"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is other
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(("actual", "other"), MIXED_KINDS)
def test_assertion_is_after_rejects_values_of_another_kind(actual: date, other: date) -> None:
    """
    A date and a datetime, or a naive and an aware datetime, cannot be compared, so this is a mistake in the test.

    Args:
        actual: The checked value.
        other: A value of another kind.
    """
    with pytest.raises(ValueError, match="cannot compare a"):
        DateAssert(actual).is_after(other)


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param(date(2026, 12, 13), MONDAY, id="earlier"),
        pytest.param(MONDAY, MONDAY, id="same-day"),
        pytest.param(BERLIN_NOON, UTC_NOON, id="same-point-in-time-in-other-zones"),
    ],
)
def test_assertion_is_on_or_before_passes_for_an_earlier_or_the_same_value(actual: date, other: date) -> None:
    """
    The check passes if the value is earlier or the same, also the same point in time written in another time zone.

    Args:
        actual: A value that is not later than the other one.
        other: The value that the checked value must be on or before.
    """
    DateAssert(actual).is_on_or_before(other)


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param(date(2026, 12, 15), MONDAY, id="later-day"),
        pytest.param(datetime(2026, 12, 14, 12, 0, 1), NOON, id="one-second-later"),
    ],
)
def test_assertion_is_on_or_before_fails_for_a_later_value(actual: date, other: date) -> None:
    """
    The check fails for a later value.

    Args:
        actual: A value later than the other one.
        other: The value that the checked value should be on or before.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        DateAssert(actual).is_on_or_before(other)

    assert error_info.value.failure.check == "to be on or before"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is other
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(("actual", "other"), MIXED_KINDS)
def test_assertion_is_on_or_before_rejects_values_of_another_kind(actual: date, other: date) -> None:
    """
    A date and a datetime, or a naive and an aware datetime, cannot be compared, so this is a mistake in the test.

    Args:
        actual: The checked value.
        other: A value of another kind.
    """
    with pytest.raises(ValueError, match="cannot compare a"):
        DateAssert(actual).is_on_or_before(other)


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param(date(2026, 12, 15), MONDAY, id="later"),
        pytest.param(MONDAY, MONDAY, id="same-day"),
        pytest.param(BERLIN_NOON, UTC_NOON, id="same-point-in-time-in-other-zones"),
    ],
)
def test_assertion_is_on_or_after_passes_for_a_later_or_the_same_value(actual: date, other: date) -> None:
    """
    The check passes if the value is later or the same, also the same point in time written in another time zone.

    Args:
        actual: A value that is not earlier than the other one.
        other: The value that the checked value must be on or after.
    """
    DateAssert(actual).is_on_or_after(other)


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param(date(2026, 12, 13), MONDAY, id="earlier-day"),
        pytest.param(datetime(2026, 12, 14, 11, 59, 59), NOON, id="one-second-earlier"),
    ],
)
def test_assertion_is_on_or_after_fails_for_an_earlier_value(actual: date, other: date) -> None:
    """
    The check fails for an earlier value.

    Args:
        actual: A value earlier than the other one.
        other: The value that the checked value should be on or after.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        DateAssert(actual).is_on_or_after(other)

    assert error_info.value.failure.check == "to be on or after"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is other
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(("actual", "other"), MIXED_KINDS)
def test_assertion_is_on_or_after_rejects_values_of_another_kind(actual: date, other: date) -> None:
    """
    A date and a datetime, or a naive and an aware datetime, cannot be compared, so this is a mistake in the test.

    Args:
        actual: The checked value.
        other: A value of another kind.
    """
    with pytest.raises(ValueError, match="cannot compare a"):
        DateAssert(actual).is_on_or_after(other)


@pytest.mark.parametrize(
    ("actual", "lower", "upper"),
    [
        pytest.param(MONDAY, date(2026, 12, 1), date(2026, 12, 31), id="inside"),
        pytest.param(date(2026, 12, 1), date(2026, 12, 1), date(2026, 12, 31), id="lower-bound"),
        pytest.param(date(2026, 12, 31), date(2026, 12, 1), date(2026, 12, 31), id="upper-bound"),
        pytest.param(MONDAY, MONDAY, MONDAY, id="equal-bounds"),
        pytest.param(NOON, datetime(2026, 12, 14, 9, 0), datetime(2026, 12, 14, 17, 0), id="datetime"),
    ],
)
def test_assertion_is_between_passes_for_a_value_in_the_range(actual: date, lower: date, upper: date) -> None:
    """
    The check passes if the value lies in the range, with both bounds included.

    Args:
        actual: A value in the range.
        lower: The earliest value of the range.
        upper: The latest value of the range.
    """
    DateAssert(actual).is_between(lower, upper)


@pytest.mark.parametrize(
    ("actual", "lower", "upper"),
    [
        pytest.param(date(2026, 11, 30), date(2026, 12, 1), date(2026, 12, 31), id="before"),
        pytest.param(date(2027, 1, 1), date(2026, 12, 1), date(2026, 12, 31), id="after"),
        pytest.param(
            datetime(2026, 12, 14, 17, 0, 1),
            datetime(2026, 12, 14, 9, 0),
            datetime(2026, 12, 14, 17, 0),
            id="one-second-after",
        ),
    ],
)
def test_assertion_is_between_fails_for_a_value_outside_the_range(actual: date, lower: date, upper: date) -> None:
    """
    The check fails for a value before or after the range, and names the range in the check.

    Args:
        actual: A value outside the range.
        lower: The earliest value of the range.
        upper: The latest value of the range.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        DateAssert(actual).is_between(lower, upper)

    assert error_info.value.failure.check == f"to be between {lower!r} and {upper!r}"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


def test_assertion_is_between_rejects_swapped_bounds() -> None:
    """A lower bound after the upper bound makes an empty range, so it is a mistake in the test."""
    with pytest.raises(ValueError, match="lower bound must be less than or equal to upper bound"):
        DateAssert(MONDAY).is_between(date(2026, 12, 31), date(2026, 12, 1))


@pytest.mark.parametrize(("actual", "bound"), MIXED_KINDS)
def test_assertion_is_between_rejects_bounds_of_another_kind(actual: date, bound: date) -> None:
    """
    A bound of another kind than the value cannot be compared with it, so this is a mistake in the test.

    Args:
        actual: The checked value.
        bound: A bound of another kind.
    """
    with pytest.raises(ValueError, match="cannot compare a"):
        DateAssert(actual).is_between(bound, actual)

    with pytest.raises(ValueError, match="cannot compare a"):
        DateAssert(actual).is_between(actual, bound)


@pytest.mark.parametrize(
    ("actual", "lower", "upper"),
    [
        pytest.param(MONDAY, date(2026, 12, 1), date(2026, 12, 31), id="inside"),
        pytest.param(date(2026, 12, 2), date(2026, 12, 1), date(2026, 12, 31), id="next-to-the-lower-bound"),
        pytest.param(NOON, datetime(2026, 12, 14, 9, 0), datetime(2026, 12, 14, 17, 0), id="datetime"),
    ],
)
def test_assertion_is_strictly_between_passes_for_a_value_inside_the_range(
    actual: date, lower: date, upper: date
) -> None:
    """
    The check passes if the value lies inside the range, with both bounds excluded.

    Args:
        actual: A value inside the range.
        lower: The bound that the value must be after.
        upper: The bound that the value must be before.
    """
    DateAssert(actual).is_strictly_between(lower, upper)


@pytest.mark.parametrize(
    ("actual", "lower", "upper"),
    [
        pytest.param(date(2026, 12, 1), date(2026, 12, 1), date(2026, 12, 31), id="lower-bound"),
        pytest.param(date(2026, 12, 31), date(2026, 12, 1), date(2026, 12, 31), id="upper-bound"),
        pytest.param(date(2027, 1, 1), date(2026, 12, 1), date(2026, 12, 31), id="after"),
        pytest.param(MONDAY, MONDAY, MONDAY, id="equal-bounds"),
    ],
)
def test_assertion_is_strictly_between_fails_for_a_bound_or_a_value_outside(
    actual: date, lower: date, upper: date
) -> None:
    """
    The check fails for a bound itself or a value outside the range, and names the range in the check.

    Args:
        actual: A value that is not inside the range.
        lower: The bound that the value should be after.
        upper: The bound that the value should be before.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        DateAssert(actual).is_strictly_between(lower, upper)

    assert error_info.value.failure.check == f"to be strictly between {lower!r} and {upper!r}"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


def test_assertion_is_strictly_between_rejects_swapped_bounds() -> None:
    """A lower bound after the upper bound makes an empty range, so it is a mistake in the test."""
    with pytest.raises(ValueError, match="lower bound must be less than or equal to upper bound"):
        DateAssert(MONDAY).is_strictly_between(date(2026, 12, 31), date(2026, 12, 1))


@pytest.mark.parametrize(("actual", "bound"), MIXED_KINDS)
def test_assertion_is_strictly_between_rejects_bounds_of_another_kind(actual: date, bound: date) -> None:
    """
    A bound of another kind than the value cannot be compared with it, so this is a mistake in the test.

    Args:
        actual: The checked value.
        bound: A bound of another kind.
    """
    with pytest.raises(ValueError, match="cannot compare a"):
        DateAssert(actual).is_strictly_between(bound, actual)

    with pytest.raises(ValueError, match="cannot compare a"):
        DateAssert(actual).is_strictly_between(actual, bound)


@pytest.mark.parametrize(
    ("actual", "expected", "tolerance"),
    [
        pytest.param(NOON, NOON, timedelta(0), id="same-value-without-tolerance"),
        pytest.param(datetime(2026, 12, 14, 12, 0, 3), NOON, timedelta(seconds=5), id="later-within-tolerance"),
        pytest.param(datetime(2026, 12, 14, 11, 59, 57), NOON, timedelta(seconds=5), id="earlier-within-tolerance"),
        pytest.param(datetime(2026, 12, 14, 12, 0, 5), NOON, timedelta(seconds=5), id="exactly-at-the-tolerance"),
        pytest.param(date(2026, 12, 16), MONDAY, timedelta(days=2), id="dates"),
        pytest.param(BERLIN_NOON, UTC_NOON, timedelta(0), id="same-point-in-time-in-other-zones"),
    ],
)
def test_assertion_is_close_to_passes_within_the_tolerance(actual: date, expected: date, tolerance: timedelta) -> None:
    """
    The check passes if the value is at most the tolerance away in either direction, with the tolerance included.

    Args:
        actual: A value close to the expected one.
        expected: The value that the checked value must be close to.
        tolerance: The largest distance that counts as close.
    """
    DateAssert(actual).is_close_to(expected, tolerance=tolerance)


@pytest.mark.parametrize(
    ("actual", "expected", "tolerance"),
    [
        pytest.param(datetime(2026, 12, 14, 12, 0, 6), NOON, timedelta(seconds=5), id="later"),
        pytest.param(datetime(2026, 12, 14, 11, 59, 54), NOON, timedelta(seconds=5), id="earlier"),
        pytest.param(date(2026, 12, 17), MONDAY, timedelta(days=2), id="dates"),
    ],
)
def test_assertion_is_close_to_fails_beyond_the_tolerance(actual: date, expected: date, tolerance: timedelta) -> None:
    """
    The check fails if the value is further away than the tolerance, and names the tolerance in the check.

    Args:
        actual: A value too far from the expected one.
        expected: The value that the checked value should be close to.
        tolerance: The largest distance that counts as close.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        DateAssert(actual).is_close_to(expected, tolerance=tolerance)

    assert error_info.value.failure.check == f"to be within {tolerance!r} of"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is expected
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


def test_assertion_is_close_to_rejects_a_negative_tolerance() -> None:
    """No distance is smaller than zero, so a negative tolerance is a mistake in the test."""
    with pytest.raises(ValueError, match="tolerance must not be negative"):
        DateAssert(NOON).is_close_to(NOON, tolerance=timedelta(days=-1))


@pytest.mark.parametrize(("actual", "expected"), MIXED_KINDS)
def test_assertion_is_close_to_rejects_values_of_another_kind(actual: date, expected: date) -> None:
    """
    A date and a datetime, or a naive and an aware datetime, cannot be compared, so this is a mistake in the test.

    Args:
        actual: The checked value.
        expected: A value of another kind.
    """
    with pytest.raises(ValueError, match="cannot compare a"):
        DateAssert(actual).is_close_to(expected, tolerance=timedelta(days=2))


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(MONDAY, id="date"),
        pytest.param(NOON, id="datetime"),
    ],
)
def test_assertion_has_year_passes_for_the_year(actual: date) -> None:
    """
    The check passes if the value is in the given year, for dates and datetimes alike.

    Args:
        actual: A value in 2026.
    """
    DateAssert(actual).has_year(2026)


def test_assertion_has_year_fails_and_shows_the_year() -> None:
    """The check fails for another year, and shows the year of the value."""
    with pytest.raises(AssertionFailedError) as error_info:
        DateAssert(MONDAY).has_year(2039)

    assert error_info.value.failure.check == "to have the year"
    assert error_info.value.failure.actual is MONDAY
    assert error_info.value.failure.expected == 2039
    assert error_info.value.failure.found == MONDAY.year
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    "expected",
    [
        pytest.param(0, id="zero"),
        pytest.param(10000, id="after-9999"),
    ],
)
def test_assertion_has_year_rejects_a_year_that_no_date_can_have(expected: int) -> None:
    """
    Python dates exist from year 1 to 9999, so any other year is a mistake in the test.

    Args:
        expected: A year outside the range of Python dates.
    """
    with pytest.raises(ValueError, match=f"year must be from {MINYEAR} to {MAXYEAR}"):
        DateAssert(MONDAY).has_year(expected)


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(MONDAY, id="date"),
        pytest.param(NOON, id="datetime"),
    ],
)
def test_assertion_has_month_passes_for_the_month(actual: date) -> None:
    """
    The check passes if the value is in the given month, counted from 1 for January.

    Args:
        actual: A value in December.
    """
    DateAssert(actual).has_month(12)


def test_assertion_has_month_fails_and_shows_the_month() -> None:
    """The check fails for another month, and shows the month of the value."""
    with pytest.raises(AssertionFailedError) as error_info:
        DateAssert(MONDAY).has_month(4)

    assert error_info.value.failure.check == "to have the month"
    assert error_info.value.failure.actual is MONDAY
    assert error_info.value.failure.expected == 4
    assert error_info.value.failure.found == MONDAY.month
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    "expected",
    [
        pytest.param(0, id="zero"),
        pytest.param(13, id="after-december"),
    ],
)
def test_assertion_has_month_rejects_a_month_that_does_not_exist(expected: int) -> None:
    """
    Months are counted from 1 to 12, so any other number is a mistake in the test.

    Args:
        expected: A number outside 1 to 12.
    """
    with pytest.raises(ValueError, match="month must be from 1 to 12"):
        DateAssert(MONDAY).has_month(expected)


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(MONDAY, id="date"),
        pytest.param(NOON, id="datetime"),
    ],
)
def test_assertion_has_day_passes_for_the_day_of_the_month(actual: date) -> None:
    """
    The check passes if the value is on the given day of the month.

    Args:
        actual: A value on the 14th.
    """
    DateAssert(actual).has_day(14)


def test_assertion_has_day_fails_and_shows_the_day() -> None:
    """The check fails for another day of the month, and shows the day of the value."""
    with pytest.raises(AssertionFailedError) as error_info:
        DateAssert(MONDAY).has_day(2)

    assert error_info.value.failure.check == "to have the day"
    assert error_info.value.failure.actual is MONDAY
    assert error_info.value.failure.expected == 2
    assert error_info.value.failure.found == MONDAY.day
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    "expected",
    [
        pytest.param(0, id="zero"),
        pytest.param(32, id="after-31"),
    ],
)
def test_assertion_has_day_rejects_a_day_that_no_month_has(expected: int) -> None:
    """
    Days of a month are counted from 1 to 31, so any other number is a mistake in the test.

    Args:
        expected: A number outside 1 to 31.
    """
    with pytest.raises(ValueError, match="day must be from 1 to 31"):
        DateAssert(MONDAY).has_day(expected)


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(MONDAY, id="monday"),
        pytest.param(date(2026, 12, 18), id="friday"),
        pytest.param(NOON, id="datetime"),
    ],
)
def test_assertion_is_weekday_passes_from_monday_to_friday(actual: date) -> None:
    """
    The check passes for Monday to Friday.

    Args:
        actual: A value on a weekday.
    """
    DateAssert(actual).is_weekday()


@pytest.mark.parametrize(
    ("actual", "day"),
    [
        pytest.param(date(2026, 12, 19), "Saturday", id="saturday"),
        pytest.param(date(2026, 12, 20), "Sunday", id="sunday"),
    ],
)
def test_assertion_is_weekday_fails_on_a_weekend_and_names_the_day(actual: date, day: str) -> None:
    """
    The check fails on Saturday and Sunday, and names the day in English, whatever the locale.

    Args:
        actual: A value on a weekend.
        day: The name of the day.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        DateAssert(actual).is_weekday()

    assert error_info.value.failure.check == "to be a weekday"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"day": day}


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(date(2026, 12, 19), id="saturday"),
        pytest.param(date(2026, 12, 20), id="sunday"),
        pytest.param(datetime(2026, 12, 20, 23, 59), id="datetime"),
    ],
)
def test_assertion_is_weekend_passes_on_saturday_and_sunday(actual: date) -> None:
    """
    The check passes for Saturday and Sunday.

    Args:
        actual: A value on a weekend.
    """
    DateAssert(actual).is_weekend()


@pytest.mark.parametrize(
    ("actual", "day"),
    [
        pytest.param(MONDAY, "Monday", id="monday"),
        pytest.param(date(2026, 12, 18), "Friday", id="friday"),
    ],
)
def test_assertion_is_weekend_fails_on_a_weekday_and_names_the_day(actual: date, day: str) -> None:
    """
    The check fails from Monday to Friday, and names the day in English, whatever the locale.

    Args:
        actual: A value on a weekday.
        day: The name of the day.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        DateAssert(actual).is_weekend()

    assert error_info.value.failure.check == "to be on a weekend"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"day": day}


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param(MONDAY, MONDAY, id="dates"),
        pytest.param(datetime(2026, 12, 14, 8, 0), datetime(2026, 12, 14, 23, 59), id="datetimes-at-other-times"),
        pytest.param(NOON, MONDAY, id="datetime-and-date"),
        pytest.param(MONDAY, NOON, id="date-and-datetime"),
    ],
)
def test_assertion_is_same_day_as_passes_for_the_same_calendar_day(actual: date, other: date) -> None:
    """
    The check passes for the same calendar day, whatever the time, so dates and datetimes can be mixed.

    Args:
        actual: A value on the day.
        other: Another value on the same day.
    """
    DateAssert(actual).is_same_day_as(other)


@pytest.mark.parametrize(
    ("actual", "other", "expected_day", "found_day"),
    [
        pytest.param(date(2026, 12, 15), MONDAY, MONDAY, date(2026, 12, 15), id="next-day"),
        pytest.param(
            datetime(2026, 12, 14, 23, 59),
            date(2026, 12, 15),
            date(2026, 12, 15),
            MONDAY,
            id="one-minute-before-midnight",
        ),
    ],
)
def test_assertion_is_same_day_as_fails_and_compares_the_days(
    actual: date, other: date, expected_day: date, found_day: date
) -> None:
    """
    The check fails for another calendar day, and compares the days without their times.

    Args:
        actual: A value on one day.
        other: A value on another day.
        expected_day: The day of the other value.
        found_day: The day of the checked value.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        DateAssert(actual).is_same_day_as(other)

    assert error_info.value.failure.check == "to be on the same day as"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected_day
    assert error_info.value.failure.found == found_day
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("actual", "now"),
    [
        pytest.param(date(2026, 12, 13), MONDAY, id="date"),
        pytest.param(datetime(2026, 12, 14, 11, 59), NOON, id="naive-datetime"),
        pytest.param(datetime(2026, 12, 14, 12, 30, tzinfo=BERLIN), UTC_NOON, id="aware-datetimes-in-other-zones"),
    ],
)
def test_assertion_is_in_the_past_passes_before_the_given_now(actual: date, now: date) -> None:
    """
    The check passes if the value is earlier than the given current time.

    Args:
        actual: A value before `now`.
        now: The current time to compare with.
    """
    DateAssert(actual).is_in_the_past(now=now)


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(date(2026, 12, 13), id="date"),
        pytest.param(datetime(2026, 12, 14, 11, 59), id="naive-datetime"),
        pytest.param(datetime(2026, 12, 14, 12, 30, tzinfo=BERLIN), id="aware-datetime"),
    ],
)
@pytest.mark.usefixtures("frozen_clock")
def test_assertion_is_in_the_past_reads_the_clock_without_a_given_now(actual: date) -> None:
    """
    Without `now`, the check compares with today for a date and with the current time for a datetime.

    Args:
        actual: A value before the frozen clock.
    """
    DateAssert(actual).is_in_the_past()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(date(2000, 1, 1), id="date"),
        pytest.param(datetime(2000, 1, 1), id="naive-datetime"),
        pytest.param(datetime(2000, 1, 1, tzinfo=UTC), id="aware-datetime"),
    ],
)
def test_assertion_is_in_the_past_uses_the_real_clock_by_default(actual: date) -> None:
    """
    Without `now` and without a frozen clock, the check reads the real clock, for a value far enough in the past.

    Args:
        actual: A value in the year 2000, which is in the past whenever the test runs.
    """
    DateAssert(actual).is_in_the_past()


@pytest.mark.parametrize(
    ("actual", "now"),
    [
        pytest.param(MONDAY, MONDAY, id="today"),
        pytest.param(NOON, NOON, id="now"),
        pytest.param(date(2026, 12, 15), MONDAY, id="tomorrow"),
    ],
)
def test_assertion_is_in_the_past_fails_and_names_now(actual: date, now: date) -> None:
    """
    The check fails for the current time itself or a later value, and names the current time it compared with.

    Args:
        actual: A value that is not before `now`.
        now: The current time to compare with.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        DateAssert(actual).is_in_the_past(now=now)

    assert error_info.value.failure.check == "to be in the past"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"now": now}


@pytest.mark.parametrize(("actual", "now"), MIXED_KINDS)
def test_assertion_is_in_the_past_rejects_now_of_another_kind(actual: date, now: date) -> None:
    """
    A current time of another kind than the value cannot be compared with it, so this is a mistake in the test.

    Args:
        actual: The checked value.
        now: A current time of another kind.
    """
    with pytest.raises(ValueError, match="cannot compare a"):
        DateAssert(actual).is_in_the_past(now=now)


@pytest.mark.parametrize(
    ("actual", "now"),
    [
        pytest.param(date(2026, 12, 15), MONDAY, id="date"),
        pytest.param(datetime(2026, 12, 14, 12, 1), NOON, id="naive-datetime"),
        pytest.param(datetime(2026, 12, 14, 13, 30, tzinfo=BERLIN), UTC_NOON, id="aware-datetimes-in-other-zones"),
    ],
)
def test_assertion_is_in_the_future_passes_after_the_given_now(actual: date, now: date) -> None:
    """
    The check passes if the value is later than the given current time.

    Args:
        actual: A value after `now`.
        now: The current time to compare with.
    """
    DateAssert(actual).is_in_the_future(now=now)


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(date(2026, 12, 15), id="date"),
        pytest.param(datetime(2026, 12, 14, 12, 1), id="naive-datetime"),
        pytest.param(datetime(2026, 12, 14, 13, 30, tzinfo=BERLIN), id="aware-datetime"),
    ],
)
@pytest.mark.usefixtures("frozen_clock")
def test_assertion_is_in_the_future_reads_the_clock_without_a_given_now(actual: date) -> None:
    """
    Without `now`, the check compares with today for a date and with the current time for a datetime.

    Args:
        actual: A value after the frozen clock.
    """
    DateAssert(actual).is_in_the_future()


@pytest.mark.parametrize(
    ("actual", "now"),
    [
        pytest.param(MONDAY, MONDAY, id="today"),
        pytest.param(NOON, NOON, id="now"),
        pytest.param(date(2026, 12, 13), MONDAY, id="yesterday"),
    ],
)
def test_assertion_is_in_the_future_fails_and_names_now(actual: date, now: date) -> None:
    """
    The check fails for the current time itself or an earlier value, and names the current time it compared with.

    Args:
        actual: A value that is not after `now`.
        now: The current time to compare with.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        DateAssert(actual).is_in_the_future(now=now)

    assert error_info.value.failure.check == "to be in the future"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"now": now}


@pytest.mark.parametrize(("actual", "now"), MIXED_KINDS)
def test_assertion_is_in_the_future_rejects_now_of_another_kind(actual: date, now: date) -> None:
    """
    A current time of another kind than the value cannot be compared with it, so this is a mistake in the test.

    Args:
        actual: The checked value.
        now: A current time of another kind.
    """
    with pytest.raises(ValueError, match="cannot compare a"):
        DateAssert(actual).is_in_the_future(now=now)


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(MONDAY, id="date"),
        pytest.param(datetime(2026, 12, 14, 0, 0), id="datetime-at-midnight"),
        pytest.param(datetime(2026, 12, 14, 23, 59), id="datetime-before-midnight"),
    ],
)
def test_assertion_is_today_passes_for_the_given_day(actual: date) -> None:
    """
    The check passes for any time on the given day.

    Args:
        actual: A value on the day.
    """
    DateAssert(actual).is_today(today=MONDAY)


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(MONDAY, id="date"),
        pytest.param(NOON, id="naive-datetime"),
        pytest.param(datetime(2026, 12, 15, 9, 0, tzinfo=AUCKLAND), id="aware-datetime-in-its-own-zone"),
    ],
)
@pytest.mark.usefixtures("frozen_clock")
def test_assertion_is_today_reads_the_clock_without_a_given_day(actual: date) -> None:
    """
    Without `today`, the check takes today from the clock, for an aware datetime in its own time zone.

    Args:
        actual: A value on the day of the frozen clock, in the time zone of the value.
    """
    DateAssert(actual).is_today()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(date(2026, 12, 13), id="yesterday"),
        pytest.param(datetime(2026, 12, 15, 0, 0), id="midnight-after"),
    ],
)
def test_assertion_is_today_fails_and_names_today(actual: date) -> None:
    """
    The check fails for any other day, and names the day it compared with.

    Args:
        actual: A value on another day.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        DateAssert(actual).is_today(today=MONDAY)

    assert error_info.value.failure.check == "to be today"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"today": MONDAY}
