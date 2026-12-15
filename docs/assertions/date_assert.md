---
icon: lucide/calendar
---

# Date

`assert_that` returns a `DateAssert` for `date` and `datetime` values. Its checks cover order,
ranges, approximate equality, parts of the calendar and the current time:

```python
assert_that(order.created_at, description="created").is_before(order.shipped_at)
assert_that(invoice.due_date).is_between(date(2026, 12, 1), date(2026, 12, 31)).is_weekday()
assert_that(user.created_at).is_close_to(started_at, tolerance=timedelta(seconds=5))
```

`datetime` is a subclass of `date` in Python, so both get the same assertion. A date or time
given as a `str` is a string and gets a [`StringAssert`](string_assert.md). Parse it first, for
example with `date.fromisoformat(...)`, to check it as a date.

## Dates, datetimes and time zones

Python cannot compare a `date` with a `datetime`, or a naive `datetime` with an aware one. The
checks that compare two values raise a `ValueError` for such a pair instead of converting one of
them, because any conversion would have to guess a time or a time zone:

| Checks                                                                 | Kinds of values  |
|------------------------------------------------------------------------|------------------|
| `is_before`, `is_after`, `is_on_or_before`, `is_on_or_after`           | the same kind    |
| `is_between`, `is_strictly_between`, `is_close_to`                     | the same kind    |
| `is_in_the_past`, `is_in_the_future` with `now`                        | the same kind    |
| `is_same_day_as`, `is_today`                                           | any kind         |
| `has_year`, `has_month`, `has_day`, `is_weekday`, `is_weekend`         | no second value  |

Convert the value yourself if the kinds differ, for example with `datetime.date()` for the day
of a `datetime`.

Aware datetimes are compared as points in time, whatever their time zones. 13:00 in Berlin is
the same moment as 12:00 UTC, so it is not before it:

```text
expected datetime.datetime(...onds=3600), 'CET')) to be before datetime.datetime(...etime.timezone.utc)
├─ expected  datetime.datetime(2026, 12, 14, 12, 0, tzinfo=datetime.timezone.utc)
╰─ actual    datetime.datetime(2026, 12, 14, 13, 0, tzinfo=datetime.timezone(datetime.timedelta(seconds=3600), 'CET'))
```

## Order and ranges

`is_before` and `is_after` exclude the same value, `is_on_or_before` and `is_on_or_after`
include it. The checks have no negations, because `is_not_before` would mean the same as
`is_on_or_after`. As for [numbers](number_assert.md#comparisons-and-ranges), `is_between`
includes both bounds and `is_strictly_between` excludes them:

```python
assert_that(subscription.renewed_on).is_on_or_after(subscription.started_on)
assert_that(event.starts_at).is_strictly_between(opening, closing)
```

## Approximate equality

Points in time set by the tested code, such as a creation time, can only be checked within a few
seconds. `is_close_to` allows a tolerance as a `timedelta` in either direction. A distance
exactly on the tolerance passes:

```python
assert_that(user.created_at).is_close_to(started_at, tolerance=timedelta(seconds=5))
```

## Calendar

`has_year`, `has_month` and `has_day` check one part of the date, with months counted from 1 for
January. `is_weekday` passes from Monday to Friday, `is_weekend` on Saturday and Sunday. Public
holidays are not taken into account. The failure message names the day in English, whatever the
locale:

```text
expected datetime.date(2026, 12, 19) to be a weekday
╰─ day  'Saturday'
```

`is_same_day_as` compares calendar days, whatever the time, so dates and datetimes can be mixed.
The failure message compares the two days without their times:

```text
expected datetime.datetime(2026, 12, 14, 23, 59) to be on the same day as datetime.date(2026, 12, 15)
├─ expected  datetime.date(2026, 12, 15)
╰─ actual    datetime.date(2026, 12, 14)
```

## The current time

`is_in_the_past`, `is_in_the_future` and `is_today` read the clock. A date is compared with
today, a naive datetime with the current local time and an aware datetime with the current point
in time. `is_today` takes the day of an aware datetime in its own time zone.

Tests that read the clock can fail around midnight or on a slow machine. Pass the current time
with `now` or `today` to make them independent of it:

```python
assert_that(token.expires_at).is_in_the_future(now=frozen_now)
assert_that(report.generated_on).is_today(today=date(2026, 12, 14))
```

The failure message names the time that the value was compared with:

```text
expected datetime.date(2026, 12, 15) to be in the past
╰─ now  datetime.date(2026, 12, 14)
```

!!! note "Invalid arguments"

    Values of another kind, a negative tolerance, a lower bound after the upper bound, and a
    year, month or day that no date can have raise a `ValueError` instead of failing the check.
    They are a mistake in the test, not in the tested code.

<div class="api-reference" markdown>

::: stepline.assertions.DateAssert

</div>
