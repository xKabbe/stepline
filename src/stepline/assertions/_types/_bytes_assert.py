"""Assertions for bytes."""

from typing import Self

from stepline.assertions._sized_assert import SizedAssert


def _needle(expected: bytes | bytearray | int) -> tuple[bytes | bytearray, bool]:
    """
    Return the byte sequence to look for, and whether it was given as a single byte.

    A single byte, given as an `int`, becomes a byte sequence of length one, so that it can be shown as bytes in a
    failure message.

    Args:
        expected: A byte sequence, or a single byte as an `int`.

    Returns:
        The byte sequence, and `True` if it was given as a single byte.

    Raises:
        ValueError: If the byte sequence is empty, or if the `int` is not a byte from 0 to 255.
    """
    if isinstance(expected, int):
        if not 0 <= expected <= 255:
            raise ValueError("byte must be from 0 to 255")
        return bytes([expected]), True

    if len(expected) == 0:
        raise ValueError("byte sequence must not be empty")
    return expected, False


class BytesAssert(SizedAssert[bytes | bytearray]):
    r"""
    Assertions for binary data: `bytes` and `bytearray`, for example payloads, file contents or encoded text.

    `assert_that` returns this class for both types. A `bytes` and a `bytearray` with the same content are equal, so
    the checks treat them alike, as the value and as the argument.

    The bytes checks, grouped by what they look at:

    - Content: `contains`, `does_not_contain`, `starts_with`, `ends_with`
    - Encoding: `is_valid_utf8`, `decodes_to`

    The length checks of `SizedAssert`, such as `is_empty` or `has_length`, count bytes, not characters, and all
    generic checks of `ObjectAssert` are available as well.

    `contains` and `does_not_contain` take a byte sequence or a single byte as an `int` from 0 to 255. Failure messages
    show bytes as `repr`, also a single byte given as an `int`, and name the position and the reason when bytes cannot
    be decoded. Invalid arguments, such as an empty byte sequence or an unknown encoding, raise a `ValueError`, as
    they are a mistake in the test and not a failed check.

    Every check returns the assertion itself, so checks can be chained. A failed check raises `AssertionFailedError`.

    Examples:
        ```python
        assert_that(image.read_bytes(), description="image").starts_with(b"\x89PNG\r\n\x1a\n")
        assert_that(response.content).is_valid_utf8().contains(b"<title>")
        assert_that(legacy_file.read_bytes()).decodes_to("Grüße", encoding="latin-1")
        ```
    """

    def contains(self, expected: bytes | bytearray | int) -> Self:
        """
        Check that the value contains the given byte sequence, or the given single byte, using `in`.

        A byte sequence must appear as a whole, in order. A single byte is given as an `int` from 0 to 255, so
        `contains(0x00)` looks for a null byte. `bytes` and `bytearray` work alike, as the value and as the argument.

        Examples:
            ```python
            assert_that(response.content).contains(b"<title>")
            assert_that(packet.payload).contains(0x00)
            ```

        Args:
            expected: The byte sequence to look for, or a single byte as an `int`.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value does not contain the byte sequence or the byte.
            ValueError: If the byte sequence is empty, because every value contains it, or if the `int` is not a byte
                from 0 to 255.
        """
        __tracebackhide__ = True

        expected, single_byte = _needle(expected=expected)

        if expected not in self._actual:
            self._fail(check="to contain the byte" if single_byte else "to contain", expected=expected)
        return self

    def does_not_contain(self, expected: bytes | bytearray | int) -> Self:
        r"""
        Check that the value does not contain the given byte sequence, or the given single byte, using `in`.

        The rules are the same as for `contains`.

        Examples:
            ```python
            assert_that(file.read_bytes()).does_not_contain(b"\r\n")
            assert_that(header).does_not_contain(0x00)
            ```

        Args:
            expected: The byte sequence that must not appear, or a single byte as an `int`.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value contains the byte sequence or the byte.
            ValueError: If the byte sequence is empty, because every value contains it, or if the `int` is not a byte
                from 0 to 255.
        """
        __tracebackhide__ = True

        expected, single_byte = _needle(expected=expected)

        if expected in self._actual:
            self._fail(
                check="not to contain the byte" if single_byte else "not to contain", expected=expected, negated=True
            )
        return self

    def starts_with(self, prefix: bytes | bytearray) -> Self:
        r"""
        Check that the value starts with the given byte sequence.

        Useful for file signatures, the bytes at the start of a file that tell its format.

        Examples:
            ```python
            assert_that(image.read_bytes()).starts_with(b"\x89PNG\r\n\x1a\n")
            ```

        Args:
            prefix: The byte sequence that the value must start with.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value does not start with the byte sequence.
            ValueError: If the byte sequence is empty, because every value starts with it.
        """
        __tracebackhide__ = True

        if len(prefix) == 0:
            raise ValueError("prefix must not be empty")

        if not self._actual.startswith(prefix):
            self._fail(check="to start with", expected=prefix, found=self._actual[: len(prefix)])
        return self

    def ends_with(self, suffix: bytes | bytearray) -> Self:
        r"""
        Check that the value ends with the given byte sequence.

        Examples:
            ```python
            assert_that(message.encode()).ends_with(b"\r\n")
            ```

        Args:
            suffix: The byte sequence that the value must end with.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value does not end with the byte sequence.
            ValueError: If the byte sequence is empty, because every value ends with it.
        """
        __tracebackhide__ = True

        if len(suffix) == 0:
            raise ValueError("suffix must not be empty")

        if not self._actual.endswith(suffix):
            self._fail(check="to end with", expected=suffix, found=self._actual[-len(suffix) :])
        return self

    def is_valid_utf8(self) -> Self:
        """
        Check that the value is valid UTF-8, so that it can be decoded without errors.

        Empty bytes are valid UTF-8. The failure message names the position of the first invalid byte.

        Examples:
            ```python
            assert_that(response.content).is_valid_utf8()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is not valid UTF-8.
        """
        __tracebackhide__ = True

        try:
            self._actual.decode()
        except UnicodeDecodeError as error:
            details = {"position": error.start, "bytes": error.object[error.start : error.end], "reason": error.reason}
        else:
            return self

        self._fail(check="to be valid UTF-8", details=details)

    def decodes_to(self, expected: str, encoding: str = "utf-8") -> Self:
        """
        Check that the value, decoded with the given encoding, equals the given text.

        Bytes that the encoding cannot decode fail the check, as they are a mistake in the tested code. A byte order
        mark is part of the text unless the encoding removes it, as `"utf-8-sig"` does.

        Examples:
            ```python
            assert_that(response.content).decodes_to('{"status": "ok"}')
            assert_that(legacy_file.read_bytes()).decodes_to("Grüße", encoding="latin-1")
            ```

        Args:
            expected: The text that the decoded value must equal.
            encoding: The name of the encoding, as for `bytes.decode`, e.g. "utf-8" or "latin-1".

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value cannot be decoded or the decoded text differs from the given one.
            ValueError: If the encoding is unknown or not a text encoding.
        """
        __tracebackhide__ = True

        check = f"to decode as {encoding} to"

        try:
            found = self._actual.decode(encoding)
        except LookupError as error:
            raise ValueError(f"invalid encoding: {error}") from error
        except UnicodeDecodeError as error:
            details = {"position": error.start, "bytes": error.object[error.start : error.end], "reason": error.reason}
        else:
            if found != expected:
                self._fail(check=check, expected=expected, found=found)
            return self

        self._fail(check=check, expected=expected, details=details)
