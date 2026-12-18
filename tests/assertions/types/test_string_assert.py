"""Tests for the assertions for strings."""

import re

import pytest

from stepline._core.failure import NotSet
from stepline.assertions import ObjectAssert, SizedAssert, StringAssert
from stepline.assertions._types._url_assert import UrlAssert
from stepline.errors import AssertionFailedError

INVALID_PATTERNS = [
    pytest.param("(", id="unclosed-group"),
    pytest.param("[a-", id="unclosed-set"),
    pytest.param("*a", id="nothing-to-repeat"),
]


def test_assert_class_is_an_object_assert() -> None:
    """The assertion is an `ObjectAssert`, so all generic checks work on strings."""
    assert issubclass(StringAssert, ObjectAssert)


def test_assert_class_is_a_sized_assert() -> None:
    """The assertion is a `SizedAssert`, so all length checks work on collections."""
    assert issubclass(StringAssert, SizedAssert)


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param("", id="empty"),
        pytest.param(" ", id="space"),
        pytest.param(" \t\n\r ", id="mixed-whitespace"),
        pytest.param("\u00a0\u2003", id="unicode-whitespace"),
    ],
)
def test_assertion_is_blank_passes_for_an_empty_or_whitespace_string(actual: str) -> None:
    """
    The check passes for an empty string and for a string of whitespace only, also whitespace outside ASCII.

    Args:
        actual: A string without visible characters.
    """
    StringAssert(actual).is_blank()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param("a", id="letter"),
        pytest.param("  a  ", id="letter-between-spaces"),
        pytest.param(".", id="punctuation"),
    ],
)
def test_assertion_is_blank_fails_for_a_visible_character(actual: str) -> None:
    """
    The check fails as soon as the string contains a character that is not whitespace.

    Args:
        actual: A string with a visible character.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).is_blank()

    assert error_info.value.failure.check == "to be blank"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param("a", id="letter"),
        pytest.param("  a  ", id="letter-between-spaces"),
        pytest.param(".", id="punctuation"),
    ],
)
def test_assertion_is_not_blank_passes_for_a_visible_character(actual: str) -> None:
    """
    The check passes if the string contains at least one character that is not whitespace.

    Args:
        actual: A string with a visible character.
    """
    StringAssert(actual).is_not_blank()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param("", id="empty"),
        pytest.param(" \t\n\r ", id="mixed-whitespace"),
        pytest.param("\u00a0\u2003", id="unicode-whitespace"),
    ],
)
def test_assertion_is_not_blank_fails_for_an_empty_or_whitespace_string(actual: str) -> None:
    """
    The check fails for an empty string and for a string of whitespace only.

    Args:
        actual: A string without visible characters.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).is_not_blank()

    assert error_info.value.failure.check == "not to be blank"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param("Hello, World!", "World", id="middle"),
        pytest.param("Hello, World!", "Hello", id="start"),
        pytest.param("Hello, World!", "!", id="end"),
        pytest.param("Hello", "Hello", id="whole-string"),
    ],
)
def test_assertion_contains_passes_for_a_contained_text(actual: str, expected: str) -> None:
    """
    The check passes if the text appears anywhere in the string, also as the whole string.

    Args:
        actual: The checked string.
        expected: A text that appears in it.
    """
    StringAssert(actual).contains(expected)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param("Hello, World!", "world", id="other-case"),
        pytest.param("Hello, World!", "Planet", id="missing"),
        pytest.param("Hello", "Hello!", id="longer-than-the-string"),
    ],
)
def test_assertion_contains_fails_for_a_missing_text(actual: str, expected: str) -> None:
    """
    The check fails if the text does not appear, and case counts.

    Args:
        actual: The checked string.
        expected: A text that does not appear in it.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).contains(expected)

    assert error_info.value.failure.check == "to contain"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


def test_assertion_contains_rejects_an_empty_text() -> None:
    """Every string contains the empty text, so the check would be meaningless."""
    with pytest.raises(ValueError, match="text must not be empty"):
        StringAssert("Hello World!").contains("")


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param("Hello, World!", "Planet", id="missing"),
        pytest.param("Hello, World!", "world", id="other-case"),
        pytest.param("", "a", id="empty-string"),
    ],
)
def test_assertion_does_not_contain_passes_for_a_missing_text(actual: str, expected: str) -> None:
    """
    The check passes if the text does not appear, and case counts.

    Args:
        actual: The checked string.
        expected: A text that does not appear in it.
    """
    StringAssert(actual).does_not_contain(expected)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param("Hello, World!", "World", id="middle"),
        pytest.param("Hello", "Hello", id="whole-string"),
    ],
)
def test_assertion_does_not_contain_fails_for_a_contained_text(actual: str, expected: str) -> None:
    """
    The check fails if the text appears anywhere in the string.

    Args:
        actual: The checked string.
        expected: A text that appears in it.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).does_not_contain(expected)

    assert error_info.value.failure.check == "not to contain"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {}


