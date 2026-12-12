"""Tests for the assertions for callables."""

from collections.abc import Callable
from functools import partial

import pytest

from stepline._core.failure import NotSet
from stepline.assertions import CallableAssert, ExceptionAssert, ObjectAssert
from stepline.errors import AssertionFailedError

ERROR = ValueError("invalid input")


def raise_error(error: BaseException) -> None:
    """
    Raise the given error, as a callable for `partial`, because a lambda cannot raise.

    Args:
        error: The error to raise.

    Raises:
        BaseException: Always, the given error.
    """
    raise error


def do_nothing() -> None:
    """Return without raising, as a callable that raises nothing."""


def test_assert_class_is_an_object_assert() -> None:
    """The assertion is an `ObjectAssert`, so all generic checks work on callables."""
    assert issubclass(CallableAssert, ObjectAssert)


@pytest.mark.parametrize(
    ("actual", "expected_type"),
    [
        pytest.param(lambda: int("not a number"), ValueError, id="lambda"),
        pytest.param(partial(raise_error, KeyError("id")), KeyError, id="same-type"),
        pytest.param(partial(raise_error, KeyError("id")), LookupError, id="subclass-of-the-type"),
        pytest.param(partial(raise_error, KeyError("id")), Exception, id="exception-base-class"),
        pytest.param(range, TypeError, id="class-without-required-arguments"),
        pytest.param(partial(raise_error, SystemExit(1)), SystemExit, id="system-exit"),
        pytest.param(partial(raise_error, KeyboardInterrupt()), KeyboardInterrupt, id="keyboard-interrupt"),
    ],
)
def test_assertion_raises_passes_for_the_expected_exception(
    actual: Callable[[], object], expected_type: type[BaseException]
) -> None:
    """
    The check passes if the call raises the given type or a subclass of it, also exceptions outside `Exception`.

    Args:
        actual: A callable that raises.
        expected_type: The type of exception, or a base class of it.
    """
    CallableAssert(actual).raises(expected_type)


def test_assertion_raises_returns_an_assertion_for_the_raised_exception() -> None:
    """The check returns an `ExceptionAssert` for exactly the exception that the call raised."""
    assertion = CallableAssert(partial(raise_error, ERROR)).raises(ValueError)

    assert type(assertion) is ExceptionAssert
    assertion.is_same_as(ERROR)


def test_assertion_raises_passes_the_description_on() -> None:
    """The description of the callable reaches the assertion for the raised exception."""
    with pytest.raises(AssertionFailedError) as error_info:
        CallableAssert(partial(raise_error, ERROR), description="parse value").raises(ValueError).is_none()

    assert error_info.value.failure.description == "parse value"


def test_assertion_raises_calls_the_value_once() -> None:
    """The check calls the callable exactly once, so that side effects do not happen twice."""
    calls = []

    def parse() -> None:
        """Record the call and raise, as a callable with a side effect."""
        calls.append(None)
        raise ERROR

    CallableAssert(lambda: parse()).raises(ValueError)

    assert len(calls) == 1


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(do_nothing, id="function"),
        pytest.param(lambda: 1, id="lambda"),
        pytest.param(int, id="class"),
    ],
)
def test_assertion_raises_fails_if_nothing_is_raised(actual: Callable[[], object]) -> None:
    """
    The check fails if the call returns normally, whatever it returns.

    Args:
        actual: A callable that raises nothing.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CallableAssert(actual).raises(ValueError)

    assert error_info.value.failure.check == "to raise"
    assert error_info.value.failure.expected is ValueError
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.__context__ is None


@pytest.mark.parametrize(
    ("actual", "expected_type", "raised_type"),
    [
        pytest.param(lambda: int("not a number"), KeyError, ValueError, id="unrelated-type"),
        pytest.param(partial(raise_error, LookupError("id")), KeyError, LookupError, id="base-class-of-the-type"),
    ],
)
def test_assertion_raises_fails_for_another_exception_type(
    actual: Callable[[], object], expected_type: type[BaseException], raised_type: type[BaseException]
) -> None:
    """
    The check fails for another type, names it in the failure and keeps the raised exception as context.

    Args:
        actual: A callable that raises another type.
        expected_type: The type of exception that the call should raise.
        raised_type: The type of exception that the call raises.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CallableAssert(actual).raises(expected_type)

    assert error_info.value.failure.check == "to raise"
    assert error_info.value.failure.expected is expected_type
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.found is raised_type
    assert error_info.value.failure.negated is False
    assert type(error_info.value.__context__) is raised_type


def test_assertion_raises_lets_unexpected_base_exceptions_through() -> None:
    """An unexpected exception outside `Exception`, such as `SystemExit`, is not turned into a failed check."""
    with pytest.raises(SystemExit):
        CallableAssert(partial(raise_error, SystemExit(1))).raises(ValueError)


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(do_nothing, id="function"),
        pytest.param(lambda: 1, id="lambda-with-a-value"),
        pytest.param(int, id="class"),
        pytest.param(lambda: ValueError("invalid input"), id="exception-returned-not-raised"),
    ],
)
def test_assertion_does_not_raise_passes_if_the_call_returns(actual: Callable[[], object]) -> None:
    """
    The check passes if the call returns normally, whatever it returns, also an exception object.

    Args:
        actual: A callable that raises nothing.
    """
    CallableAssert(actual).does_not_raise()


def test_assertion_does_not_raise_returns_the_assertion_itself() -> None:
    """The check returns the assertion for the callable, so that further checks can be chained."""
    assertion = CallableAssert(do_nothing).does_not_raise()

    assert assertion.does_not_raise() is assertion


def test_assertion_does_not_raise_calls_the_value_once() -> None:
    """The check calls the callable exactly once, so that side effects do not happen twice."""
    calls = []

    def parse() -> None:
        """Record the call, as a callable without a side effect."""
        calls.append(None)

    CallableAssert(lambda: parse()).does_not_raise()

    assert len(calls) == 1


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(partial(raise_error, ERROR), id="function"),
        pytest.param(partial(raise_error, KeyError("id")), id="other-exception"),
    ],
)
def test_assertion_does_not_raise_fails_and_names_the_raised_exception(actual: Callable[[], object]) -> None:
    """
    The check fails if the call raises an exception, names it and keeps it as the context of the failure.

    Args:
        actual: A callable that raises an exception.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CallableAssert(actual).does_not_raise()

    assert error_info.value.failure.check == "not to raise"
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {"raised": error_info.value.__context__}


def test_assertion_does_not_raise_lets_base_exceptions_through() -> None:
    """An exception outside `Exception`, such as `SystemExit`, is not turned into a failed check."""
    with pytest.raises(SystemExit):
        CallableAssert(partial(raise_error, SystemExit(1))).does_not_raise()
