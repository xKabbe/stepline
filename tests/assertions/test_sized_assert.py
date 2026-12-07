"""Tests for the length checks that strings, bytes, collections and mappings share."""

from collections import deque
from collections.abc import Sized

import pytest

from stepline._core.failure import NotSet
from stepline.assertions import ObjectAssert, SizedAssert
from stepline.errors import AssertionFailedError


class Box:
    """A sized value of your own, whose length is not tied to its truth value."""

    def __init__(self, length: int) -> None:
        """
        Create a box with the given length.

        Args:
            length: The length that `len()` returns.
        """
        self._length = length

    def __len__(self) -> int:
        """
        Return the length given when creating the box.

        Returns:
            The length of the box.
        """
        return self._length

    def __bool__(self) -> bool:
        """
        Return `True` always, so that an empty box is truthy.

        Returns:
            Always `True`.
        """
        return True


def test_assert_class_is_an_object_assert() -> None:
    """The assertion is an `ObjectAssert`, so all generic checks work on sized values."""
    assert issubclass(SizedAssert, ObjectAssert)


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param("", id="str"),
        pytest.param(b"", id="bytes"),
        pytest.param(bytearray(), id="bytearray"),
        pytest.param([], id="list"),
        pytest.param((), id="tuple"),
        pytest.param(set(), id="set"),
        pytest.param({}, id="dict"),
        pytest.param(deque(), id="deque"),
        pytest.param(range(0), id="range"),
        pytest.param(Box(0), id="truthy-value-with-length-zero"),
    ],
)
def test_assertion_is_empty_passes_for_empty_values(actual: Sized) -> None:
    """
    The check passes if `len()` returns zero, whatever the type and the truth value.

    Args:
        actual: A value with a length of zero.
    """
    SizedAssert(actual).is_empty()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(" ", id="whitespace"),
        pytest.param(b"\x00", id="null-byte"),
        pytest.param([None], id="list-with-none"),
        pytest.param({""}, id="set-with-empty-string"),
        pytest.param({"key": None}, id="dict"),
        pytest.param(Box(1), id="value-of-your-own"),
    ],
)
def test_assertion_is_empty_fails_for_values_that_are_not_empty(actual: Sized) -> None:
    """
    The check fails if the value has at least one element, even if the element itself is empty or falsy.

    Args:
        actual: A value with a length greater than zero.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        SizedAssert(actual).is_empty()

    assert error_info.value.failure.check == "to be empty"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(" ", id="whitespace"),
        pytest.param(b"\x00", id="null-byte"),
        pytest.param([None], id="list-with-none"),
        pytest.param({"key": None}, id="dict"),
        pytest.param(Box(1), id="value-of-your-own"),
    ],
)
def test_assertion_is_not_empty_passes_for_values_that_are_not_empty(actual: Sized) -> None:
    """
    The check passes if the value has at least one element, even if the element itself is empty or falsy.

    Args:
        actual: A value with a length greater than zero.
    """
    SizedAssert(actual).is_not_empty()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param("", id="str"),
        pytest.param([], id="list"),
        pytest.param({}, id="dict"),
        pytest.param(Box(0), id="truthy-value-with-length-zero"),
    ],
)
def test_assertion_is_not_empty_fails_for_empty_values(actual: Sized) -> None:
    """
    The check fails if `len()` returns zero, whatever the truth value.

    Args:
        actual: A value with a length of zero.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        SizedAssert(actual).is_not_empty()

    assert error_info.value.failure.check == "not to be empty"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is True


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param("", 0, id="empty"),
        pytest.param("abc", 3, id="str"),
        pytest.param("ä", 1, id="str-counts-characters"),
        pytest.param("ä".encode(), 2, id="bytes-count-bytes"),
        pytest.param([1, 1, 1], 3, id="list-counts-duplicates"),
        pytest.param(set("aaa"), 1, id="set-counts-distinct-elements"),
        pytest.param({"a": 1, "b": 2}, 2, id="dict-counts-keys"),
    ],
)
def test_assertion_has_length_passes_for_the_exact_length(actual: Sized, expected: int) -> None:
    """
    The check passes if `len()` returns exactly the expected length, which counts something different for each type.

    Args:
        actual: A value with the expected length.
        expected: The length of the value.
    """
    SizedAssert(actual).has_length(expected)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param("abc", 2, id="longer"),
        pytest.param("abc", 4, id="shorter"),
        pytest.param([], 1, id="empty"),
        pytest.param("ä", 2, id="character-is-not-two-bytes"),
    ],
)
def test_assertion_has_length_fails_for_another_length(actual: Sized, expected: int) -> None:
    """
    The check fails for any other length, and names the length that the value has.

    Args:
        actual: A value with another length.
        expected: A length that the value does not have.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        SizedAssert(actual).has_length(expected)

    assert error_info.value.failure.check == "to have a length of"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is expected
    assert error_info.value.failure.found == len(actual)
    assert error_info.value.failure.negated is False


def test_assertion_has_length_rejects_a_negative_length() -> None:
    """A negative length is a mistake in the test, not a failed check."""
    with pytest.raises(ValueError, match="length must not be negative"):
        SizedAssert("abc").has_length(-1)


@pytest.mark.parametrize(
    ("actual", "limit"),
    [
        pytest.param("abc", 2, id="longer"),
        pytest.param("a", 0, id="limit-zero"),
    ],
)
def test_assertion_has_length_greater_than_passes_for_longer_values(actual: Sized, limit: int) -> None:
    """
    The check passes if the length is greater than the limit.

    Args:
        actual: A value longer than the limit.
        limit: The length that the value exceeds.
    """
    SizedAssert(actual).has_length_greater_than(limit)


@pytest.mark.parametrize(
    ("actual", "limit"),
    [
        pytest.param("abc", 3, id="equal"),
        pytest.param("abc", 4, id="shorter"),
        pytest.param("", 0, id="empty-with-limit-zero"),
    ],
)
def test_assertion_has_length_greater_than_fails_for_values_that_are_not_longer(actual: Sized, limit: int) -> None:
    """
    The check fails if the length is equal to or less than the limit.

    Args:
        actual: A value that is not longer than the limit.
        limit: The length that the value does not exceed.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        SizedAssert(actual).has_length_greater_than(limit)

    assert error_info.value.failure.check == "to have a length greater than"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is limit
    assert error_info.value.failure.found == len(actual)
    assert error_info.value.failure.negated is False


