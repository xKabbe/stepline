"""Tests for the assertions for `bytes` and `bytearray` values."""

import pytest

from stepline._core.failure import NotSet
from stepline.assertions import BytesAssert, ObjectAssert, SizedAssert
from stepline.errors import AssertionFailedError

GREETING_UTF8 = b"Gr\xc3\xbc\xc3\x9fe"
GREETING_LATIN1 = b"Gr\xfc\xdfe"


def test_assert_class_is_an_object_assert() -> None:
    """The assertion is an `ObjectAssert`, so all generic checks work on `bytes` and `bytearray` values."""
    assert issubclass(BytesAssert, ObjectAssert)


def test_assert_class_is_a_sized_assert() -> None:
    """The assertion is a `SizedAssert`, so all length checks work on collections."""
    assert issubclass(BytesAssert, SizedAssert)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(b"<html><title>", b"<title>", id="sequence"),
        pytest.param(b"abc", b"abc", id="whole-value"),
        pytest.param(bytearray(b"abc"), b"b", id="bytearray-value"),
        pytest.param(b"abc", bytearray(b"b"), id="bytearray-argument"),
        pytest.param(b"abc", 0x61, id="single-byte"),
        pytest.param(b"a\x00b", 0x00, id="null-byte"),
        pytest.param(b"\xff", 255, id="highest-byte"),
    ],
)
def test_assertion_contains_passes_for_contained_bytes(
    actual: bytes | bytearray, expected: bytes | bytearray | int
) -> None:
    """
    The check passes if the byte sequence appears as a whole, or if the single byte appears anywhere.

    Args:
        actual: A value with the bytes.
        expected: The byte sequence to look for, or a single byte as an `int`.
    """
    BytesAssert(actual).contains(expected)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(b"abc", b"x", id="missing"),
        pytest.param(b"abc", b"ac", id="not-in-a-row"),
        pytest.param(b"abc", b"bac", id="other-order"),
        pytest.param(b"abc", b"A", id="other-case"),
        pytest.param(b"abc", b"abcd", id="longer-than-the-value"),
        pytest.param(bytearray(b"abc"), bytearray(b"x"), id="bytearray"),
    ],
)
def test_assertion_contains_fails_for_a_missing_byte_sequence(
    actual: bytes | bytearray, expected: bytes | bytearray | int
) -> None:
    """
    The check fails if the byte sequence does not appear as a whole, in order.

    Args:
        actual: A value without the byte sequence.
        expected: The byte sequence to look for.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        BytesAssert(actual).contains(expected)

    assert error_info.value.failure.check == "to contain"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is expected
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("actual", "expected", "shown"),
    [
        pytest.param(b"some title", 0x01, b"\x01", id="control-byte"),
        pytest.param(b"abc", 0x41, b"A", id="printable-byte"),
        pytest.param(b"", 0x00, b"\x00", id="empty-value"),
    ],
)
def test_assertion_contains_fails_for_a_missing_single_byte_and_shows_it_as_bytes(
    actual: bytes, expected: int, shown: bytes
) -> None:
    """
    The check fails if the single byte does not appear, and shows it as bytes, in the same notation as the value.

    Args:
        actual: A value without the byte.
        expected: The byte to look for, as an `int`.
        shown: The byte as the failure shows it.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        BytesAssert(actual).contains(expected)

    assert error_info.value.failure.check == "to contain the byte"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == shown
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    "expected",
    [
        pytest.param(b"", id="bytes"),
        pytest.param(bytearray(), id="bytearray"),
    ],
)
def test_assertion_contains_rejects_an_empty_byte_sequence(expected: bytes | bytearray) -> None:
    """
    Every value contains an empty byte sequence, so the check would always pass and is a mistake in the test.

    Args:
        expected: An empty byte sequence.
    """
    with pytest.raises(ValueError, match="byte sequence must not be empty"):
        BytesAssert(b"abc").contains(expected)


