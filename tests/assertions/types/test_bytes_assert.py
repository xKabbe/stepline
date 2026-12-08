"""Tests for the assertions for `bytes` and `bytearray` values."""

from stepline.assertions import BytesAssert, ObjectAssert, SizedAssert


def test_assert_class_is_an_object_assert() -> None:
    """The assertion is an `ObjectAssert`, so all generic checks work on `bytes` and `bytearray` values."""
    assert issubclass(BytesAssert, ObjectAssert)


def test_assert_class_is_a_sized_assert() -> None:
    """The assertion is a `SizedAssert`, so all length checks work on collections."""
    assert issubclass(BytesAssert, SizedAssert)