def test_assertion_has_length_greater_than_rejects_a_negative_limit() -> None:
    """A negative limit is a mistake in the test, not a failed check."""
    with pytest.raises(ValueError, match="limit must not be negative"):
        SizedAssert("abc").has_length_greater_than(-1)


@pytest.mark.parametrize(
    ("actual", "limit"),
    [
        pytest.param("abc", 2, id="longer"),
        pytest.param("abc", 3, id="equal"),
        pytest.param("", 0, id="empty-with-limit-zero"),
    ],
)
def test_assertion_has_length_greater_than_or_equal_to_passes_for_values_that_are_long_enough(
    actual: Sized, limit: int
) -> None:
    """
    The check passes if the length is greater than or equal to the limit.

    Args:
        actual: A value that is at least as long as the limit.
        limit: The length that the value reaches.
    """
    SizedAssert(actual).has_length_greater_than_or_equal_to(limit)


@pytest.mark.parametrize(
    ("actual", "limit"),
    [
        pytest.param("abc", 4, id="shorter"),
        pytest.param("", 1, id="empty"),
    ],
)
def test_assertion_has_length_greater_than_or_equal_to_fails_for_shorter_values(actual: Sized, limit: int) -> None:
    """
    The check fails if the length is less than the limit.

    Args:
        actual: A value shorter than the limit.
        limit: The length that the value does not reach.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        SizedAssert(actual).has_length_greater_than_or_equal_to(limit)

    assert error_info.value.failure.check == "to have a length greater than or equal to"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is limit
    assert error_info.value.failure.found == len(actual)
    assert error_info.value.failure.negated is False


def test_assertion_has_length_greater_than_or_equal_to_rejects_a_negative_limit() -> None:
    """A negative limit is a mistake in the test, not a failed check."""
    with pytest.raises(ValueError, match="limit must not be negative"):
        SizedAssert("abc").has_length_greater_than_or_equal_to(-1)


@pytest.mark.parametrize(
    ("actual", "limit"),
    [
        pytest.param("abc", 4, id="shorter"),
        pytest.param("", 1, id="empty-with-limit-one"),
    ],
)
def test_assertion_has_length_less_than_passes_for_shorter_values(actual: Sized, limit: int) -> None:
    """
    The check passes if the length is less than the limit.

    Args:
        actual: A value shorter than the limit.
        limit: The length that the value stays below.
    """
    SizedAssert(actual).has_length_less_than(limit)


@pytest.mark.parametrize(
    ("actual", "limit"),
    [
        pytest.param("abc", 3, id="equal"),
        pytest.param("abc", 2, id="longer"),
    ],
)
def test_assertion_has_length_less_than_fails_for_values_that_are_not_shorter(actual: Sized, limit: int) -> None:
    """
    The check fails if the length is equal to or greater than the limit.

    Args:
        actual: A value that is not shorter than the limit.
        limit: The length that the value does not stay below.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        SizedAssert(actual).has_length_less_than(limit)

    assert error_info.value.failure.check == "to have a length less than"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is limit
    assert error_info.value.failure.found == len(actual)
    assert error_info.value.failure.negated is False