@pytest.mark.parametrize(
    "expected",
    [
        pytest.param(-1, id="negative"),
        pytest.param(256, id="above-255"),
    ],
)
def test_assertion_contains_rejects_an_int_that_is_not_a_byte(expected: int) -> None:
    """
    A single byte is a number from 0 to 255, so any other number is a mistake in the test.

    Args:
        expected: A number outside the range of a byte.
    """
    with pytest.raises(ValueError, match="byte must be from 0 to 255"):
        BytesAssert(b"abc").contains(expected)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(b"abc", b"x", id="missing"),
        pytest.param(b"abc", b"ac", id="not-in-a-row"),
        pytest.param(b"abc", b"A", id="other-case"),
        pytest.param(bytearray(b"abc"), bytearray(b"x"), id="bytearray"),
        pytest.param(b"abc", 0x00, id="single-byte"),
        pytest.param(b"", 0x00, id="empty-value"),
    ],
)
def test_assertion_does_not_contain_passes_for_missing_bytes(
    actual: bytes | bytearray, expected: bytes | bytearray | int
) -> None:
    """
    The check passes if the byte sequence does not appear as a whole, or if the single byte does not appear at all.

    Args:
        actual: A value without the bytes.
        expected: The byte sequence that must not appear, or a single byte as an `int`.
    """
    BytesAssert(actual).does_not_contain(expected)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(b"line\r\n", b"\r\n", id="sequence"),
        pytest.param(b"abc", b"abc", id="whole-value"),
        pytest.param(bytearray(b"abc"), b"b", id="bytearray-value"),
        pytest.param(b"abc", bytearray(b"b"), id="bytearray-argument"),
    ],
)
def test_assertion_does_not_contain_fails_for_a_contained_byte_sequence(
    actual: bytes | bytearray, expected: bytes | bytearray
) -> None:
    """
    The check fails if the byte sequence appears as a whole.

    Args:
        actual: A value with the byte sequence.
        expected: The byte sequence that must not appear.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        BytesAssert(actual).does_not_contain(expected)

    assert error_info.value.failure.check == "not to contain"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is expected
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("actual", "expected", "shown"),
    [
        pytest.param(b"a\x00b", 0x00, b"\x00", id="null-byte"),
        pytest.param(b"abc", 0x61, b"a", id="printable-byte"),
    ],
)
def test_assertion_does_not_contain_fails_for_a_contained_single_byte_and_shows_it_as_bytes(
    actual: bytes, expected: int, shown: bytes
) -> None:
    """
    The check fails if the single byte appears, and shows it as bytes, in the same notation as the value.

    Args:
        actual: A value with the byte.
        expected: The byte that must not appear, as an `int`.
        shown: The byte as the failure shows it.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        BytesAssert(actual).does_not_contain(expected)

    assert error_info.value.failure.check == "not to contain the byte"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == shown
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    "expected",
    [
        pytest.param(b"", id="bytes"),
        pytest.param(bytearray(), id="bytearray"),
    ],
)
def test_assertion_does_not_contain_rejects_an_empty_byte_sequence(expected: bytes | bytearray) -> None:
    """
    Every value contains an empty byte sequence, so the check could never pass and is a mistake in the test.

    Args:
        expected: An empty byte sequence.
    """
    with pytest.raises(ValueError, match="byte sequence must not be empty"):
        BytesAssert(b"abc").does_not_contain(expected)


@pytest.mark.parametrize(
    "expected",
    [
        pytest.param(-1, id="negative"),
        pytest.param(256, id="above-255"),
    ],
)
def test_assertion_does_not_contain_rejects_an_int_that_is_not_a_byte(expected: int) -> None:
    """
    A single byte is a number from 0 to 255, so any other number is a mistake in the test.

    Args:
        expected: A number outside the range of a byte.
    """
    with pytest.raises(ValueError, match="byte must be from 0 to 255"):
        BytesAssert(b"abc").does_not_contain(expected)


@pytest.mark.parametrize(
    ("actual", "prefix"),
    [
        pytest.param(b"\x89PNG\r\n\x1a\n\x00\x00", b"\x89PNG\r\n\x1a\n", id="file-signature"),
        pytest.param(b"abc", b"abc", id="whole-value"),
        pytest.param(bytearray(b"abc"), b"a", id="bytearray-value"),
        pytest.param(b"abc", bytearray(b"a"), id="bytearray-prefix"),
    ],
)
def test_assertion_starts_with_passes_for_the_prefix(actual: bytes | bytearray, prefix: bytes | bytearray) -> None:
    """
    The check passes if the value begins with the byte sequence, also if it is the whole value.

    Args:
        actual: A value that starts with the prefix.
        prefix: The byte sequence at the start.
    """
    BytesAssert(actual).starts_with(prefix)


