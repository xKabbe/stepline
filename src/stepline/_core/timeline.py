"""The timeline of a running test, which laps book their time into."""

import time
from collections.abc import Generator, Sequence
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass

_CURRENT: ContextVar[Timeline | None] = ContextVar("stepline_timeline", default=None)
"""The timeline of the running test, or `None` outside a test."""


def _clock() -> int:
    """
    Return the current time of a monotonic clock, as a separate function so that tests can replace it.

    Returns:
        The time in nanoseconds, counted from an arbitrary point, so only differences between two times are useful.
    """
    return time.perf_counter_ns()


@dataclass(frozen=True, kw_only=True, slots=True)
class Location:
    """
    A place in the code, where a lap was called or a timeline started.

    Args:
        file: The full path of the file.
        line: The line in the file.
    """

    file: str
    line: int


@dataclass(frozen=True, kw_only=True, slots=True)
class Lap:
    """
    One measurement of a lap: the time from the previous mark to the call of `lap()`.

    Args:
        name: The name given to `lap()`.
        duration: The time since the previous mark, in nanoseconds.
        start: The place of the previous mark: the start of the test, a previous lap or a skipped lap.
        end: The place of the call of `lap()`.
    """

    name: str
    duration: int
    start: Location
    end: Location


@dataclass(frozen=True, kw_only=True, slots=True)
class LapSummary:
    """
    The laps of a test with the same name, added up.

    Args:
        name: The name of the laps.
        total: The sum of their durations, in nanoseconds.
        count: How often the lap ran.
        slowest: The longest single duration, in nanoseconds.
        ranges: The different pairs of start and end, in the order they first occurred. A lap in a loop starts at a
            different place in its first run than in the following ones.
    """

    name: str
    total: int
    count: int
    slowest: int
    ranges: tuple[tuple[Location, Location], ...]

    @property
    def average(self) -> int:
        """The average duration of a run, in whole nanoseconds."""
        return self.total // self.count


class Timeline:
    """
    The laps of one test, measured from mark to mark.

    The first mark is the start of the test. Every lap books the time since the previous mark under its name and sets
    a new mark. Skipping a lap only sets a new mark, so the time before it counts to no lap.

    Args:
        start: The place where the test starts, which is the first mark.
    """

    def __init__(self, start: Location) -> None:
        self.start = start
        self.laps: list[Lap] = []
        self.duration: int | None = None

        self._mark_location = start
        self._mark_time = _clock()
        self._start_time = self._mark_time

    def lap(self, name: str, location: Location) -> None:
        """
        Book the time since the previous mark under a name, and set a new mark here.

        Args:
            name: The name of the lap.
            location: The place where `lap()` was called.
        """
        now = _clock()
        self.laps.append(Lap(name=name, duration=now - self._mark_time, start=self._mark_location, end=location))

        self._mark_location = location
        self._mark_time = now

    def skip_lap(self, location: Location) -> None:
        """
        Set a new mark here without booking the time since the previous one.

        Args:
            location: The place where `skip_lap()` was called.
        """
        self._mark_location = location
        self._mark_time = _clock()

    def finish(self) -> None:
        """Store the time from the start of the test until now as the duration of the timeline."""
        self.duration = _clock() - self._start_time


def summarize(laps: Sequence[Lap]) -> list[LapSummary]:
    """
    Add up laps with the same name.

    Examples:
        ```python
        summarize(timeline.laps)  # [LapSummary(name="checkout", total=..., count=8, ...), ...]
        ```

    Args:
        laps: The measurements of a test, in the order they were taken.

    Returns:
        One summary per name, in the order in which each name first occurred.
    """
    grouped_laps: dict[str, list[Lap]] = {}
    for lap in laps:
        grouped_laps.setdefault(lap.name, []).append(lap)

    return [
        LapSummary(
            name=name,
            total=sum(lap.duration for lap in group),
            count=len(group),
            slowest=max(lap.duration for lap in group),
            ranges=tuple(dict.fromkeys((lap.start, lap.end) for lap in group)),
        )
        for name, group in grouped_laps.items()
    ]


def current_timeline() -> Timeline | None:
    """
    Return the timeline of the running test.

    Returns:
        The timeline, or `None` outside a test.
    """
    return _CURRENT.get()


@contextmanager
def timing(start: Location) -> Generator[Timeline]:
    """
    Run a test with a new timeline, which laps inside the block book their time into.

    The timeline is finished when the block ends, also if the test raises, so that its duration is known.

    Args:
        start: The place where the test starts.

    Yields:
        The new timeline.
    """
    timeline = Timeline(start)
    token = _CURRENT.set(timeline)

    try:
        yield timeline
    finally:
        timeline.finish()
        _CURRENT.reset(token)