def test_assertion_does_not_contain_rejects_an_empty_text() -> None:
    """Every string contains the empty text, so the check could never pass."""
    with pytest.raises(ValueError, match="text must not be empty"):
        StringAssert("Hello World!").does_not_contain("")


@pytest.mark.parametrize(
    ("actual", "prefix"),
    [
        pytest.param("https://example.com", "https://", id="prefix"),
        pytest.param("Hello", "Hello", id="whole-string"),
    ],
)
def test_assertion_starts_with_passes_for_the_prefix(actual: str, prefix: str) -> None:
    """
    The check passes if the string starts with the prefix, also if the prefix is the whole string.

    Args:
        actual: The checked string.
        prefix: The start of the string.
    """
    StringAssert(actual).starts_with(prefix)


@pytest.mark.parametrize(
    ("actual", "prefix", "found"),
    [
        pytest.param("https//example.com", "https://", "https//e", id="other-start"),
        pytest.param("Hello", "hello", "Hello", id="other-case"),
        pytest.param("Hi", "Hello", "Hi", id="shorter-than-the-prefix"),
    ],
)
def test_assertion_starts_with_fails_and_shows_the_start(actual: str, prefix: str, found: str) -> None:
    """
    The check fails for another start, and shows as many characters of the start as the prefix has.

    Args:
        actual: The checked string.
        prefix: The start that the string does not have.
        found: The start of the string, as long as the prefix or the whole string if it is shorter.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).starts_with(prefix)

    assert error_info.value.failure.check == "to start with"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == prefix
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


def test_assertion_starts_with_rejects_an_empty_prefix() -> None:
    """Every string starts with the empty text, so the check would be meaningless."""
    with pytest.raises(ValueError, match="prefix must not be empty"):
        StringAssert("Hello World!").starts_with("")


@pytest.mark.parametrize(
    ("actual", "prefix"),
    [
        pytest.param("http://example.com", "https://", id="other-start"),
        pytest.param("Hello", "hello", id="other-case"),
        pytest.param("Hi", "Hello", id="shorter-than-the-prefix"),
    ],
)
def test_assertion_does_not_start_with_passes_for_another_start(actual: str, prefix: str) -> None:
    """
    The check passes if the string does not start with the prefix, and case counts.

    Args:
        actual: The checked string.
        prefix: A start that the string does not have.
    """
    StringAssert(actual).does_not_start_with(prefix)


@pytest.mark.parametrize(
    ("actual", "prefix"),
    [
        pytest.param("https://example.com", "https://", id="prefix"),
        pytest.param("Hello", "Hello", id="whole-string"),
    ],
)
def test_assertion_does_not_start_with_fails_for_the_prefix(actual: str, prefix: str) -> None:
    """
    The check fails if the string starts with the prefix.

    Args:
        actual: The checked string.
        prefix: The start of the string.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).does_not_start_with(prefix)

    assert error_info.value.failure.check == "not to start with"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == prefix
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {}


def test_assertion_does_not_start_with_rejects_an_empty_prefix() -> None:
    """Every string starts with the empty text, so the check could never pass."""
    with pytest.raises(ValueError, match="prefix must not be empty"):
        StringAssert("Hello World!").does_not_start_with("")


@pytest.mark.parametrize(
    ("actual", "suffix"),
    [
        pytest.param("report.csv", ".csv", id="suffix"),
        pytest.param("Hello", "Hello", id="whole-string"),
    ],
)
def test_assertion_ends_with_passes_for_the_suffix(actual: str, suffix: str) -> None:
    """
    The check passes if the string ends with the suffix, also if the suffix is the whole string.

    Args:
        actual: The checked string.
        suffix: The end of the string.
    """
    StringAssert(actual).ends_with(suffix)


