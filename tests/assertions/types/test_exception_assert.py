"""Tests for the assertions for exceptions."""

import re

import pytest

from stepline._core.failure import NotSet
from stepline.assertions import ExceptionAssert, ObjectAssert
from stepline.errors import AssertionFailedError

INVALID_LITERAL = "invalid literal for int() with base 10: 'not a number'"


class ParseError(Exception):
    """An exception with its own `__str__`, whose message differs from its argument."""

    def __init__(self, line: int) -> None:
        """
        Create the error for a line.

        Args:
            line: The line in which parsing failed.
        """
        super().__init__(line)
        self.line = line

    def __str__(self) -> str:
        """Build the message from the line."""
        return f"parse error in line {self.line}"


def raised_from(cause: BaseException | None) -> ValueError:
    """
    Return a new error, raised with `raise ... from cause`.

    Args:
        cause: The exception to chain as the cause, or `None` for `raise ... from None`.

    Returns:
        The raised error, with `cause` as its cause.
    """
    try:
        raise ValueError("invalid input") from cause
    except ValueError as error:
        return error


def raised_while_handling(handled: BaseException) -> ValueError:
    """
    Return a new error, raised without `from` while another exception was handled.

    Args:
        handled: The exception that was handled when the error was raised.

    Returns:
        The raised error, with `handled` as its context but without a cause.
    """
    try:
        try:
            raise handled
        except type(handled):
            raise ValueError("invalid input")  # noqa: B904
    except ValueError as error:
        return error


def with_notes(error: BaseException, *notes: str) -> BaseException:
    """
    Add the given notes to the error, in order.

    Args:
        error: The error to add the notes to.
        notes: The notes to add.

    Returns:
        The same error, with the notes added.
    """
    for note in notes:
        error.add_note(note)
    return error


def test_assert_class_is_an_object_assert() -> None:
    """The assertion is an `ObjectAssert`, so all generic checks work on exceptions."""
    assert issubclass(ExceptionAssert, ObjectAssert)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(ValueError("invalid input"), "invalid input", id="text"),
        pytest.param(KeyError("id"), "'id'", id="key-error-with-quotes"),
        pytest.param(ValueError("a", 1), "('a', 1)", id="several-arguments"),
        pytest.param(ValueError(), "", id="no-arguments"),
        pytest.param(ParseError(3), "parse error in line 3", id="own-str"),
    ],
)
def test_assertion_has_message_passes_for_the_same_message(actual: BaseException, expected: str) -> None:
    """
    The check passes if `str(exception)` equals the text, also where it differs from the first argument.

    Args:
        actual: The exception to check.
        expected: The message of the exception.
    """
    ExceptionAssert(actual).has_message(expected)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(ValueError("invalid input"), "invalid", id="part-of-the-message"),
        pytest.param(ValueError("invalid input"), "Invalid input", id="different-case"),
        pytest.param(ValueError("invalid input"), "invalid input ", id="trailing-space"),
        pytest.param(KeyError("id"), "id", id="key-error-without-quotes"),
        pytest.param(ParseError(3), "3", id="argument-instead-of-message"),
    ],
)
def test_assertion_has_message_fails_for_another_message(actual: BaseException, expected: str) -> None:
    """
    The check fails if the message differs from the text, even only in a part, the case or a space.

    Args:
        actual: The exception to check.
        expected: A text that differs from the message.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ExceptionAssert(actual).has_message(expected)

    assert error_info.value.failure.check == "to have the message"
    assert error_info.value.failure.expected is expected
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.found == str(actual)
    assert error_info.value.failure.negated is False


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(ValueError(INVALID_LITERAL), "invalid literal", id="start"),
        pytest.param(ValueError(INVALID_LITERAL), "base 10", id="middle"),
        pytest.param(ValueError(INVALID_LITERAL), "'not a number'", id="end"),
        pytest.param(ValueError(INVALID_LITERAL), INVALID_LITERAL, id="whole-message"),
        pytest.param(ValueError(INVALID_LITERAL), "", id="empty-text"),
        pytest.param(KeyError("id"), "id", id="key-error"),
        pytest.param(ParseError(3), "line 3", id="own-str"),
    ],
)
def test_assertion_has_message_containing_passes_for_messages_with_the_text(
    actual: BaseException, expected: str
) -> None:
    """
    The check passes if the text appears anywhere in the message, or is the whole message.

    Args:
        actual: The exception to check.
        expected: A text that the message contains.
    """
    ExceptionAssert(actual).has_message_containing(expected)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(ValueError(INVALID_LITERAL), "Invalid literal", id="different-case"),
        pytest.param(ValueError(INVALID_LITERAL), "float", id="missing-text"),
        pytest.param(ValueError(INVALID_LITERAL), f"{INVALID_LITERAL}!", id="longer-than-the-message"),
        pytest.param(ValueError(), "anything", id="empty-message"),
    ],
)
def test_assertion_has_message_containing_fails_for_messages_without_the_text(
    actual: BaseException, expected: str
) -> None:
    """
    The check fails if the message does not contain the text, compared exactly, including case.

    Args:
        actual: The exception to check.
        expected: A text that the message does not contain.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ExceptionAssert(actual).has_message_containing(expected)

    assert error_info.value.failure.check == "to have a message containing"
    assert error_info.value.failure.expected is expected
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.found == str(actual)
    assert error_info.value.failure.negated is False


