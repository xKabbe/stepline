"""Tests for the error that stepline raises when several checks fail inside a block of soft assertions."""

import pickle

from stepline._core.failure import Failure
from stepline._core.failure_collector import CollectedFailure
from stepline._core.failure_message import format_collected_failures
from stepline.errors import AssertionFailedError, SoftAssertionsFailedError

FIRST = Failure(check="to be equal to", actual=4, expected=5)
SECOND = Failure(check="to be positive", actual=-2)
COLLECTED = [
    CollectedFailure(failure=FIRST, location="tests/test_orders.py:15"),
    CollectedFailure(failure=SECOND, location="tests/test_orders.py:17"),
]


def test_error_is_an_assertion_failed_error() -> None:
    """The error is an `AssertionFailedError`, so pytest and code that catches single failures treat it alike."""
    error = SoftAssertionsFailedError(COLLECTED, 3)

    assert isinstance(error, AssertionFailedError)
    assert isinstance(error, AssertionError)


def test_error_holds_the_first_failure_like_a_single_failure() -> None:
    """`failure` is the first failure, so code written for `AssertionFailedError` finds a failure there."""
    error = SoftAssertionsFailedError(COLLECTED, 3)

    assert error.failure is FIRST


def test_error_holds_all_failures_and_the_number_of_checks() -> None:
    """The error keeps every collected failure, in order and unchangeable, and how many checks ran."""
    error = SoftAssertionsFailedError(COLLECTED, 3)

    assert error.failures == tuple(COLLECTED)
    assert error.checks == 3


def test_error_message_lists_all_failures() -> None:
    """The message is the one that `format_collected_failures()` builds for the failures."""
    error = SoftAssertionsFailedError(COLLECTED, 3)

    assert str(error) == format_collected_failures(COLLECTED, checks=3)


def test_error_belongs_to_the_public_errors_module() -> None:
    """Tracebacks show the error as `stepline.errors.SoftAssertionsFailedError`, its public name."""
    assert SoftAssertionsFailedError.__module__ == "stepline.errors"


def test_error_can_be_pickled() -> None:
    """The error survives pickling, which pytest-xdist needs to send failures from its workers."""
    error = SoftAssertionsFailedError(COLLECTED, 3)
    restored = pickle.loads(pickle.dumps(error))

    assert isinstance(restored, SoftAssertionsFailedError)
    assert restored.failures == tuple(COLLECTED)
    assert restored.checks == 3