@pytest.mark.parametrize(
    ("actual", "suffix", "found"),
    [
        pytest.param("report.json", ".csv", "json", id="other-end"),
        pytest.param("report.CSV", ".csv", ".CSV", id="other-case"),
        pytest.param("Hi", "Hello", "Hi", id="shorter-than-the-suffix"),
    ],
)
def test_assertion_ends_with_fails_and_shows_the_end(actual: str, suffix: str, found: str) -> None:
    """
    The check fails for another end, and shows as many characters of the end as the suffix has.

    Args:
        actual: The checked string.
        suffix: The end that the string does not have.
        found: The end of the string, as long as the suffix or the whole string if it is shorter.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).ends_with(suffix)

    assert error_info.value.failure.check == "to end with"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == suffix
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


def test_assertion_ends_with_rejects_an_empty_suffix() -> None:
    """Every string ends with the empty text, so the check would be meaningless."""
    with pytest.raises(ValueError, match="suffix must not be empty"):
        StringAssert("Hello World!").ends_with("")


@pytest.mark.parametrize(
    ("actual", "suffix"),
    [
        pytest.param("report.json", ".csv", id="other-end"),
        pytest.param("report.CSV", ".csv", id="other-case"),
        pytest.param("Hi", "Hello", id="shorter-than-the-suffix"),
    ],
)
def test_assertion_does_not_end_with_passes_for_another_end(actual: str, suffix: str) -> None:
    """
    The check passes if the string does not end with the suffix, and case counts.

    Args:
        actual: The checked string.
        suffix: An end that the string does not have.
    """
    StringAssert(actual).does_not_end_with(suffix)


@pytest.mark.parametrize(
    ("actual", "suffix"),
    [
        pytest.param("report.csv", ".csv", id="suffix"),
        pytest.param("Hello", "Hello", id="whole-string"),
    ],
)
def test_assertion_does_not_end_with_fails_for_the_suffix(actual: str, suffix: str) -> None:
    """
    The check fails if the string ends with the suffix.

    Args:
        actual: The checked string.
        suffix: The end of the string.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).does_not_end_with(suffix)

    assert error_info.value.failure.check == "not to end with"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == suffix
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {}


def test_assertion_does_not_end_with_rejects_an_empty_suffix() -> None:
    """Every string ends with the empty text, so the check could never pass."""
    with pytest.raises(ValueError, match="suffix must not be empty"):
        StringAssert("Hello World!").does_not_end_with("")


@pytest.mark.parametrize(
    ("actual", "pattern"),
    [
        pytest.param("order-17", r"order-\d+", id="text-pattern"),
        pytest.param("ORDER-17", re.compile(r"order-\d+", re.IGNORECASE), id="compiled-pattern-with-flags"),
        pytest.param("", r"\d*", id="empty-string"),
    ],
)
def test_assertion_matches_passes_if_the_pattern_matches_the_whole_string(
    actual: str, pattern: str | re.Pattern[str]
) -> None:
    """
    The check passes if the pattern matches the whole string, and a compiled pattern keeps its flags.

    Args:
        actual: The checked string.
        pattern: A pattern that matches the whole string.
    """
    StringAssert(actual).matches(pattern)


