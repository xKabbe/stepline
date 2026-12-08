"""Tests for the assertions for mappings."""

from stepline.assertions import MappingAssert, ObjectAssert, SizedAssert


def test_assert_class_is_an_object_assert() -> None:
    """The assertion is an `ObjectAssert`, so all generic checks work on mappings."""
    assert issubclass(MappingAssert, ObjectAssert)


def test_assert_class_is_a_sized_assert() -> None:
    """The assertion is a `SizedAssert`, so all length checks work on collections."""
    assert issubclass(MappingAssert, SizedAssert)
