"""Assertions for bytes."""

from stepline.assertions._sized_assert import SizedAssert


class BytesAssert(SizedAssert[bytes | bytearray]):
    """Assertions for `bytes` and `bytearray` values."""

    # TODO: Extend class-docstring with the list of checks and examples