@pytest.mark.parametrize(
    ("actual", "pattern", "expected"),
    [
        pytest.param("order-17", r"\d+", r"\d+", id="only-a-part"),
        pytest.param("order-17!", r"order-\d+", r"order-\d+", id="extra-character-at-the-end"),
        pytest.param("ORDER-17", re.compile(r"order-\d+"), r"order-\d+", id="compiled-pattern-without-flags"),
    ],
)
def test_assertion_matches_fails_if_the_pattern_matches_only_a_part(
    actual: str, pattern: str | re.Pattern[str], expected: str
) -> None:
    """
    The check fails if the pattern does not match the whole string, even if it matches a part, and shows the pattern.

    Args:
        actual: The checked string.
        pattern: A pattern that does not match the whole string.
        expected: The pattern as text, also for a compiled pattern.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).matches(pattern)

    assert error_info.value.failure.check == "to match"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize("pattern", INVALID_PATTERNS)
def test_assertion_matches_rejects_an_invalid_pattern(pattern: str) -> None:
    """
    A pattern that is not a valid regular expression is a mistake in the test, and the message says why.

    Args:
        pattern: An invalid regular expression.
    """
    with pytest.raises(ValueError, match="invalid pattern: "):
        StringAssert("Hello World!").matches(pattern)


@pytest.mark.parametrize(
    ("actual", "pattern"),
    [
        pytest.param("order-17", r"\d+", id="only-a-part"),
        pytest.param("ORDER-17", re.compile(r"order-\d+"), id="compiled-pattern-without-flags"),
    ],
)
def test_assertion_does_not_match_passes_if_the_pattern_does_not_match_the_whole_string(
    actual: str, pattern: str | re.Pattern[str]
) -> None:
    """
    The check passes if the pattern does not match the whole string, even if it matches a part.

    Args:
        actual: The checked string.
        pattern: A pattern that does not match the whole string.
    """
    StringAssert(actual).does_not_match(pattern)


@pytest.mark.parametrize(
    ("actual", "pattern", "expected"),
    [
        pytest.param("order-17", r"order-\d+", r"order-\d+", id="text-pattern"),
        pytest.param(
            "ORDER-17", re.compile(r"order-\d+", re.IGNORECASE), r"order-\d+", id="compiled-pattern-with-flags"
        ),
    ],
)
def test_assertion_does_not_match_fails_if_the_pattern_matches_the_whole_string(
    actual: str, pattern: str | re.Pattern[str], expected: str
) -> None:
    """
    The check fails if the pattern matches the whole string, and shows the pattern.

    Args:
        actual: The checked string.
        pattern: A pattern that matches the whole string.
        expected: The pattern as text, also for a compiled pattern.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).does_not_match(pattern)

    assert error_info.value.failure.check == "not to match"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize("pattern", INVALID_PATTERNS)
def test_assertion_does_not_match_rejects_an_invalid_pattern(pattern: str) -> None:
    """
    A pattern that is not a valid regular expression is a mistake in the test, and the message says why.

    Args:
        pattern: An invalid regular expression.
    """
    with pytest.raises(ValueError, match="invalid pattern: "):
        StringAssert("Hello World!").does_not_match(pattern)


@pytest.mark.parametrize(
    ("actual", "pattern"),
    [
        pytest.param("order-17 shipped", r"\d+", id="part"),
        pytest.param("order-17", r"order-\d+", id="whole-string"),
        pytest.param("Order shipped", re.compile("SHIPPED", re.IGNORECASE), id="compiled-pattern-with-flags"),
    ],
)
def test_assertion_contains_pattern_passes_if_the_pattern_matches_anywhere(
    actual: str, pattern: str | re.Pattern[str]
) -> None:
    """
    The check passes if the pattern matches any part of the string, also the whole string.

    Args:
        actual: The checked string.
        pattern: A pattern that matches a part of the string.
    """
    StringAssert(actual).contains_pattern(pattern)


