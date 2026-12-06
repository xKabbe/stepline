"""Assertions for exceptions."""

import re
from typing import Self

from stepline.assertions._object_assert import ObjectAssert


def _contained_exceptions(error: BaseException) -> list[BaseException]:
    """
    Return all exceptions in the group, at any depth, with each nested group right before its own members.

    Args:
        error: The exception to search. An exception that is not a group contains nothing.

    Returns:
        The contained exceptions, in the order a depth-first search finds them, without the group itself.
    """
    if not isinstance(error, BaseExceptionGroup):
        return []
    contained: list[BaseException] = []
    for member in error.exceptions:
        contained.append(member)
        contained.extend(_contained_exceptions(member))
    return contained


class ExceptionAssert(ObjectAssert[BaseException]):
    """
    Assertions for exceptions: their message, their cause, their notes and, for exception groups, their contents.

    You get this assertion from `assert_that` with an exception, for example the one that `pytest.raises` caught, or
    from `CallableAssert.raises`, which calls a function and checks the exception it raises in one step. All generic
    checks of `ObjectAssert` work as well, for example `is_instance_of` for the exact type of the exception.

    The checks cover four parts of an exception:

    - **Message:** `has_message`, `has_message_containing` and `has_message_matching` check `str(exception)`, the text
        that the traceback shows after the exception type.
    - **Cause:** `has_cause`, `has_no_cause` and `has_cause_instance_of` check the exception set with
        `raise ... from error`. The context that Python sets on its own does not count.
    - **Notes:** `has_note` and `has_note_containing` check the texts added with `add_note`.
    - **Groups:** `contains_exception_instance_of` searches an exception group, including nested groups.

    Examples:
        ```python
        with pytest.raises(ConfigError) as error_info:
            load_config("broken.json")

        (
            assert_that(error_info.value)
            .has_message("invalid config: broken.json")
            .has_cause_instance_of(json.JSONDecodeError)
            .has_note_containing("line 3")
        )
        ```

        ```python
        assert_that(lambda: validate(user)).raises(ExceptionGroup).contains_exception_instance_of(KeyError)
        ```
    """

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

        Examples:
            ```python
            with pytest.raises(ConfigError) as error_info:
                load_config("broken.json")

            assert_that(error_info.value).has_cause()
            ```

        Returns:
            This assertion, so that further checks can be chained.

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

        Examples:
            ```python
            def get_setting(name: str) -> str:
                try:
                    return SETTINGS[name]
                except KeyError:
                    raise ConfigError(f"unknown setting: {name}") from None


            with pytest.raises(ConfigError) as error_info:
                get_setting("timeout")

            assert_that(error_info.value).has_no_cause()
            ```

        Returns:
            This assertion, so that further checks can be chained.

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

        Examples:
            ```python
            with pytest.raises(ConfigError) as error_info:
                load_config("broken.json")

            assert_that(error_info.value).has_cause_instance_of(json.JSONDecodeError)
            assert_that(error_info.value).has_cause_instance_of(ValueError)
            ```

        Args:
            expected_type: The type of exception that the cause should be, or a base class of it.

        Returns:
            This assertion, so that further checks can be chained.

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

    def has_note(self, expected: str) -> Self:
        """
        Check that one of the notes of the exception is exactly the given text.

        Notes are the texts added with `add_note`, which the traceback shows below the message.
        The message itself is not a note.

        Examples:
            ```python
            with pytest.raises(ValueError) as error_info:
                load_rows("data.csv")

            assert_that(error_info.value).has_note("while parsing line 3 of data.csv")
            ```

        Args:
            expected: The text that one of the notes should be.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If no note is exactly the given text.
        """
        __tracebackhide__ = True

        notes = list(getattr(self._actual, "__notes__", []))

        if expected not in notes:
            self._fail(check="to have the note", expected=expected, found=notes)
        return self

    def has_note_containing(self, expected: str) -> Self:
        """
        Check that one of the notes of the exception contains the given text.

        Each note is checked on its own, so a text spread over two notes is not found.

        Examples:
            ```python
            with pytest.raises(ValueError) as error_info:
                load_rows("data.csv")

            assert_that(error_info.value).has_note_containing("line 3")
            ```

        Args:
            expected: The text that one of the notes should contain.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If no note contains the given text.
        """
        __tracebackhide__ = True

        notes = list(getattr(self._actual, "__notes__", []))

        if not any(expected in note for note in notes):
            self._fail(check="to have a note containing", expected=expected, found=notes)
        return self

    def contains_exception_instance_of(self, expected_type: type[BaseException]) -> Self:
        """
        Check that the exception group contains an exception of the given type or of a subclass of it.

        Nested groups are searched too, and count as contained exceptions themselves. The group itself
        does not count, so an exception that is not a group contains nothing.

        Examples:
            ```python
            with pytest.raises(ExceptionGroup) as error_info:
                validate_user({"name": "Ada", "age": -1})

            assert_that(error_info.value).contains_exception_instance_of(KeyError)
            assert_that(error_info.value).contains_exception_instance_of(ValueError)
            ```

        Args:
            expected_type: The type of exception that the group should contain, or a base class of it.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the exception is not a group, or if no exception in it has the given type.
        """
        __tracebackhide__ = True

        contained = _contained_exceptions(error=self._actual)

        if not any(isinstance(error, expected_type) for error in contained):
            self._fail(
                check="to contain an exception that is an instance of",
                expected=expected_type,
                found=[type(error) for error in contained],
            )
        return self
