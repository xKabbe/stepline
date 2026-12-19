"""The error raised when several checks fail inside a block of soft assertions."""

from stepline._core.failure_collector import CollectedFailure
from stepline._core.failure_message import format_collected_failures
from stepline.errors import AssertionFailedError


class SoftAssertionsFailedError(AssertionFailedError):
    __module__ = "stepline.errors"

    def __init__(self, failures: list[CollectedFailure], checks: int) -> None:
        self.failures = failures
        self.checks = checks

    def __str__(self) -> str:
        return format_collected_failures(failures=self.failures, checks=self.checks)