@pytest.mark.parametrize(
    ("actual", "pattern", "expected"),
    [
        pytest.param("order shipped", r"\d+", r"\d+", id="text-pattern"),
        pytest.param("Order shipped", re.compile("SHIPPED"), "SHIPPED", id="compiled-pattern-without-flags"),
    ],
)
def test_assertion_contains_pattern_fails_if_the_pattern_matches_nowhere(
    actual: str, pattern: str | re.Pattern[str], expected: str
) -> None:
    """
    The check fails if the pattern matches no part of the string, and shows the pattern.

    Args:
        actual: The checked string.
        pattern: A pattern that matches nowhere in the string.
        expected: The pattern as text, also for a compiled pattern.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).contains_pattern(pattern)

    assert error_info.value.failure.check == "to contain a match for"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize("pattern", INVALID_PATTERNS)
def test_assertion_contains_pattern_rejects_an_invalid_pattern(pattern: str) -> None:
    """
    A pattern that is not a valid regular expression is a mistake in the test, and the message says why.

    Args:
        pattern: An invalid regular expression.
    """
    with pytest.raises(ValueError, match="invalid pattern: "):
        StringAssert("Hello World!").contains_pattern(pattern)


@pytest.mark.parametrize(
    ("actual", "pattern"),
    [
        pytest.param("order shipped", r"\d+", id="text-pattern"),
        pytest.param("Order shipped", re.compile("SHIPPED"), id="compiled-pattern-without-flags"),
        pytest.param("", r"\w+", id="empty-string"),
    ],
)
def test_assertion_does_not_contain_pattern_passes_if_the_pattern_matches_nowhere(
    actual: str, pattern: str | re.Pattern[str]
) -> None:
    """
    The check passes if the pattern matches no part of the string.

    Args:
        actual: The checked string.
        pattern: A pattern that matches nowhere in the string.
    """
    StringAssert(actual).does_not_contain_pattern(pattern)


@pytest.mark.parametrize(
    ("actual", "pattern", "expected", "match", "position"),
    [
        pytest.param("Started\nERROR: disk full", r"ERROR|Traceback", r"ERROR|Traceback", "ERROR", 8, id="part"),
        pytest.param("order-17", r"order-\d+", r"order-\d+", "order-17", 0, id="whole-string"),
        pytest.param("a1 b22 c333", r"\d+", r"\d+", "1", 1, id="first-of-several-matches"),
        pytest.param(
            "Order shipped",
            re.compile("SHIPPED", re.IGNORECASE),
            "SHIPPED",
            "shipped",
            6,
            id="compiled-pattern-with-flags",
        ),
    ],
)
def test_assertion_does_not_contain_pattern_fails_and_names_the_first_match(
    actual: str, pattern: str | re.Pattern[str], expected: str, match: str, position: int
) -> None:
    """
    The check fails if the pattern matches any part of the string, and names the first match and its position.

    Args:
        actual: The checked string.
        pattern: A pattern that matches a part of the string.
        expected: The pattern as text, also for a compiled pattern.
        match: The text of the first match.
        position: The position where the first match starts, counted from zero.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).does_not_contain_pattern(pattern)

    assert error_info.value.failure.check == "not to contain a match for"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {"match": match, "position": position}


def test_assertion_does_not_contain_pattern_names_an_empty_match() -> None:
    """A pattern that matches the empty text matches every string, and the message names the empty match."""
    actual = "Hello"

    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).does_not_contain_pattern(r"\d*")

    assert error_info.value.failure.details == {"match": "", "position": 0}


@pytest.mark.parametrize("pattern", INVALID_PATTERNS)
def test_assertion_does_not_contain_pattern_rejects_an_invalid_pattern(pattern: str) -> None:
    """
    A pattern that is not a valid regular expression is a mistake in the test, and the message says why.

    Args:
        pattern: An invalid regular expression.
    """
    with pytest.raises(ValueError, match="invalid pattern: "):
        StringAssert("Hello World!").does_not_contain_pattern(pattern)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param("Hello", "hELLO", id="mixed-case"),
        pytest.param("Hello", "Hello", id="same-case"),
        pytest.param("Straße", "STRASSE", id="german-sharp-s"),
        pytest.param("ΣΊΣΥΦΟΣ", "σίσυφος", id="greek-final-sigma"),
    ],
)
def test_assertion_is_equal_to_ignoring_case_passes_for_the_same_text_in_another_case(
    actual: str, expected: str
) -> None:
    """
    The check passes for the same text in any case, also where a character changes its length or form with the case.

    Args:
        actual: The checked string.
        expected: The same text in another case.
    """
    StringAssert(actual).is_equal_to_ignoring_case(expected)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param("Hello", "Hallo", id="other-letter"),
        pytest.param("Hello", "Hello ", id="extra-space"),
    ],
)
def test_assertion_is_equal_to_ignoring_case_fails_for_another_text(actual: str, expected: str) -> None:
    """
    The check fails for a text that differs in more than case, and whitespace counts.

    Args:
        actual: The checked string.
        expected: Another text.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).is_equal_to_ignoring_case(expected)

    assert error_info.value.failure.check == "to be equal, ignoring case, to"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param("Hello  World", "Hello World", id="run-of-spaces"),
        pytest.param("Hello\n\tWorld", "Hello World", id="line-break-and-tab"),
        pytest.param("  Hello World\n", "Hello World", id="whitespace-at-the-ends"),
        pytest.param("", "   ", id="empty-and-blank"),
    ],
)
def test_assertion_is_equal_to_ignoring_whitespace_passes_if_only_whitespace_differs(
    actual: str, expected: str
) -> None:
    """
    The check passes if the texts differ only in how much whitespace separates words, or in whitespace at the ends.

    Args:
        actual: The checked string.
        expected: The same words with other whitespace.
    """
    StringAssert(actual).is_equal_to_ignoring_whitespace(expected)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param("HelloWorld", "Hello World", id="missing-space"),
        pytest.param("Hello World", "hello world", id="other-case"),
        pytest.param("Hello World", "Hello World!", id="other-text"),
    ],
)
def test_assertion_is_equal_to_ignoring_whitespace_fails_if_more_than_whitespace_differs(
    actual: str, expected: str
) -> None:
    """
    The check fails if a space between words is missing, or the texts differ in anything but whitespace.

    Args:
        actual: The checked string.
        expected: A text that differs in more than whitespace.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).is_equal_to_ignoring_whitespace(expected)

    assert error_info.value.failure.check == "to be equal, ignoring whitespace, to"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param("hello", id="letters"),
        pytest.param("hello world 42!", id="with-digits-and-punctuation"),
        pytest.param("straße", id="german-sharp-s"),
        pytest.param("", id="empty"),
        pytest.param("42", id="no-letters"),
    ],
)
def test_assertion_is_lower_case_passes_without_upper_case_letters(actual: str) -> None:
    """
    The check passes if no character changes when the string is converted to lower case.

    Args:
        actual: A string without upper-case letters.
    """
    StringAssert(actual).is_lower_case()


