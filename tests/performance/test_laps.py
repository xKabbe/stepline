"""Tests for `lap()` and `skip_lap()`, which book the time of the running test under a name."""

import contextvars
import inspect

from stepline._core.timeline import Location, current_timeline, timing
from stepline.performance import lap, skip_lap
from stepline.performance._laps import _caller_location

START = Location(file=__file__, line=1)


def _line() -> int:
    """
    Return the line of the call, to compare it with the place of a lap on the same line.

    Returns:
        The line number of the caller.
    """
    return inspect.stack()[1].lineno


def _lap_in_helper() -> int:
    """
    Call `lap()` from a helper, as a page object or an API client would.

    Returns:
        The line of the lap in the helper.
    """
    lap("helper")
    return _line() - 1


def test_lap_books_the_time_with_the_place_of_its_call() -> None:
    """A lap records its name and ends at the line of the test that called it."""
    with timing(START) as timeline:
        lap("seed")
        line = _line() - 1

    (recorded,) = timeline.laps
    assert recorded.name == "seed"
    assert recorded.start == START
    assert recorded.end == Location(file=__file__, line=line)
    assert recorded.duration >= 0


def test_lap_in_a_helper_ends_at_the_line_of_the_helper() -> None:
    """A lap in a helper names the helper's line, not the line of the test that called the helper."""
    with timing(START) as timeline:
        line = _lap_in_helper()

    (recorded,) = timeline.laps
    assert recorded.end == Location(file=__file__, line=line)


def test_skip_lap_books_nothing_and_starts_the_next_lap() -> None:
    """A skipped lap books no time, and the next lap starts at its line."""
    with timing(START) as timeline:
        skip_lap()
        skipped = _line() - 1
        lap("checkout")

    (recorded,) = timeline.laps
    assert recorded.name == "checkout"
    assert recorded.start == Location(file=__file__, line=skipped)


def test_lap_outside_a_test_does_nothing() -> None:
    """Outside a test, such as in a script, a lap does nothing and raises nothing."""
    context = contextvars.Context()

    assert context.run(lap, "seed") is None
    assert context.run(current_timeline) is None


def test_skip_lap_outside_a_test_does_nothing() -> None:
    """Outside a test, a skipped lap does nothing and raises nothing."""
    assert contextvars.Context().run(skip_lap) is None


def test_caller_location_without_a_frame_is_unknown() -> None:
    """Without a frame, as on Python implementations that give none, the place is unknown."""
    assert _caller_location(None) == Location(file="<unknown>", line=0)