@pytest.mark.parametrize(
    "limit",
    [
        pytest.param(0, id="zero"),
        pytest.param(-1, id="negative"),
    ],
)
def test_assertion_has_length_less_than_rejects_a_limit_that_is_not_positive(limit: int) -> None:
    """
    A limit of zero or below is a mistake in the test, because no length is less than zero.

    Args:
        limit: A limit that no length can stay below.
    """
    with pytest.raises(ValueError, match="limit must be positive"):
        SizedAssert("abc").has_length_less_than(limit)


@pytest.mark.parametrize(
    ("actual", "limit"),
    [
        pytest.param("abc", 4, id="shorter"),
        pytest.param("abc", 3, id="equal"),
        pytest.param("", 0, id="empty-with-limit-zero"),
    ],
)
def test_assertion_has_length_less_than_or_equal_to_passes_for_values_that_are_short_enough(
    actual: Sized, limit: int
) -> None:
    """
    The check passes if the length is less than or equal to the limit, so a limit of zero passes for empty values.

    Args:
        actual: A value that is at most as long as the limit.
        limit: The length that the value does not exceed.
    """
    SizedAssert(actual).has_length_less_than_or_equal_to(limit)


@pytest.mark.parametrize(
    ("actual", "limit"),
    [
        pytest.param("abc", 2, id="longer"),
        pytest.param("a", 0, id="not-empty-with-limit-zero"),
    ],
)
def test_assertion_has_length_less_than_or_equal_to_fails_for_longer_values(actual: Sized, limit: int) -> None:
    """
    The check fails if the length is greater than the limit.

    Args:
        actual: A value longer than the limit.
        limit: The length that the value exceeds.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        SizedAssert(actual).has_length_less_than_or_equal_to(limit)

    assert error_info.value.failure.check == "to have a length less than or equal to"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is limit
    assert error_info.value.failure.found == len(actual)
    assert error_info.value.failure.negated is False


def test_assertion_has_length_less_than_or_equal_to_rejects_a_negative_limit() -> None:
    """A negative limit is a mistake in the test, not a failed check."""
    with pytest.raises(ValueError, match="limit must not be negative"):
        SizedAssert("abc").has_length_less_than_or_equal_to(-1)