@pytest.mark.parametrize(
    ("actual", "pattern"),
    [
        pytest.param(ValueError(INVALID_LITERAL), r"invalid literal", id="plain-text"),
        pytest.param(ValueError(INVALID_LITERAL), r"base \d+", id="character-class"),
        pytest.param(ValueError(INVALID_LITERAL), r"^invalid .* number'$", id="whole-message"),
        pytest.param(ValueError(INVALID_LITERAL), re.compile("INVALID", re.IGNORECASE), id="compiled-with-flags"),
        pytest.param(ValueError(INVALID_LITERAL), re.escape("int() with base"), id="escaped-special-characters"),
        pytest.param(ValueError(), r"^$", id="empty-message"),
    ],
)
def test_assertion_has_message_matching_passes_for_matching_messages(
    actual: BaseException, pattern: str | re.Pattern[str]
) -> None:
    """
    The check passes if the pattern matches anywhere in the message, also with anchors, flags or escaped text.

    Args:
        actual: The exception to check.
        pattern: A pattern that matches the message.
    """
    ExceptionAssert(actual).has_message_matching(pattern)


@pytest.mark.parametrize(
    ("actual", "pattern"),
    [
        pytest.param(ValueError(INVALID_LITERAL), r"float", id="no-match"),
        pytest.param(ValueError(INVALID_LITERAL), r"INVALID", id="different-case-without-flag"),
        pytest.param(ValueError(INVALID_LITERAL), r"int() with base", id="unescaped-special-characters"),
        pytest.param(ValueError(INVALID_LITERAL), r"^base", id="start-anchor"),
        pytest.param(ValueError(INVALID_LITERAL), r"number$", id="end-anchor"),
    ],
)
def test_assertion_has_message_matching_fails_for_other_messages(
    actual: BaseException, pattern: str | re.Pattern[str]
) -> None:
    """
    The check fails if the pattern does not match, including text with unescaped special characters.

    Args:
        actual: The exception to check.
        pattern: A pattern that does not match the message.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ExceptionAssert(actual).has_message_matching(pattern)

    assert error_info.value.failure.check == "to have a message matching"
    assert error_info.value.failure.expected == pattern
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.found == str(actual)
    assert error_info.value.failure.negated is False


@pytest.mark.parametrize(
    "pattern",
    [
        pytest.param("(", id="unclosed-group"),
        pytest.param("[a-", id="unclosed-character-set"),
        pytest.param("*", id="nothing-to-repeat"),
    ],
)
def test_assertion_has_message_matching_rejects_an_invalid_pattern(pattern: str) -> None:
    """
    An invalid pattern is a mistake in the test, not a failed check.

    Args:
        pattern: A pattern that is not a valid regular expression.
    """
    with pytest.raises(ValueError, match="invalid pattern:"):
        ExceptionAssert(ValueError(INVALID_LITERAL)).has_message_matching(pattern)


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(raised_from(KeyError("id")), id="exception"),
        pytest.param(raised_from(SystemExit(1)), id="base-exception"),
        pytest.param(raised_from(ValueError("invalid literal")), id="same-type-as-the-error"),
    ],
)
def test_assertion_has_cause_passes(actual: BaseException) -> None:
    """
    The check passes if the exception was raised with `from` and another exception.

    Args:
        actual: An exception with a cause.
    """
    ExceptionAssert(actual).has_cause()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(ValueError("invalid input"), id="never-raised"),
        pytest.param(raised_from(None), id="from-none"),
        pytest.param(raised_while_handling(KeyError("id")), id="context-only"),
    ],
)
def test_assertion_has_cause_fails(actual: BaseException) -> None:
    """
    The check fails if the exception has no cause, also if it has only a context.

    Args:
        actual: An exception without a cause.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ExceptionAssert(actual).has_cause()

    assert error_info.value.failure.check == "to have a cause"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(ValueError("invalid input"), id="never-raised"),
        pytest.param(raised_from(None), id="from-none"),
        pytest.param(raised_while_handling(KeyError("id")), id="context-only"),
    ],
)
def test_assertion_has_no_cause_passes(actual: BaseException) -> None:
    """
    The check passes if the exception has no cause, also if it has a context.

    Args:
        actual: An exception without a cause.
    """
    ExceptionAssert(actual).has_no_cause()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(raised_from(KeyError("id")), id="exception"),
        pytest.param(raised_from(SystemExit(1)), id="base-exception"),
    ],
)
def test_assertion_has_no_cause_fails(actual: BaseException) -> None:
    """
    The check fails if the exception was raised with `from` and another exception.

    Args:
        actual: An exception with a cause.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ExceptionAssert(actual).has_no_cause()

    assert error_info.value.failure.check == "not to have a cause"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is True


@pytest.mark.parametrize(
    ("actual", "expected_type"),
    [
        pytest.param(raised_from(KeyError("id")), KeyError, id="same-type"),
        pytest.param(raised_from(KeyError("id")), LookupError, id="subclass-of-the-type"),
        pytest.param(raised_from(KeyError("id")), Exception, id="exception-base-class"),
        pytest.param(raised_from(SystemExit(1)), SystemExit, id="system-exit"),
        pytest.param(raised_from(SystemExit(1)), BaseException, id="base-exception"),
    ],
)
def test_assertion_has_cause_instance_of_passes(actual: BaseException, expected_type: type[BaseException]) -> None:
    """
    The check passes if the cause is an instance of the given type or of a subclass of it.

    Args:
        actual: An exception with a cause.
        expected_type: The type of the cause, or a base class of it.
    """
    ExceptionAssert(actual).has_cause_instance_of(expected_type)


@pytest.mark.parametrize(
    ("actual", "expected_type", "cause_type"),
    [
        pytest.param(raised_from(KeyError("id")), TypeError, KeyError, id="unrelated-type"),
        pytest.param(raised_from(LookupError("id")), KeyError, LookupError, id="base-class-of-the-type"),
        pytest.param(raised_from(SystemExit(1)), Exception, SystemExit, id="outside-exception"),
    ],
)
def test_assertion_has_cause_instance_of_fails_for_another_type(
    actual: BaseException, expected_type: type[BaseException], cause_type: type[BaseException]
) -> None:
    """
    The check fails if the cause is of another type, and names the type of the cause.

    Args:
        actual: An exception with a cause.
        expected_type: The type that the cause should be.
        cause_type: The type that the cause is.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ExceptionAssert(actual).has_cause_instance_of(expected_type)

    assert error_info.value.failure.check == "to have a cause that is an instance of"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected_type
    assert error_info.value.failure.found is cause_type
    assert error_info.value.failure.negated is False


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(ValueError("invalid input"), id="never-raised"),
        pytest.param(raised_from(None), id="from-none"),
        pytest.param(raised_while_handling(KeyError("id")), id="context-only"),
    ],
)
def test_assertion_has_cause_instance_of_fails_without_a_cause(actual: BaseException) -> None:
    """
    The check fails if the exception has no cause, even if its context is of the given type.

    Args:
        actual: An exception without a cause.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ExceptionAssert(actual).has_cause_instance_of(KeyError)

    assert error_info.value.failure.check == "to have a cause that is an instance of"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is KeyError
    assert error_info.value.failure.found is None
    assert error_info.value.failure.negated is False


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(
            with_notes(ValueError("invalid input"), "while parsing line 3"), "while parsing line 3", id="only-note"
        ),
        pytest.param(
            with_notes(ValueError("invalid input"), "while parsing line 3", "in config.toml"),
            "while parsing line 3",
            id="first-of-several-notes",
        ),
        pytest.param(
            with_notes(ValueError("invalid input"), "while parsing line 3", "in config.toml"),
            "in config.toml",
            id="last-of-several-notes",
        ),
        pytest.param(with_notes(ValueError("invalid input"), ""), "", id="empty-note"),
        pytest.param(with_notes(SystemExit(1), "during shutdown"), "during shutdown", id="base-exception"),
    ],
)
def test_assertion_has_note_passes(actual: BaseException, expected: str) -> None:
    """
    The check passes if one of the notes is exactly the given text.

    Args:
        actual: An exception with notes.
        expected: The text of one of its notes.
    """
    ExceptionAssert(actual).has_note(expected)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(ValueError("invalid input"), "invalid input", id="message-is-not-a-note"),
        pytest.param(
            with_notes(ValueError("invalid input"), "while parsing line 3"), "while parsing", id="part-of-a-note"
        ),
        pytest.param(
            with_notes(ValueError("invalid input"), "while parsing line 3"), "While parsing line 3", id="other-case"
        ),
        pytest.param(
            with_notes(ValueError("invalid input"), "while parsing line 3 "),
            "while parsing line 3",
            id="trailing-space",
        ),
        pytest.param(
            with_notes(ValueError("invalid input"), "while parsing", "line 3"),
            "while parsing\nline 3",
            id="two-notes-joined",
        ),
    ],
)
def test_assertion_has_note_fails(actual: BaseException, expected: str) -> None:
    """
    The check fails if no note is exactly the given text, and shows all notes.

    Args:
        actual: An exception without the note.
        expected: The text that no note is.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ExceptionAssert(actual).has_note(expected)

    assert error_info.value.failure.check == "to have the note"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is expected
    assert type(error_info.value.failure.found) is list
    assert error_info.value.failure.negated is False


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(
            with_notes(ValueError("invalid input"), "while parsing line 3"), "while parsing line 3", id="whole-note"
        ),
        pytest.param(with_notes(ValueError("invalid input"), "while parsing line 3"), "line", id="part-of-a-note"),
        pytest.param(
            with_notes(ValueError("invalid input"), "while parsing line 3", "in config.toml"),
            "config",
            id="part-of-a-later-note",
        ),
        pytest.param(with_notes(ValueError("invalid input"), "while parsing line 3"), "", id="empty-text"),
    ],
)
def test_assertion_has_note_containing_passes(actual: BaseException, expected: str) -> None:
    """
    The check passes if one of the notes contains the given text.

    Args:
        actual: An exception with notes.
        expected: A text that one of its notes contains.
    """
    ExceptionAssert(actual).has_note_containing(expected)