@pytest.mark.parametrize(
    ("actual", "position", "character"),
    [
        pytest.param("Hello", 0, "H", id="first-letter"),
        pytest.param("hello World", 6, "W", id="later-letter"),
        pytest.param("größE", 4, "E", id="after-non-ascii-letters"),
    ],
)
def test_assertion_is_lower_case_fails_and_names_the_first_upper_case_letter(
    actual: str, position: int, character: str
) -> None:
    """
    The check fails for an upper-case letter, and names the position and the character of the first one.

    Args:
        actual: A string with an upper-case letter.
        position: The position of the first upper-case letter, counted from zero.
        character: The first upper-case letter.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).is_lower_case()

    assert error_info.value.failure.check == "to be lower case"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"position": position, "character": character}


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param("HELLO", id="letters"),
        pytest.param("HELLO WORLD 42!", id="with-digits-and-punctuation"),
        pytest.param("GRÜSSE", id="german-umlaut"),
        pytest.param("", id="empty"),
        pytest.param("42", id="no-letters"),
    ],
)
def test_assertion_is_upper_case_passes_without_lower_case_letters(actual: str) -> None:
    """
    The check passes if no character changes when the string is converted to upper case.

    Args:
        actual: A string without lower-case letters.
    """
    StringAssert(actual).is_upper_case()


@pytest.mark.parametrize(
    ("actual", "position", "character"),
    [
        pytest.param("hELLO", 0, "h", id="first-letter"),
        pytest.param("HELLO world", 6, "w", id="later-letter"),
        pytest.param("STRAßE", 4, "ß", id="german-sharp-s"),
    ],
)
def test_assertion_is_upper_case_fails_and_names_the_first_lower_case_letter(
    actual: str, position: int, character: str
) -> None:
    """
    The check fails for a lower-case letter, and names the position and the character of the first one.

    Args:
        actual: A string with a lower-case letter.
        position: The position of the first lower-case letter, counted from zero.
        character: The first lower-case letter.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).is_upper_case()

    assert error_info.value.failure.check == "to be upper case"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"position": position, "character": character}


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param("0", id="single-digit"),
        pytest.param("0123456789", id="all-digits"),
        pytest.param("007", id="leading-zeros"),
    ],
)
def test_assertion_is_digits_passes_for_the_digits_0_to_9(actual: str) -> None:
    """
    The check passes if the string consists of the digits 0 to 9 only.

    Args:
        actual: A string of digits.
    """
    StringAssert(actual).is_digits()