@pytest.mark.parametrize(
    ("actual", "prefix", "found"),
    [
        pytest.param(b"GIF89a\x01\x00", b"\x89PNG\r\n\x1a\n", b"GIF89a\x01\x00", id="other-signature"),
        pytest.param(b"xabc", b"abc", b"xab", id="prefix-in-the-middle"),
        pytest.param(b"ab", b"abc", b"ab", id="value-shorter-than-the-prefix"),
        pytest.param(bytearray(b"xyz"), b"a", b"x", id="bytearray"),
    ],
)
def test_assertion_starts_with_fails_and_shows_the_start_of_the_value(
    actual: bytes | bytearray, prefix: bytes, found: bytes
) -> None:
    """
    The check fails if the value begins otherwise, and shows as many bytes of its start as the prefix has.

    Args:
        actual: A value that does not start with the prefix.
        prefix: The byte sequence that the value should start with.
        found: The start of the value, as long as the prefix or the whole value if it is shorter.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        BytesAssert(actual).starts_with(prefix)

    assert error_info.value.failure.check == "to start with"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is prefix
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    "prefix",
    [
        pytest.param(b"", id="bytes"),
        pytest.param(bytearray(), id="bytearray"),
    ],
)
def test_assertion_starts_with_rejects_an_empty_prefix(prefix: bytes | bytearray) -> None:
    """
    Every value starts with an empty byte sequence, so the check would always pass and is a mistake in the test.

    Args:
        prefix: An empty byte sequence.
    """
    with pytest.raises(ValueError, match="prefix must not be empty"):
        BytesAssert(b"abc").starts_with(prefix)


@pytest.mark.parametrize(
    ("actual", "suffix"),
    [
        pytest.param(b"line\r\n", b"\r\n", id="line-ending"),
        pytest.param(b"abc", b"abc", id="whole-value"),
        pytest.param(bytearray(b"abc"), b"c", id="bytearray-value"),
        pytest.param(b"abc", bytearray(b"c"), id="bytearray-suffix"),
    ],
)
def test_assertion_ends_with_passes_for_the_suffix(actual: bytes | bytearray, suffix: bytes | bytearray) -> None:
    """
    The check passes if the value ends with the byte sequence, also if it is the whole value.

    Args:
        actual: A value that ends with the suffix.
        suffix: The byte sequence at the end.
    """
    BytesAssert(actual).ends_with(suffix)


@pytest.mark.parametrize(
    ("actual", "suffix", "found"),
    [
        pytest.param(b"line\n", b"\r\n", b"e\n", id="other-line-ending"),
        pytest.param(b"abcx", b"abc", b"bcx", id="suffix-in-the-middle"),
        pytest.param(b"bc", b"abc", b"bc", id="value-shorter-than-the-suffix"),
        pytest.param(bytearray(b"xyz"), b"c", b"z", id="bytearray"),
    ],
)
def test_assertion_ends_with_fails_and_shows_the_end_of_the_value(
    actual: bytes | bytearray, suffix: bytes, found: bytes
) -> None:
    """
    The check fails if the value ends otherwise, and shows as many bytes of its end as the suffix has.

    Args:
        actual: A value that does not end with the suffix.
        suffix: The byte sequence that the value should end with.
        found: The end of the value, as long as the suffix or the whole value if it is shorter.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        BytesAssert(actual).ends_with(suffix)

    assert error_info.value.failure.check == "to end with"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is suffix
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    "suffix",
    [
        pytest.param(b"", id="bytes"),
        pytest.param(bytearray(), id="bytearray"),
    ],
)
def test_assertion_ends_with_rejects_an_empty_suffix(suffix: bytes | bytearray) -> None:
    """
    Every value ends with an empty byte sequence, so the check would always pass and is a mistake in the test.

    Args:
        suffix: An empty byte sequence.
    """
    with pytest.raises(ValueError, match="suffix must not be empty"):
        BytesAssert(b"abc").ends_with(suffix)


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(b"", id="empty"),
        pytest.param(b"plain ascii", id="ascii"),
        pytest.param(GREETING_UTF8, id="two-byte-characters"),
        pytest.param("🙂".encode(), id="four-byte-character"),
        pytest.param(bytearray(GREETING_UTF8), id="bytearray"),
    ],
)
def test_assertion_is_valid_utf8_passes_for_valid_utf8(actual: bytes | bytearray) -> None:
    """
    The check passes if the value decodes as UTF-8 without errors, which includes empty bytes and plain ASCII.

    Args:
        actual: Valid UTF-8.
    """
    BytesAssert(actual).is_valid_utf8()


