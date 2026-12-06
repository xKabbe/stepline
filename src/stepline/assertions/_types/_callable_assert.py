"""Assertions for callables."""

from collections.abc import Callable

from stepline.assertions._object_assert import ObjectAssert
from stepline.assertions._types._exception_assert import ExceptionAssert


class CallableAssert(ObjectAssert[Callable[..., object]]):
    """Assertions for functions and other callables."""

    # TODO: Extend class-docstring with the list of checks and examples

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
