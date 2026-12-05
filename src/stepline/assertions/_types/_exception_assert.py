"""Assertions for exceptions."""

from typing import Self

from stepline.assertions._object_assert import ObjectAssert


class ExceptionAssert(ObjectAssert[BaseException]):
    """Assertions for exception instances."""

    # TODO: Extend class-docstring with the list of checks and examples

    def has_message(self, expected: str) -> Self:
        """
        Check that the message of the exception equals the given text.

        The message is `str(exception)`, the text that a traceback shows after the exception type. For most exceptions,
        this is the text given when raising it. Some exceptions show it differently: `str(KeyError("id"))` is `'id'`
        with quotes, because `KeyError` shows its key with `repr`, and an exception raised with several arguments shows
        all of them as a tuple.

        Examples:
            ```python
            with pytest.raises(ValueError) as error_info:
                int("not a number")

            assert_that(error_info.value).has_message("invalid literal for int() with base 10: 'not a number'")
            ```

        Args:
            expected: The text that the message must equal.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the message differs from the given text.
        """
        __tracebackhide__ = True

        if str(self._actual) != expected:
            self._fail(check="to have the message", expected=expected, found=str(self._actual))
        return self