@pytest.mark.parametrize(
    ("actual", "position", "character"),
    [
        pytest.param("ID-42", 0, "I", id="letters"),
        pytest.param("-42", 0, "-", id="sign"),
        pytest.param("4.2", 1, ".", id="decimal-point"),
        pytest.param("1 000", 1, " ", id="space"),
        pytest.param("2²", 1, "²", id="superscript-digit"),
        pytest.param("٤٢", 0, "٤", id="arabic-indic-digits"),
    ],
)
def test_assertion_is_digits_fails_and_names_the_first_other_character(
    actual: str, position: int, character: str
) -> None:
    """
    The check fails for any other character, also for digits outside 0 to 9, and names the first one.

    Args:
        actual: A string with a character that is not a digit from 0 to 9.
        position: The position of the first such character, counted from zero.
        character: The first such character.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).is_digits()

    assert error_info.value.failure.check == "to contain only digits"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"position": position, "character": character}


def test_assertion_is_digits_fails_for_an_empty_string() -> None:
    """An empty string has no digits, so it fails, and the message has no character to name."""
    actual = ""

    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).is_digits()

    assert error_info.value.failure.check == "to contain only digits"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param("abc123", id="ascii"),
        pytest.param("Müller2", id="umlaut"),
        pytest.param("Straße", id="german-sharp-s"),
        pytest.param("42", id="digits-only"),
    ],
)
def test_assertion_is_alphanumeric_passes_for_letters_and_digits(actual: str) -> None:
    """
    The check passes if the string consists of letters of any language and the digits 0 to 9 only.

    Args:
        actual: A string of letters and digits.
    """
    StringAssert(actual).is_alphanumeric()


@pytest.mark.parametrize(
    ("actual", "position", "character"),
    [
        pytest.param("user_42", 4, "_", id="underscore"),
        pytest.param("Hello World", 5, " ", id="space"),
        pytest.param("x²", 1, "²", id="superscript-digit"),
    ],
)
def test_assertion_is_alphanumeric_fails_and_names_the_first_other_character(
    actual: str, position: int, character: str
) -> None:
    """
    The check fails for any other character, also for digits outside 0 to 9, and names the first one.

    Args:
        actual: A string with a character that is neither a letter nor a digit from 0 to 9.
        position: The position of the first such character, counted from zero.
        character: The first such character.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).is_alphanumeric()

    assert error_info.value.failure.check == "to contain only letters and digits"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"position": position, "character": character}


def test_assertion_is_alphanumeric_fails_for_an_empty_string() -> None:
    """An empty string has no letters or digits, so it fails, and the message has no character to name."""
    actual = ""

    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).is_alphanumeric()

    assert error_info.value.failure.check == "to contain only letters and digits"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param("https://google.com:443/search?q=1#top", id="absolute"),
        pytest.param("/search?q=1", id="relative"),
        pytest.param("mailto:ada@example.com", id="without-host"),
        pytest.param("http://[::1]:8080/", id="ipv6"),
    ],
)
def test_conversion_as_url_returns_a_url_assert(actual: str) -> None:
    """
    The conversion returns a `UrlAssert` for absolute and relative URLs alike.

    Args:
        actual: A URL as a string.
    """
    assertion = StringAssert(actual).as_url()

    assert type(assertion) is UrlAssert


def test_conversion_as_url_keeps_the_string_and_the_description() -> None:
    """The URL checks show the original string and the description in their failure messages."""
    actual = "https://example.com"

    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual, description="order link").as_url().has_scheme("ftp")

    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.description == "order link"


@pytest.mark.parametrize(
    ("actual", "reason"),
    [
        pytest.param("", "the string is empty", id="empty"),
        pytest.param("https://example.com/my file", "the string contains whitespace", id="space"),
        pytest.param(" https://example.com", "the string contains whitespace", id="leading-space"),
        pytest.param("https://example.com\n", "the string contains whitespace", id="line-break"),
        pytest.param("http://[::1/", "Invalid IPv6 URL", id="unclosed-ipv6-address"),
        pytest.param("https://example.com:99999", "Port out of range 0-65535", id="port-out-of-range"),
        pytest.param(
            "https://example.com:abc", "Port could not be cast to integer value as 'abc'", id="port-not-a-number"
        ),
    ],
)
def test_conversion_as_url_fails_for_a_string_that_is_not_a_url_and_names_the_reason(actual: str, reason: str) -> None:
    """
    The conversion fails for a string that cannot be a URL, and names the reason.

    Args:
        actual: A string that is not a valid URL.
        reason: Why it is not a URL.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        StringAssert(actual).as_url()

    assert error_info.value.failure.check == "to be a URL"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"reason": reason}
