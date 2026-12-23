"""The part of the pytest plugin that measures the laps of each test and shows them at the end of the run."""

from collections.abc import Generator
from dataclasses import asdict, dataclass, field
from typing import Any

import pytest

from stepline._core.timeline import Lap, Location, Timeline, summarize, timing
from stepline._render.timings import build_timings

_TIMELINE = pytest.StashKey[Timeline]()
"""The timeline of a test with laps, kept on its item from the end of the call to its report."""


@dataclass(kw_only=True, slots=True)
class _TestTimings:
    """The timings of one test, collected from its reports in the main process."""

    setup: int = 0
    call: int = 0
    teardown: int = 0
    start: Location | None = None
    laps: list[Lap] = field(default_factory=list)

    @property
    def total(self) -> int:
        """The duration of setup, call and teardown together, in nanoseconds."""
        return self.setup + self.call + self.teardown


class TimingsPlugin:
    """Measure the laps of each test, collect them in the main process and show them at the end of the run."""

    def __init__(self) -> None:
        self._tests: dict[str, _TestTimings] = {}

    @pytest.hookimpl(wrapper=True)
    def pytest_runtest_call(self, item: pytest.Item) -> Generator[None]:
        """
        Set the timeline of the test around its call, and keep it on the item if the test called `lap()`.

        Args:
            item: The test that runs.

        Yields:
            Control to pytest, which runs the test.

        Returns:
            The result of the test call.
        """
        if not isinstance(item, pytest.Function):
            return (yield)

        code = item.obj.__code__
        with timing(Location(file=code.co_filename, line=code.co_firstlineno)) as timeline:
            try:
                return (yield)
            finally:
                if timeline.laps:
                    item.stash[_TIMELINE] = timeline

    @pytest.hookimpl(wrapper=True)
    def pytest_runtest_makereport(self, item: pytest.Item) -> Generator[None, pytest.TestReport, pytest.TestReport]:
        """
        Attach the laps of the test to the report of its call, so that they reach the main process with pytest-xdist.

        Args:
            item: The test that the report is for.

        Yields:
            Control to pytest, which builds the report.

        Returns:
            The report, with the laps in its attribute `stepline_laps` for the call of a test with laps.
        """
        report = yield

        if report.when == "call":
            timeline = item.stash.get(_TIMELINE, None)
            if timeline is not None:
                vars(report)["stepline_laps"] = _laps_to_data(timeline)

        return report

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        """
        Collect the durations of setup and teardown and the laps of the call, in the main process.

        Args:
            report: The report of a phase of a test, or of a subtest.
        """
        timings = self._tests.setdefault(report.nodeid, _TestTimings())

        if report.when == "setup":
            timings.setup = _nanoseconds(report.duration)
        elif report.when == "teardown":
            timings.teardown = _nanoseconds(report.duration)

        data = getattr(report, "stepline_laps", None)
        if data is not None:
            timings.start, timings.call, timings.laps = _laps_from_data(data)

    def pytest_terminal_summary(self, terminalreporter: pytest.TerminalReporter) -> None:
        """
        Show the timings of every test with laps, the slowest test first.

        Args:
            terminalreporter: The reporter that writes to the terminal.
        """
        tests = sorted(
            ((nodeid, timings) for nodeid, timings in self._tests.items() if timings.laps),
            key=lambda test: test[1].total,
            reverse=True,
        )
        if not tests:
            return

        terminalreporter.write_sep("=", "stepline timings")

        for index, (nodeid, timings) in enumerate(tests):
            if index > 0:
                terminalreporter.write_line("")

            lines = build_timings(
                nodeid,
                setup=timings.setup,
                call=timings.call,
                teardown=timings.teardown,
                laps=summarize(timings.laps),
                test_file=timings.start.file if timings.start is not None else "",
                root=terminalreporter.config.rootpath,
            )
            for line in lines:
                for text, markup in line:
                    terminalreporter.write(text, **dict.fromkeys(markup, True))
                terminalreporter.line("")


def _nanoseconds(seconds: float) -> int:
    """
    Convert a duration from seconds, as pytest reports it, to nanoseconds.

    Args:
        seconds: The duration in seconds.

    Returns:
        The duration in nanoseconds.
    """
    return round(seconds * 1_000_000_000)


def _laps_to_data(timeline: Timeline) -> dict[str, object]:
    """
    Turn a timeline into plain values, which pytest-xdist can send to the main process.

    Args:
        timeline: The finished timeline of a test.

    Returns:
        The start of the test, the duration of its call and its laps, as dictionaries, lists, strings and numbers.
    """
    return {
        "start": asdict(timeline.start),
        "call": timeline.duration,
        "laps": [asdict(lap) for lap in timeline.laps],
    }


def _laps_from_data(data: dict[str, Any]) -> tuple[Location, int, list[Lap]]:
    """
    Turn the plain values of `_laps_to_data` back into locations and laps.

    Args:
        data: The values attached to the report of the call.

    Returns:
        The start of the test, the duration of its call and its laps.
    """
    laps = [
        Lap(
            name=lap["name"],
            duration=lap["duration"],
            start=Location(**lap["start"]),
            end=Location(**lap["end"]),
        )
        for lap in data["laps"]
    ]
    return Location(**data["start"]), data["call"], laps
