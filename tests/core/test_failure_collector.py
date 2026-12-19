"""Tests for the collector that keeps failed checks inside a block of soft assertions."""

import asyncio
import inspect
import os
import threading

import pytest

from stepline._core.failure import Failure
from stepline._core.failure_collector import (
    CollectedFailure,
    FailureCollector,
    caller_location,
    collecting,
    current_collector,
)

FAILURE = Failure(check="to be equal to", actual=4, expected=5)
OTHER_FAILURE = Failure(check="to contain", actual=[1, 2, 3], expected=4)


def _line() -> int:
    """
    Return the line of the call, to compare it with the location of a check on the same line.

    Returns:
        The line number of the caller.
    """
    return inspect.stack()[1].lineno


def test_collector_starts_without_checks_and_failures() -> None:
    """A new collector has counted no checks and kept no failures."""
    collector = FailureCollector()

    assert collector.checks == 0
    assert collector.failures == []


def test_collector_counts_every_recorded_check() -> None:
    """Each recorded check adds one to the count, whether it passed or failed."""
    collector = FailureCollector()

    collector.record_check()
    collector.record_check()

    assert collector.checks == 2


def test_collector_keeps_failures_with_their_location_in_order() -> None:
    """Failures are kept in the order they were recorded, each with the place of its check."""
    collector = FailureCollector()

    collector.record_failure(FAILURE, location="tests/test_orders.py:29")
    collector.record_failure(OTHER_FAILURE, location="tests/test_orders.py:31")

    assert collector.failures == [
        CollectedFailure(failure=FAILURE, location="tests/test_orders.py:29"),
        CollectedFailure(failure=OTHER_FAILURE, location="tests/test_orders.py:31"),
    ]


def test_collector_does_not_count_a_failure_as_a_check() -> None:
    """Recording a failure keeps it without counting it, as the check was already counted when it started."""
    collector = FailureCollector()

    collector.record_failure(FAILURE, location="tests/test_orders.py:29")

    assert collector.checks == 0


def test_there_is_no_collector_outside_a_block() -> None:
    """Outside a block there is no collector, so checks raise as usual."""
    assert current_collector() is None


def test_collecting_provides_a_new_collector_as_the_outermost_block() -> None:
    """A block without an outer one gets a collector of its own and is the one that reports."""
    with collecting() as (collector, outermost):
        assert current_collector() is collector
        assert outermost is True


def test_collecting_removes_the_collector_at_the_end_of_the_block() -> None:
    """After the block, there is no collector any more."""
    with collecting():
        pass

    assert current_collector() is None


def test_collecting_removes_the_collector_after_an_exception() -> None:
    """The collector is removed even if the block ends with an exception, so later checks raise as usual."""
    with pytest.raises(KeyError), collecting():
        raise KeyError("email")

    assert current_collector() is None


def test_collecting_joins_the_collector_of_an_outer_block() -> None:
    """A nested block uses the collector of the outer block and is not the one that reports."""
    with collecting() as (outer, _), collecting() as (inner, outermost):
        assert inner is outer
        assert outermost is False


def test_collecting_keeps_the_outer_collector_after_a_nested_block() -> None:
    """When a nested block ends, the outer block still collects into its own collector."""
    with collecting() as (outer, _):
        with collecting():
            pass

        assert current_collector() is outer


def test_collecting_gives_each_thread_its_own_collector() -> None:
    """A thread started inside a block does not see the collector of the block."""
    seen: list[FailureCollector | None] = []

    with collecting():
        thread = threading.Thread(target=lambda: seen.append(current_collector()))
        thread.start()
        thread.join()

    assert seen == [None]


def test_collecting_gives_each_async_task_its_own_collector() -> None:
    """Two tasks that run at the same time each collect into a block of their own."""

    async def collect(location: str) -> FailureCollector:
        """
        Collect one failure in a block of its own, while the other task runs in between.

        Args:
            location: The location to record, to tell the tasks apart.

        Returns:
            The collector of the task.
        """
        with collecting() as (collector, _):
            await asyncio.sleep(0)
            collector.record_failure(FAILURE, location=location)
            await asyncio.sleep(0)
            return collector

    async def collect_both() -> list[FailureCollector]:
        """
        Run both tasks at the same time.

        Returns:
            The collectors of both tasks.
        """
        return list(await asyncio.gather(collect("first"), collect("second")))

    first, second = asyncio.run(collect_both())

    assert first is not second
    assert [collected.location for collected in first.failures] == ["first"]
    assert [collected.location for collected in second.failures] == ["second"]


def test_caller_location_names_the_line_of_the_call_outside_stepline() -> None:
    """The location skips the frames of stepline and names the calling line, with the path relative to the cwd."""
    location, line = caller_location(), _line()

    assert location == f"{os.path.relpath(__file__)}:{line}"


def test_caller_location_falls_back_to_the_full_path(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    If no relative path exists, as for a file on another drive on Windows, the full path is used.

    Args:
        monkeypatch: Lets `os.path.relpath` fail as it does across drives.
    """

    def fail(path: str) -> str:
        """
        Fail as `os.path.relpath` does for a path on another drive.

        Args:
            path: The path to make relative.

        Raises:
            ValueError: Always.
        """
        raise ValueError(f"path is on mount 'D:', start on mount 'C:': {path}")

    monkeypatch.setattr(os.path, "relpath", fail)

    location, line = caller_location(), _line()

    assert location == f"{__file__}:{line}"


def test_caller_location_is_unknown_without_frames(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Without any frame outside stepline, the location is unknown.

    Args:
        monkeypatch: Lets `inspect.currentframe` return no frame, as some Python implementations do.
    """
    monkeypatch.setattr(inspect, "currentframe", lambda: None)

    assert caller_location() == "<unknown>"
