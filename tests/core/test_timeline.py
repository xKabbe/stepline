"""Tests for the timeline of a running test, which laps book their time into."""

import contextvars
from dataclasses import dataclass

import pytest

from stepline._core import timeline as timeline_module
from stepline._core.timeline import Lap, LapSummary, Location, Timeline, current_timeline, summarize, timing

START = Location(file="/project/tests/test_shop.py", line=10)
SEED = Location(file="/project/tests/test_shop.py", line=12)
CHECKOUT = Location(file="/project/tests/test_shop.py", line=15)
CLEANUP = Location(file="/project/tests/test_shop.py", line=18)
HELPER = Location(file="/project/tests/helpers/shop.py", line=7)


@dataclass
class FakeClock:
    """A clock that stands still until a test sets its time, in nanoseconds."""

    now: int = 0


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> FakeClock:
    """
    Replace the clock of the timeline with one that the test sets.

    Args:
        monkeypatch: Replaces the clock.

    Returns:
        The clock, whose time the test sets before each call of the timeline.
    """
    fake = FakeClock()
    monkeypatch.setattr(timeline_module, "_clock", lambda: fake.now)
    return fake


def _lap(name: str, duration: int, start: Location, end: Location) -> Lap:
    """
    Create a lap for the tests of `summarize`.

    Args:
        name: The name of the lap.
        duration: The duration of the lap.
        start: The start of the lap.
        end: The end of the lap.

    Returns:
        The lap.
    """
    return Lap(name=name, duration=duration, start=start, end=end)


def test_clock_counts_in_nanoseconds() -> None:
    """The clock returns whole nanoseconds that never go backwards."""
    first = timeline_module._clock()
    second = timeline_module._clock()

    assert isinstance(first, int)
    assert second >= first


def test_new_timeline_has_no_laps_and_no_duration(clock: FakeClock) -> None:
    """
    A new timeline knows its start, but has no laps, and no duration until it is finished.

    Args:
        clock: The times that the clock returns.
    """
    clock.now = 1_000
    timeline = Timeline(START)

    assert timeline.start == START
    assert timeline.laps == []
    assert timeline.duration is None


def test_first_lap_measures_from_the_start_of_the_test(clock: FakeClock) -> None:
    """
    The first lap books the time since the start of the test, from the place where the test starts.

    Args:
        clock: The times that the clock returns.
    """
    clock.now = 1_000
    timeline = Timeline(START)

    clock.now = 1_250
    timeline.lap("seed", SEED)

    assert timeline.laps == [Lap(name="seed", duration=250, start=START, end=SEED)]


def test_every_lap_measures_from_the_previous_one(clock: FakeClock) -> None:
    """
    A lap sets a new mark, so the next lap starts where the previous one ended.

    Args:
        clock: The times that the clock returns.
    """
    clock.now = 1_000
    timeline = Timeline(START)

    clock.now = 1_250
    timeline.lap("seed", SEED)
    clock.now = 1_600
    timeline.lap("checkout", CHECKOUT)
    clock.now = 1_700
    timeline.lap("checkout", CHECKOUT)

    assert timeline.laps == [
        Lap(name="seed", duration=250, start=START, end=SEED),
        Lap(name="checkout", duration=350, start=SEED, end=CHECKOUT),
        Lap(name="checkout", duration=100, start=CHECKOUT, end=CHECKOUT),
    ]


def test_skipped_lap_books_nothing_and_starts_the_next_lap(clock: FakeClock) -> None:
    """
    A skipped lap books no time, and the next lap measures from the skipped one.

    Args:
        clock: The times that the clock returns.
    """
    clock.now = 1_000
    timeline = Timeline(START)

    clock.now = 1_900
    timeline.skip_lap(SEED)
    clock.now = 2_000
    timeline.lap("checkout", CHECKOUT)

    assert timeline.laps == [Lap(name="checkout", duration=100, start=SEED, end=CHECKOUT)]


