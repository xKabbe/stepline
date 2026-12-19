"""Collects failed checks instead of raising them, for soft assertions and later for steps."""

import inspect
import os
from collections.abc import Generator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field

from stepline._core.failure import Failure

_CURRENT: ContextVar[FailureCollector | None] = ContextVar("stepline_failure_collector", default=None)
"""The collector of the outermost block in this thread or task, or `None` outside a block."""


@dataclass(frozen=True, kw_only=True, slots=True)
class CollectedFailure:
    """
    A failed check that was collected, together with the place where the check was called.

    Attributes:
        failure: The failure that describes the failed check.
        location: Where the check was called, as "path:line", e.g. "tests/test_orders.py:29".
    """

    failure: Failure
    location: str


@dataclass(kw_only=True, slots=True)
class FailureCollector:
    """
    Counts the checks inside a block of soft assertions and keeps the ones that failed, in the order they failed.

    Attributes:
        failures: The failed checks, each with the place where it was called.
        checks: How many checks ran inside the block, passed or failed.
    """

    failures: list[CollectedFailure] = field(default_factory=list)
    checks: int = 0

    def record_check(self) -> None:
        """Count a check that ran inside the block, whether it passed or failed."""
        self.checks += 1

    def record_failure(self, failure: Failure, *, location: str) -> None:
        """
        Keep a failed check, without counting it, as it was already counted when it started.

        Args:
            failure: The failure that describes the failed check.
            location: Where the check was called, as "path:line".
        """
        self.failures.append(CollectedFailure(failure=failure, location=location))


def current_collector() -> FailureCollector | None:
    """
    Return the collector of the block that is running in this thread or task, if there is one.

    Returns:
        The collector of the outermost block, or `None` outside a block.
    """
    return _CURRENT.get()


def caller_location() -> str:
    """
    Return the place of the first call outside stepline, which is the line of the check in the test.

    Returns:
        The place as "path:line", with the path relative to the current directory if possible, or "<unknown>" if
        there is no frame outside stepline.
    """
    frame = inspect.currentframe()
    while frame is not None:
        module = frame.f_globals.get("__name__", "")

        if not (module == "stepline" or module.startswith("stepline.")):
            try:
                path = os.path.relpath(frame.f_code.co_filename)
            except ValueError:
                path = frame.f_code.co_filename

            return f"{path}:{frame.f_lineno}"

        frame = frame.f_back

    return "<unknown>"


@contextmanager
def collecting() -> Generator[tuple[FailureCollector, bool]]:
    """
    Collect failed checks inside the `with` block, joining the collector of an outer block if there is one.

    Yields:
        The collector, and whether this block is the outermost one, which is the one that reports the failures.
    """
    outer = _CURRENT.get()
    if outer is not None:
        yield outer, False
        return

    collector = FailureCollector()

    token = _CURRENT.set(collector)

    try:
        yield collector, True
    finally:
        _CURRENT.reset(token)
