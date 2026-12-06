"""Assertions for exceptions."""

import re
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

    def has_message_containing(self, expected: str) -> Self:
        """
        Check that the message of the exception contains the given text.

        The message is `str(exception)`, as for `has_message`. The text is compared exactly, including case, and can
        appear anywhere in the message.

        Examples:
            ```python
            with pytest.raises(ValueError) as error_info:
                int("not a number")

            assert_that(error_info.value).has_message_containing("invalid literal")
            ```

        Args:
            expected: The text that the message must contain.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the message does not contain the given text.
        """
        __tracebackhide__ = True

        if expected not in str(self._actual):
            self._fail(check="to have a message containing", expected=expected, found=str(self._actual))
        return self

    def has_message_matching(self, pattern: str | re.Pattern[str]) -> Self:
        r"""
        Check that the message of the exception matches a regular expression.

        The pattern can match anywhere in the message, as with `re.search` and with `pytest.raises(match=...)`. To match
        the whole message, start the pattern with `^` and end it with `$`. A compiled pattern keeps its flags, for
        example `re.IGNORECASE`.

        Characters such as `(`, `.` or `?` have a special meaning in a pattern, so a message like "int() with base"
        does not match itself. For plain text, use `has_message_containing`, or escape the text with `re.escape`.

        Examples:
            ```python
            with pytest.raises(ValueError) as error_info:
                int("not a number")

            assert_that(error_info.value).has_message_matching(r"invalid literal .* base \d+")
            assert_that(error_info.value).has_message_matching(re.compile("INVALID", re.IGNORECASE))
            ```

        Args:
            pattern: The regular expression that the message must match, as text or as a compiled pattern.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the pattern does not match the message.
            ValueError: If the pattern is not a valid regular expression.
        """
        __tracebackhide__ = True

        try:
            compiled = re.compile(pattern)
        except re.error as error:
            raise ValueError(f"invalid pattern: {error}") from error

        if compiled.search(str(self._actual)) is None:
            self._fail(check="to have a message matching", expected=compiled.pattern, found=str(self._actual))
        return self

    def has_cause(self) -> Self:
        """
        Check that the exception has a cause, meaning that it was raised with `raise ... from error`.

        Only the explicit cause in `__cause__` counts. The context that Python sets on its own,
        when an exception is raised while another one is handled, does not.

        Returns:
            This assertion, to chain further checks.

        Raises:
            AssertionFailedError: If the exception has no cause.
        """
        __tracebackhide__ = True

        if self._actual.__cause__ is None:
            self._fail(check="to have a cause")
        return self

    def has_no_cause(self) -> Self:
        """
        Check that the exception has no cause, for example because it was raised with `raise ... from None`.

        Only the explicit cause in `__cause__` counts, so an exception that was raised without `from`
        while another one was handled has no cause either.

        Returns:
            This assertion, to chain further checks.

        Raises:
            AssertionFailedError: If the exception has a cause.
        """
        __tracebackhide__ = True

        if self._actual.__cause__ is not None:
            self._fail(check="not to have a cause", negated=True)
        return self

    def has_cause_instance_of(self, expected_type: type[BaseException]) -> Self:
        """
        Check that the cause of the exception is an instance of the given type or of a subclass of it.

        Only the explicit cause in `__cause__` counts, as set by `raise ... from error`.

        Args:
            expected_type: The type of exception that the cause should be, or a base class of it.

        Returns:
            This assertion, to chain further checks.

        Raises:
            AssertionFailedError: If the exception has no cause, or if its cause is of another type.
        """
        __tracebackhide__ = True

        cause = self._actual.__cause__

        if not isinstance(cause, expected_type):
            self._fail(
                check="to have a cause that is an instance of",
                expected=expected_type,
                found=None if cause is None else type(cause),
            )
        return self

    def has_note(self) -> Self:
        __tracebackhide__ = True
        return self

    def has_note_containing(self) -> Self:
        __tracebackhide__ = True
        return self

    def contains_exception_instance_of(self) -> Self:
        __tracebackhide__ = True
        return self
