"""The `@check` decorator and `fail_check`, with which custom assertion classes write their own checks."""

import functools
from collections.abc import Callable, Mapping
from typing import Any, Concatenate, NoReturn, cast

from stepline._core.failure import NotSet
from stepline.assertions._object_assert import ObjectAssert

_CHECKS: set[Callable[..., object]] = set()
"""The methods marked with `@check`, so that assertion classes can tell them apart from other public methods."""


class _CheckFailed(Exception):
    """
    Carry a failure from `fail_check` to the `@check` wrapper, which turns it into an `AssertionFailedError`.

    `fail_check` does not know the assertion it is called for, so it cannot build the failure itself. The wrapper
    catches this exception and fails with the assertion's value and description. The message only shows if
    `fail_check` is called outside a method marked with `@check`.

    Args:
        check: The check as a readable phrase, e.g. "to be expensive".
        expected: The expected value, or `NotSet.NOT_SET` if the check has none.
        found: The part of the value that the check compared with the expected value, or `NotSet.NOT_SET` if the
            check compared the value itself.
        negated: Whether the check is negated.
        details: Further values that explain the failure, by label.
    """

    def __init__(
        self,
        check: str,
        *,
        expected: object = NotSet.NOT_SET,
        found: object = NotSet.NOT_SET,
        negated: bool = False,
        details: Mapping[str, object] | None = None,
    ) -> None:
        super().__init__("fail_check() must be called inside a method marked with @check")
        self.check = check
        self.expected = expected
        self.found = found
        self.negated = negated
        self.details = details


def check[A: ObjectAssert[Any], **P](method: Callable[Concatenate[A, P], None]) -> Callable[Concatenate[A, P], A]:
    """
    Mark a method of a custom assertion class as a check.

    The method only holds the logic of the check: it reads the value from `self.actual` and calls `fail_check` if
    the value does not pass. It returns nothing. The decorator returns the assertion itself, so that checks can be
    chained, and turns a call of `fail_check` into a failure with the same message as the built-in checks. Inside a
    block of soft assertions, the failure is collected like any other.

    Every public method of a custom assertion class must be marked with `@check`, or defining the class raises a
    `TypeError`.

    Examples:
        ```python
        class MoneyAssert(ObjectAssert[Money]):
            @check
            def has_currency(self, expected: str) -> None:
                if self.actual.currency != expected:
                    fail_check("to have the currency", expected=expected, found=self.actual.currency)
        ```

    Args:
        method: The method to mark, which returns `None`.

    Returns:
        The check, which returns the assertion it was called on.
    """

    @functools.wraps(method)
    def wrapper(self: A, *args: P.args, **kwargs: P.kwargs) -> A:
        """
        Call the check, and fail with the failure that `fail_check` reported.

        Args:
            self: The assertion the check runs on.
            *args: The positional arguments of the check.
            **kwargs: The keyword arguments of the check.

        Returns:
            The assertion itself.

        Raises:
            AssertionFailedError: If the check called `fail_check`.
            TypeError: If the check returned something other than `None`.
        """
        __tracebackhide__ = True

        try:
            result = cast(object, method(self, *args, **kwargs))
        except _CheckFailed as error:
            failed_check = error
        else:
            if result is not None:
                raise TypeError(
                    f"{wrapper.__qualname__}() is marked with @check and must return None, not {type(result).__name__}"
                )

            return self

        self._fail(
            check=failed_check.check,
            expected=failed_check.expected,
            found=failed_check.found,
            negated=failed_check.negated,
            details=failed_check.details,
        )

    _CHECKS.add(wrapper)
    return wrapper


def fail_check(
    check: str,
    *,
    expected: object = NotSet.NOT_SET,
    found: object = NotSet.NOT_SET,
    negated: bool = False,
    details: Mapping[str, object] | None = None,
) -> NoReturn:
    """
    Report that the value does not pass a check, from inside a method marked with `@check`.

    The failure gets the same message as the failures of the built-in checks: a headline with the description of the
    value, the value and the check, followed by a tree with the expected value, the part of the value that was found
    and the details. The check ends here, so code after the call does not run.

    Examples:
        ```python
        fail_check("to be expensive", details={"limit": 100})
        fail_check("to have the currency", expected="EUR", found=self.actual.currency)
        fail_check("not to be free", expected=0, negated=True)
        ```

    Args:
        check: The check as a readable phrase in the infinitive, e.g. "to be expensive". It follows "expected <value>"
            in the headline.
        expected: The expected value, if the check has one. `None` is a valid expected value.
        found: The part of the value that the check compared with the expected value, e.g. its currency. Leave it out
            if the check compared the value itself.
        negated: Whether the check is negated, e.g. "not to be free". The expected value is then the value that must
            not be found.
        details: Further values that explain the failure, by label, e.g. `{"limit": 100}`. They are shown below the
            comparison, in the given order.

    Raises:
        _CheckFailed: Always, for the `@check` wrapper to turn into an `AssertionFailedError`. It only shows if the
            method is not marked with `@check`.
    """
    __tracebackhide__ = True

    raise _CheckFailed(check, expected=expected, found=found, negated=negated, details=details)


def is_check(value: object) -> bool:
    """
    Return whether a value is a method marked with `@check`.

    Args:
        value: The value to test. It must be hashable, as functions are.

    Returns:
        Whether the value is marked with `@check`.
    """
    return value in _CHECKS
