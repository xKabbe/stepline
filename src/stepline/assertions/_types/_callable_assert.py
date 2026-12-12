"""Assertions for callables."""

from collections.abc import Callable
from typing import Self

from stepline.assertions._object_assert import ObjectAssert
from stepline.assertions._types._exception_assert import ExceptionAssert


class CallableAssert(ObjectAssert[Callable[..., object]]):
    """
    Assertions for functions and other callables: whether calling them raises an exception or returns normally.

    `assert_that` returns this class for every callable that has no assertion class of its own: functions, lambdas,
    methods, `functools.partial` objects and classes, whose constructor is called.

    - Calling: `raises`, `does_not_raise`

    Each check calls the value once, without arguments. To call it with arguments, wrap the call in a lambda.
    `raises` passes for the given type and its subclasses, as `except` does, and returns an `ExceptionAssert` for the
    raised exception, so that its message, cause or notes can be checked next. An unexpected exception fails the check
    and stays visible in the traceback as the context of the failure. Exceptions outside `Exception`, such as
    `SystemExit`, are only caught when they are expected.

    All generic checks of `ObjectAssert` are available as well. Every check except `raises` returns the assertion
    itself, so checks can be chained. A failed check raises `AssertionFailedError`.

    Examples:
        ```python
        assert_that(lambda: int("not a number")).raises(ValueError).has_message_containing("invalid literal")
        assert_that(lambda: load_config("broken.json")).raises(ConfigError).has_cause_instance_of(json.JSONDecodeError)
        assert_that(lambda: parse("42")).does_not_raise()
        ```
    """

    def raises(self, expected_type: type[BaseException]) -> ExceptionAssert:
        """
        Check that calling the value raises an exception of the given type, and continue with checks on that exception.

        The value is called without arguments. To call it with arguments, wrap the call in a lambda. Subclasses of the
        given type pass as well, as with `except`. The check returns an `ExceptionAssert` for the raised exception, so
        that its message, cause or notes can be checked next.

        If the call raises an exception of another type, the check fails, and the original exception is kept as the
        context of the failure, so that its traceback stays visible.

        Examples:
            ```python
            assert_that(lambda: int("not a number")).raises(ValueError).has_message_containing("invalid literal")
            assert_that(lambda: {}["id"]).raises(KeyError)
            ```

        Args:
            expected_type: The type of exception that the call must raise.

        Returns:
            An assertion for the raised exception, so that further checks on it can be chained.

        Raises:
            AssertionFailedError: If the call raises no exception, or an exception of another type.
        """
        __tracebackhide__ = True

        check = "to raise"

        try:
            self._actual()
        except expected_type as error:
            return ExceptionAssert(error, description=self._description)
        except Exception as error:
            self._fail(check=check, expected=expected_type, found=type(error))

        self._fail(check=check, expected=expected_type)

    def does_not_raise(self) -> Self:
        """
        Check that calling the value returns normally, whatever it returns.

        The value is called once without arguments. To call it with arguments, wrap the call in a lambda. If the call
        raises an exception, the check fails, names the exception and keeps it as the context of the failure, so that
        its traceback stays visible. Exceptions outside `Exception`, such as `SystemExit` or `KeyboardInterrupt`, are
        passed on.

        Examples:
            ```python
            assert_that(lambda: parse("42")).does_not_raise()
            assert_that(lambda: config.validate()).does_not_raise()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the call raises an exception.
        """
        __tracebackhide__ = True

        try:
            self._actual()
        except Exception as error:
            self._fail(check="not to raise", negated=True, details={"raises": error})
        return self