@pytest.mark.parametrize(
    ("actual", "expected", "notes"),
    [
        pytest.param(ValueError("invalid input"), "", [], id="no-notes"),
        pytest.param(ValueError("invalid input"), "invalid", [], id="message-is-not-a-note"),
        pytest.param(
            with_notes(ValueError("invalid input"), "while parsing line 3"),
            "Line",
            ["while parsing line 3"],
            id="other-case",
        ),
        pytest.param(
            with_notes(ValueError("invalid input"), "while parsing", "line 3"),
            "parsing line",
            ["while parsing", "line 3"],
            id="spread-over-two-notes",
        ),
    ],
)
def test_assertion_has_note_containing_fails(actual: BaseException, expected: str, notes: list[str]) -> None:
    """
    The check fails if no note contains the given text, and shows all notes.

    Args:
        actual: An exception without such a note.
        expected: A text that no note contains.
        notes: The notes of the exception, as the failure shows them.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ExceptionAssert(actual).has_note_containing(expected)

    assert error_info.value.failure.check == "to have a note containing"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is expected
    assert error_info.value.failure.found == notes
    assert error_info.value.failure.found is not getattr(actual, "__notes__", None)
    assert error_info.value.failure.negated is False


@pytest.mark.parametrize(
    ("actual", "expected_type"),
    [
        pytest.param(ExceptionGroup("errors", [ValueError("invalid input"), KeyError("id")]), KeyError, id="member"),
        pytest.param(ExceptionGroup("errors", [KeyError("id")]), LookupError, id="subclass-of-the-type"),
        pytest.param(
            ExceptionGroup("errors", [ValueError("invalid input"), ExceptionGroup("nested", [KeyError("id")])]),
            KeyError,
            id="member-of-a-nested-group",
        ),
        pytest.param(
            ExceptionGroup("errors", [ExceptionGroup("nested", [ValueError("invalid input")])]),
            ExceptionGroup,
            id="nested-group-itself",
        ),
        pytest.param(BaseExceptionGroup("errors", [SystemExit(1)]), SystemExit, id="base-exception-group"),
    ],
)
def test_assertion_contains_exception_instance_of_passes(
    actual: BaseException, expected_type: type[BaseException]
) -> None:
    """
    The check passes if the group contains an exception of the given type or of a subclass of it, at any depth.

    Args:
        actual: An exception group.
        expected_type: The type of a contained exception, or a base class of it.
    """
    ExceptionAssert(actual).contains_exception_instance_of(expected_type)


@pytest.mark.parametrize(
    ("actual", "expected_type", "contained_types"),
    [
        pytest.param(
            ExceptionGroup("errors", [ValueError("invalid input")]), KeyError, [ValueError], id="unrelated-type"
        ),
        pytest.param(
            ExceptionGroup("errors", [LookupError("id")]), KeyError, [LookupError], id="base-class-of-the-type"
        ),
        pytest.param(
            ExceptionGroup("errors", [ValueError("invalid input")]), ExceptionGroup, [ValueError], id="group-itself"
        ),
        pytest.param(ValueError("invalid input"), ValueError, [], id="not-a-group"),
    ],
)
def test_assertion_contains_exception_instance_of_fails(
    actual: BaseException, expected_type: type[BaseException], contained_types: list[type[BaseException]]
) -> None:
    """
    The check fails if no contained exception has the given type, and shows the types of all contained exceptions.

    Args:
        actual: An exception group, or an exception that is not a group.
        expected_type: The type that no contained exception has.
        contained_types: The types of all contained exceptions, in the order they are searched.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ExceptionAssert(actual).contains_exception_instance_of(expected_type)

    assert error_info.value.failure.check == "to contain an exception that is an instance of"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is expected_type
    assert error_info.value.failure.found == contained_types
    assert error_info.value.failure.negated is False