@pytest.mark.parametrize(
    ("actual", "details"),
    [
        pytest.param(
            GREETING_LATIN1,
            {"position": 2, "bytes": b"\xfc", "reason": "invalid start byte"},
            id="latin-1",
        ),
        pytest.param(
            "ä".encode()[:1],
            {"position": 0, "bytes": b"\xc3", "reason": "unexpected end of data"},
            id="cut-off-character",
        ),
        pytest.param(
            bytearray(b"ok\xff"),
            {"position": 2, "bytes": b"\xff", "reason": "invalid start byte"},
            id="bytearray",
        ),
    ],
)
def test_assertion_is_valid_utf8_fails_and_names_the_first_invalid_bytes(
    actual: bytes | bytearray, details: dict[str, object]
) -> None:
    """
    The check fails for bytes that UTF-8 cannot decode, and names their position, the bytes and the reason.

    Args:
        actual: Bytes that are not valid UTF-8.
        details: The position, the invalid bytes and the reason, as the failure shows them.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        BytesAssert(actual).is_valid_utf8()

    assert error_info.value.failure.check == "to be valid UTF-8"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == details


def test_assertion_is_valid_utf8_does_not_chain_the_decoding_error() -> None:
    """The failure does not carry the `UnicodeDecodeError` as context, so the traceback shows only the failed check."""
    with pytest.raises(AssertionFailedError) as error_info:
        BytesAssert(GREETING_LATIN1).is_valid_utf8()

    assert error_info.value.__context__ is None


@pytest.mark.parametrize(
    ("actual", "expected", "encoding"),
    [
        pytest.param(GREETING_UTF8, "Grüße", "utf-8", id="utf-8"),
        pytest.param(GREETING_LATIN1, "Grüße", "latin-1", id="latin-1"),
        pytest.param(b"\xef\xbb\xbf" + GREETING_UTF8, "Grüße", "utf-8-sig", id="byte-order-mark-removed"),
        pytest.param(b"", "", "utf-8", id="empty"),
        pytest.param(bytearray(GREETING_UTF8), "Grüße", "utf-8", id="bytearray"),
    ],
)
def test_assertion_decodes_to_passes_if_the_decoded_text_is_equal(
    actual: bytes | bytearray, expected: str, encoding: str
) -> None:
    """
    The check passes if the value, decoded with the given encoding, equals the text.

    Args:
        actual: Bytes that decode to the text.
        expected: The decoded text.
        encoding: The encoding of the bytes.
    """
    BytesAssert(actual).decodes_to(expected, encoding)


def test_assertion_decodes_to_uses_utf8_by_default() -> None:
    """Without an encoding, the check decodes the value as UTF-8."""
    BytesAssert(GREETING_UTF8).decodes_to("Grüße")


@pytest.mark.parametrize(
    ("actual", "expected", "encoding", "found"),
    [
        pytest.param(GREETING_UTF8, "Grüsse", "utf-8", "Grüße", id="other-text"),
        pytest.param(GREETING_UTF8, "Grüße", "latin-1", "GrÃ¼Ã\x9fe", id="wrong-encoding-without-error"),
        pytest.param(b"\xef\xbb\xbf" + GREETING_UTF8, "Grüße", "utf-8", "\ufeffGrüße", id="byte-order-mark-kept"),
    ],
)
def test_assertion_decodes_to_fails_and_shows_the_decoded_text(
    actual: bytes, expected: str, encoding: str, found: str
) -> None:
    """
    The check fails if the decoded text differs, and shows the decoded text, so that both are compared as text.

    Args:
        actual: Bytes that decode to another text.
        expected: The text that the bytes should decode to.
        encoding: The encoding used to decode.
        found: The text that the bytes decode to.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        BytesAssert(actual).decodes_to(expected, encoding)

    assert error_info.value.failure.check == f"to decode as {encoding} to"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is expected
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("actual", "encoding", "details"),
    [
        pytest.param(
            GREETING_LATIN1, "utf-8", {"position": 2, "bytes": b"\xfc", "reason": "invalid start byte"}, id="utf-8"
        ),
        pytest.param(
            b"\xff\xfe",
            "ascii",
            {"position": 0, "bytes": b"\xff", "reason": "ordinal not in range(128)"},
            id="ascii",
        ),
    ],
)
def test_assertion_decodes_to_fails_and_names_the_bytes_that_cannot_be_decoded(
    actual: bytes, encoding: str, details: dict[str, object]
) -> None:
    """
    The check fails if the encoding cannot decode the value, and names the position, the bytes and the reason.

    Args:
        actual: Bytes that the encoding cannot decode.
        encoding: The encoding used to decode.
        details: The position, the invalid bytes and the reason, as the failure shows them.
    """
    expected = "Grüße"
    with pytest.raises(AssertionFailedError) as error_info:
        BytesAssert(actual).decodes_to(expected, encoding)

    assert error_info.value.failure.check == f"to decode as {encoding} to"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is expected
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == details
    assert error_info.value.__context__ is None


@pytest.mark.parametrize(
    "encoding",
    [
        pytest.param("utf-9", id="unknown"),
        pytest.param("hex", id="not-a-text-encoding"),
    ],
)
def test_assertion_decodes_to_rejects_an_invalid_encoding(encoding: str) -> None:
    """
    An encoding that does not exist or does not decode to text is a mistake in the test.

    Args:
        encoding: The name of an invalid encoding.
    """
    with pytest.raises(ValueError, match="invalid encoding:"):
        BytesAssert(GREETING_UTF8).decodes_to("Grüsse", encoding)


def test_assertion_decodes_to_rejects_an_invalid_encoding_also_for_empty_bytes() -> None:
    """An invalid encoding is rejected even if there are no bytes to decode, which Python would not notice itself."""
    with pytest.raises(ValueError, match="invalid encoding:"):
        BytesAssert(b"").decodes_to("", encoding="utf-9")
