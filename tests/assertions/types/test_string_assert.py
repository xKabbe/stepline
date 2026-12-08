"""Tests for the assertions for strings."""

from stepline.assertions import ObjectAssert, SizedAssert, StringAssert


def test_assert_class_is_an_object_assert() -> None:
    """The assertion is an `ObjectAssert`, so all generic checks work on strings."""
    assert issubclass(StringAssert, ObjectAssert)


def test_assert_class_is_a_sized_assert() -> None:
    """The assertion is a `SizedAssert`, so all length checks work on collections."""
    assert issubclass(StringAssert, SizedAssert)
