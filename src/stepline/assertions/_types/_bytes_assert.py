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