def test_finished_timeline_lasts_from_the_start_to_the_end(clock: FakeClock) -> None:
    """
    The duration covers the whole test, independent of the marks of laps and skipped laps.

    Args:
        clock: The times that the clock returns.
    """
    clock.now = 1_000
    timeline = Timeline(START)

    clock.now = 1_250
    timeline.lap("seed", SEED)
    clock.now = 1_400
    timeline.skip_lap(CHECKOUT)
    clock.now = 2_500
    timeline.finish()

    assert timeline.duration == 1_500


def test_summarize_adds_up_laps_with_the_same_name() -> None:
    """Laps with the same name become one summary with their total, count, slowest run and average."""
    laps = [
        _lap("checkout", 300, SEED, CHECKOUT),
        _lap("checkout", 500, CLEANUP, CHECKOUT),
        _lap("checkout", 200, CLEANUP, CHECKOUT),
    ]

    (summary,) = summarize(laps)

    assert summary.name == "checkout"
    assert summary.total == 1_000
    assert summary.count == 3
    assert summary.slowest == 500
    assert summary.average == 333


def test_summarize_keeps_the_order_in_which_names_first_occur() -> None:
    """The summaries follow the order of the first lap of each name, not their durations."""
    laps = [
        _lap("seed", 100, START, SEED),
        _lap("checkout", 300, SEED, CHECKOUT),
        _lap("cleanup", 900, CHECKOUT, CLEANUP),
        _lap("checkout", 300, CLEANUP, CHECKOUT),
    ]

    assert [summary.name for summary in summarize(laps)] == ["seed", "checkout", "cleanup"]


def test_summarize_keeps_every_range_once_in_the_order_it_first_occurs() -> None:
    """A lap in a loop starts at another place in its first run, and each range shows only once."""
    laps = [
        _lap("checkout", 300, SEED, CHECKOUT),
        _lap("checkout", 300, CLEANUP, CHECKOUT),
        _lap("checkout", 300, CLEANUP, CHECKOUT),
        _lap("checkout", 300, HELPER, CHECKOUT),
    ]

    (summary,) = summarize(laps)

    assert summary.ranges == ((SEED, CHECKOUT), (CLEANUP, CHECKOUT), (HELPER, CHECKOUT))


def test_summarize_of_no_laps_is_empty() -> None:
    """Without laps, there is nothing to sum up."""
    assert summarize([]) == []


def test_summary_of_a_single_lap_has_it_as_average_and_slowest() -> None:
    """A lap that ran once is its own average and slowest run."""
    assert summarize([_lap("seed", 250, START, SEED)]) == [
        LapSummary(name="seed", total=250, count=1, slowest=250, ranges=((START, SEED),)),
    ]


def test_current_timeline_is_none_outside_a_test() -> None:
    """Outside a test, there is no timeline that laps could book into."""
    assert contextvars.Context().run(current_timeline) is None


def test_timing_sets_a_new_timeline_and_restores_the_previous_one() -> None:
    """A timing block sets its own timeline and restores the one before it when it ends."""
    before = current_timeline()

    with timing(START) as timeline:
        assert current_timeline() is timeline
        assert timeline.start == START

    assert current_timeline() is before


def test_timing_finishes_the_timeline_when_the_block_ends(clock: FakeClock) -> None:
    """
    The timeline knows its duration after the block.

    Args:
        clock: The times that the clock returns.
    """
    clock.now = 1_000

    with timing(START) as timeline:
        clock.now = 4_000

    assert timeline.duration == 3_000


def test_timing_finishes_and_restores_also_if_the_test_raises(clock: FakeClock) -> None:
    """
    A failing test still gets its duration, and the next test does not book into its timeline.

    Args:
        clock: The times that the clock returns.
    """
    clock.now = 1_000
    before = current_timeline()

    def run_failing_test() -> Timeline:
        """
        Raise inside a timing block, as a failing test does.

        Returns:
            Never, as the block raises.

        Raises:
            RuntimeError: Always, as the failure of the test.
        """
        with timing(START) as timeline:
            clock.now = 2_000
            raise RuntimeError(timeline)

    with pytest.raises(RuntimeError) as error_info:
        run_failing_test()

    (timeline,) = error_info.value.args
    assert timeline.duration == 1_000
    assert current_timeline() is before
