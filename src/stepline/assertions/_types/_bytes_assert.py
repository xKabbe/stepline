"""Assertions for bytes."""

from typing import Self

from stepline.assertions._sized_assert import SizedAssert


class BytesAssert(SizedAssert[bytes | bytearray]):
    """Assertions for `bytes` and `bytearray` values."""

    # TODO: Extend class-docstring with the list of checks and examples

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

        single_byte = False
        if isinstance(expected, int):
            if not 0 <= expected <= 255:
                raise ValueError("byte must be from 0 to 255")

            single_byte = True
            expected = bytes([expected])
        elif len(expected) == 0:
            raise ValueError("byte sequence must not be empty")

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

        single_byte = False
        if isinstance(expected, int):
            if not 0 <= expected <= 255:
                raise ValueError("byte must be from 0 to 255")

            single_byte = True
            expected = bytes([expected])
        elif len(expected) == 0:
            raise ValueError("byte sequence must not be empty")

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
