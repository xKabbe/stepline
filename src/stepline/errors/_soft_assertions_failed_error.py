"""The error raised when several checks fail inside a block of soft assertions."""

from stepline._core.failure_collector import CollectedFailure
from stepline._core.failure_message import format_collected_failures
from stepline.errors._assertion_failed_error import AssertionFailedError


class SoftAssertionsFailedError(AssertionFailedError):
    """
    Raised at the end of a block of soft assertions when several checks inside it failed.

    It is an `AssertionFailedError`, so pytest treats it as a normal test failure and code that catches
    `AssertionFailedError` catches it as well. `failure` holds the first failure, `failures` all of them.

    Args:
        failures: The failed checks, in the order they failed, each with the place of its check.
        checks: How many checks ran inside the block, passed or failed.

    Attributes:
        failures: The failed checks, in the order they failed, each with the place of its check.
        checks: How many checks ran inside the block, passed or failed.
    """

    __module__ = "stepline.errors"

    def __init__(self, failures: list[CollectedFailure], checks: int) -> None:
        super().__init__(failures[0].failure)
        self.failures = tuple(failures)
        self.checks = checks

    def __reduce__(self) -> tuple[type[SoftAssertionsFailedError], tuple[list[CollectedFailure], int]]:
        """
        Describe how to recreate the error, as its arguments differ from the ones of `AssertionFailedError`.

        Returns:
            The class and the arguments to create it again, which pickle and pytest-xdist use.
        """
        return type(self), (list(self.failures), self.checks)

    def __str__(self) -> str:
        """
        Build the message from the collected failures.

        Returns:
            The message built by `format_collected_failures()`, see there for the format.
        """
        return format_collected_failures(failures=self.failures, checks=self.checks)
