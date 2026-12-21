"""Tests for the assertions for collections."""

from collections import deque
from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass
from typing import assert_type

import pytest

from stepline._core.failure import NotSet
from stepline.assertions import (
    BooleanAssert,
    CollectionAssert,
    MappingAssert,
    NumberAssert,
    ObjectAssert,
    SizedAssert,
    StringAssert,
    check,
    fail_check,
)
from stepline.errors import AssertionFailedError

ITEMS = [7, "apple", ["a", "b"], {"name": "pear"}, True, None]


@dataclass(frozen=True)
class Money:
    """An amount of money, as a type of the tested project."""

    amount: int
    currency: str


class MoneyAssert(ObjectAssert[Money]):
    """Assertions for amounts of money, as a custom assertion class."""

    @check
    def is_expensive(self) -> None:
        """Check that the amount is above 100."""
        if self.actual.amount <= 100:
            fail_check("to be expensive", details={"limit": 100})


PRICES = [Money(150, "EUR"), "20 EUR"]


def is_positive(number: int) -> bool:
    """
    Return whether the number is greater than zero, as a condition with a useful name.

    Args:
        number: The number to check.

    Returns:
        Whether the number is positive.
    """
    return number > 0


def test_assert_class_is_an_object_assert() -> None:
    """The assertion is an `ObjectAssert`, so all generic checks work on collections."""
    assert issubclass(CollectionAssert, ObjectAssert)


def test_assert_class_is_a_sized_assert() -> None:
    """The assertion is a `SizedAssert`, so all length checks work on collections."""
    assert issubclass(CollectionAssert, SizedAssert)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param([1, 2, 3], 2, id="list"),
        pytest.param((1, 2, 3), 2, id="tuple"),
        pytest.param({1, 2, 3}, 2, id="set"),
        pytest.param(deque([1, 2, 3]), 2, id="deque"),
        pytest.param({"a": 1}.keys(), "a", id="dict-keys"),
        pytest.param([None], None, id="none"),
        pytest.param([1], 1.0, id="equal-value-of-another-type"),
        pytest.param([{"id": 1}], {"id": 1}, id="unhashable-element"),
    ],
)
def test_assertion_contains_passes_for_contained_values(actual: Collection[object], expected: object) -> None:
    """
    The check passes if a value equal to the given one is in the collection, also for elements that cannot be hashed.

    Args:
        actual: A collection with the value.
        expected: The value to look for.
    """
    CollectionAssert(actual).contains(expected)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param([1, 2, 3], 4, id="missing"),
        pytest.param([1, 2, 3], "1", id="other-type"),
        pytest.param([], None, id="empty"),
        pytest.param([[1, 2]], 1, id="nested-element"),
    ],
)
def test_assertion_contains_fails_for_values_that_are_not_contained(
    actual: Collection[object], expected: object
) -> None:
    """
    The check fails if no element is equal to the given value, and elements of nested collections do not count.

    Args:
        actual: A collection without the value.
        expected: The value to look for.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(actual).contains(expected)

    assert error_info.value.failure.check == "to contain"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is expected
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param([1, 2, 3], 4, id="missing"),
        pytest.param([1, 2, 3], "1", id="other-type"),
        pytest.param([], None, id="empty"),
    ],
)
def test_assertion_does_not_contain_passes_for_values_that_are_not_contained(
    actual: Collection[object], expected: object
) -> None:
    """
    The check passes if no element is equal to the given value.

    Args:
        actual: A collection without the value.
        expected: The value to look for.
    """
    CollectionAssert(actual).does_not_contain(expected)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param([1, 2, 3], 2, id="contained"),
        pytest.param([1], 1.0, id="equal-value-of-another-type"),
        pytest.param([{"id": 1}], {"id": 1}, id="unhashable-element"),
    ],
)
def test_assertion_does_not_contain_fails_for_contained_values(actual: Collection[object], expected: object) -> None:
    """
    The check fails if an element is equal to the given value.

    Args:
        actual: A collection with the value.
        expected: The value to look for.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(actual).does_not_contain(expected)

    assert error_info.value.failure.check == "not to contain"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is expected
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(["admin", "editor"], ("admin", "editor"), id="same-values"),
        pytest.param(["admin", "editor"], ("editor", "admin"), id="other-order"),
        pytest.param(["admin", "editor", "guest"], ("admin", "editor"), id="more-values"),
        pytest.param(["admin"], ("admin", "admin"), id="duplicates-in-the-expected-values"),
        pytest.param({"admin", "editor"}, ("admin",), id="set"),
    ],
)
def test_assertion_contains_all_of_passes_if_every_value_is_contained(
    actual: Collection[object], expected: tuple[object, ...]
) -> None:
    """
    The check passes if every given value is in the collection, in any order and with other values around.

    Args:
        actual: A collection with all the values.
        expected: The values to look for.
    """
    CollectionAssert(actual).contains_all_of(*expected)


@pytest.mark.parametrize(
    ("actual", "expected", "missing"),
    [
        pytest.param(["editor"], ("admin", "editor"), ["admin"], id="one-missing"),
        pytest.param([], ("admin", "editor"), ["admin", "editor"], id="empty"),
        pytest.param(["editor"], ("admin", "admin"), ["admin"], id="missing-value-given-twice"),
    ],
)
def test_assertion_contains_all_of_fails_and_names_the_missing_values(
    actual: Collection[object], expected: tuple[object, ...], missing: list[object]
) -> None:
    """
    The check fails if a value is missing, and names each missing value once.

    Args:
        actual: A collection without some of the values.
        expected: The values to look for.
        missing: The values that the collection does not contain.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(actual).contains_all_of(*expected)

    assert error_info.value.failure.check == "to contain all of"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == list(expected)
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"missing": missing}


def test_assertion_contains_all_of_rejects_no_values() -> None:
    """Without values, the check would always pass, so it is a mistake in the test."""
    with pytest.raises(ValueError, match="at least one value must be given"):
        CollectionAssert(["admin", "editor"]).contains_all_of()


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(["editor"], ("admin", "editor"), id="one-contained"),
        pytest.param(["admin", "editor"], ("admin", "editor"), id="all-contained"),
    ],
)
def test_assertion_contains_any_of_passes_if_one_value_is_contained(
    actual: Collection[object], expected: tuple[object, ...]
) -> None:
    """
    The check passes if at least one of the given values is in the collection.

    Args:
        actual: A collection with at least one of the values.
        expected: The values to look for.
    """
    CollectionAssert(actual).contains_any_of(*expected)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(["guest"], ("admin", "editor"), id="none-contained"),
        pytest.param([], ("admin",), id="empty"),
    ],
)
def test_assertion_contains_any_of_fails_if_no_value_is_contained(
    actual: Collection[object], expected: tuple[object, ...]
) -> None:
    """
    The check fails if none of the given values is in the collection, which is always the case for an empty one.

    Args:
        actual: A collection without any of the values.
        expected: The values to look for.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(actual).contains_any_of(*expected)

    assert error_info.value.failure.check == "to contain any of"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == list(expected)
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False


def test_assertion_contains_any_of_rejects_no_values() -> None:
    """Without values, the check could never pass, so it is a mistake in the test."""
    with pytest.raises(ValueError, match="at least one value must be given"):
        CollectionAssert(["editor"]).contains_any_of()


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(["admin"], ("guest", "banned"), id="none-contained"),
        pytest.param([], ("guest",), id="empty"),
    ],
)
def test_assertion_contains_none_of_passes_if_no_value_is_contained(
    actual: Collection[object], expected: tuple[object, ...]
) -> None:
    """
    The check passes if none of the given values is in the collection.

    Args:
        actual: A collection without any of the values.
        expected: The values that must not be in it.
    """
    CollectionAssert(actual).contains_none_of(*expected)


@pytest.mark.parametrize(
    ("actual", "expected", "found"),
    [
        pytest.param(["admin", "guest"], ("guest", "banned"), ["guest"], id="one-contained"),
        pytest.param(["guest", "banned"], ("guest", "banned"), ["guest", "banned"], id="all-contained"),
        pytest.param(["guest"], ("guest", "guest"), ["guest"], id="contained-value-given-twice"),
    ],
)
def test_assertion_contains_none_of_fails_and_names_the_contained_values(
    actual: Collection[object], expected: tuple[object, ...], found: list[object]
) -> None:
    """
    The check fails if one of the given values is in the collection, and names each of them once.

    Args:
        actual: A collection with some of the values.
        expected: The values that must not be in it.
        found: The values that the collection contains.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(actual).contains_none_of(*expected)

    assert error_info.value.failure.check == "not to contain any of"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == list(expected)
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {"found": found}


def test_assertion_contains_none_of_rejects_no_values() -> None:
    """Without values, the check would always pass, so it is a mistake in the test."""
    with pytest.raises(ValueError, match="at least one value must be given"):
        CollectionAssert(["admin"]).contains_none_of()


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param([1, 2], (1, 2), id="same-values"),
        pytest.param([2, 1], (1, 2), id="other-order"),
        pytest.param([1, 1, 2], (1, 2), id="duplicates-in-the-collection"),
        pytest.param([1, 2], (1, 1, 2), id="duplicates-in-the-expected-values"),
        pytest.param({1, 2}, (2, 1), id="set"),
        pytest.param([], (), id="empty"),
        pytest.param([{"id": 1}], ({"id": 1},), id="unhashable-elements"),
    ],
)
def test_assertion_contains_only_passes_for_the_same_values_ignoring_order_and_duplicates(
    actual: Collection[object], expected: tuple[object, ...]
) -> None:
    """
    The check passes if the collection has the given values and no others, whatever their order and repetitions.

    Args:
        actual: A collection of the values.
        expected: The values that the collection must consist of.
    """
    CollectionAssert(actual).contains_only(*expected)


@pytest.mark.parametrize(
    ("actual", "expected", "details"),
    [
        pytest.param([1], (1, 2), {"missing": [2]}, id="missing"),
        pytest.param([1, 2, 3], (1, 2), {"unexpected": [3]}, id="unexpected"),
        pytest.param([1, 3, 3], (1, 2), {"missing": [2], "unexpected": [3]}, id="missing-and-unexpected"),
        pytest.param([1], (), {"unexpected": [1]}, id="no-values-for-a-collection-that-is-not-empty"),
    ],
)
def test_assertion_contains_only_fails_and_names_the_missing_and_unexpected_values(
    actual: Collection[object], expected: tuple[object, ...], details: dict[str, list[object]]
) -> None:
    """
    The check fails if a value is missing or the collection has another value, and names each of them once.

    Args:
        actual: A collection that does not consist of the values.
        expected: The values that the collection must consist of.
        details: The missing and the unexpected values, each only if there are any.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(actual).contains_only(*expected)

    assert error_info.value.failure.check == "to contain only"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == list(expected)
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == details


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param([1, 2], (1, 2), id="same-order"),
        pytest.param([2, 1], (1, 2), id="other-order"),
        pytest.param([1, 2, 1], (1, 1, 2), id="same-duplicates"),
        pytest.param({1, 2}, (2, 1), id="set"),
        pytest.param([], (), id="empty"),
        pytest.param([{"id": 1}], ({"id": 1},), id="unhashable-elements"),
    ],
)
def test_assertion_contains_exactly_in_any_order_passes_for_the_same_values_in_any_order(
    actual: Collection[object], expected: tuple[object, ...]
) -> None:
    """
    The check passes if the collection has the given values, each as often as given, in any order.

    Args:
        actual: A collection of the values.
        expected: The values that the collection must consist of.
    """
    CollectionAssert(actual).contains_exactly_in_any_order(*expected)


@pytest.mark.parametrize(
    ("actual", "expected", "details"),
    [
        pytest.param([1, 1, 2], (1, 2), {"unexpected": [1]}, id="value-too-often"),
        pytest.param([1, 2], (1, 1, 2), {"missing": [1]}, id="value-too-rarely"),
        pytest.param([1, 3], (1, 2), {"missing": [2], "unexpected": [3]}, id="other-value"),
        pytest.param([1], (), {"unexpected": [1]}, id="no-values-for-a-collection-that-is-not-empty"),
    ],
)
def test_assertion_contains_exactly_in_any_order_fails_and_names_the_differences(
    actual: Collection[object], expected: tuple[object, ...], details: dict[str, list[object]]
) -> None:
    """
    The check fails if a value is missing, appears too often or too rarely, and names each surplus occurrence.

    Args:
        actual: A collection that does not consist of the values.
        expected: The values that the collection must consist of.
        details: The missing and the unexpected occurrences, each only if there are any.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(actual).contains_exactly_in_any_order(*expected)

    assert error_info.value.failure.check == "to contain exactly in any order"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == list(expected)
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == details


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(["login", "search"], ("login", "search"), id="list"),
        pytest.param(("login", "search"), ("login", "search"), id="tuple"),
        pytest.param(deque(["login", "search"]), ("login", "search"), id="deque"),
        pytest.param([1, 1, 2], (1, 1, 2), id="duplicates"),
        pytest.param([], (), id="empty"),
    ],
)
def test_assertion_contains_exactly_passes_for_the_same_values_in_the_same_order(
    actual: Collection[object], expected: tuple[object, ...]
) -> None:
    """
    The check passes if the collection has exactly the given values, in the given order.

    Args:
        actual: An ordered collection of the values.
        expected: The values that the collection must consist of, in order.
    """
    CollectionAssert(actual).contains_exactly(*expected)


@pytest.mark.parametrize(
    ("actual", "expected", "details"),
    [
        pytest.param([2, 1], (1, 2), {}, id="other-order"),
        pytest.param([1], (1, 2), {"missing": [2]}, id="missing"),
        pytest.param([1, 2, 3], (1, 2), {"unexpected": [3]}, id="unexpected"),
        pytest.param([1, 1, 2], (1, 2), {"unexpected": [1]}, id="value-too-often"),
    ],
)
def test_assertion_contains_exactly_fails_and_names_the_differences(
    actual: Collection[object], expected: tuple[object, ...], details: dict[str, list[object]]
) -> None:
    """
    The check fails for other values or another order, and names the differences if there are any besides the order.

    Args:
        actual: An ordered collection that does not consist of the values in order.
        expected: The values that the collection must consist of, in order.
        details: The missing and the unexpected occurrences, empty if only the order differs.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(actual).contains_exactly(*expected)

    assert error_info.value.failure.check == "to contain exactly"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == list(expected)
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == details


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param({1, 2}, id="set"),
        pytest.param(frozenset({1, 2}), id="frozenset"),
        pytest.param({1: "a", 2: "b"}.keys(), id="dict-keys"),
    ],
)
def test_assertion_contains_exactly_rejects_sets(actual: Collection[object]) -> None:
    """
    A set has no order that a test could rely on, so checking its order is a mistake in the test.

    Args:
        actual: A set or a set-like view.
    """
    with pytest.raises(ValueError, match="collection must not be a set, use contains_exactly_in_any_order for sets"):
        CollectionAssert(actual).contains_exactly()


@pytest.mark.parametrize(
    ("actual", "key"),
    [
        pytest.param([1, 2, 3], None, id="ascending"),
        pytest.param([1, 1, 2], None, id="equal-neighbours"),
        pytest.param([], None, id="empty"),
        pytest.param([1], None, id="one-element"),
        pytest.param(["ccc", "d", "ee"], None, id="strings-alphabetically-not-by-length"),
        pytest.param(["a", "bb", "ccc"], len, id="key"),
        pytest.param(["b", "a", "cc"], len, id="equal-keys-in-any-order"),
    ],
)
def test_assertion_is_sorted_passes_for_ascending_elements(
    actual: list[object], key: Callable[[object], object] | None
) -> None:
    """
    The check passes if each element is less than or equal to the next one, compared by `key` if given.

    Args:
        actual: Elements in ascending order.
        key: A function that returns the value to compare, or `None` to compare the elements.
    """
    CollectionAssert(actual).is_sorted(key=key)


@pytest.mark.parametrize(
    ("actual", "key", "unsorted"),
    [
        pytest.param([1, 3, 2], None, [3, 2], id="pair-in-the-middle"),
        pytest.param([2, 1, 0], None, [2, 1], id="first-of-several-pairs"),
        pytest.param(["bb", "a"], len, ["bb", "a"], id="key-shows-the-elements"),
        pytest.param(["a", "bb", "c"], len, ["bb", "c"], id="sorted-without-key-but-not-by-key"),
    ],
)
def test_assertion_is_sorted_fails_and_names_the_first_unsorted_pair(
    actual: list[object], key: Callable[[object], object] | None, unsorted: list[object]
) -> None:
    """
    The check fails if an element is greater than the next one, and names the first such pair by its elements.

    Args:
        actual: Elements that are not in ascending order.
        key: A function that returns the value to compare, or `None` to compare the elements.
        unsorted: The first two neighboring elements in the wrong order.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(actual).is_sorted(key=key)

    assert error_info.value.failure.check == "to be sorted"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"first unsorted": unsorted}


def test_assertion_is_sorted_passes_on_errors_of_the_comparison() -> None:
    """Elements that cannot be compared are a mistake in the test, so the `TypeError` is not turned into a failure."""
    with pytest.raises(TypeError):
        CollectionAssert([1, "a"]).is_sorted()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param({1, 2}, id="set"),
        pytest.param(frozenset({1, 2}), id="frozenset"),
        pytest.param({1: "a", 2: "b"}.keys(), id="dict-keys"),
    ],
)
def test_assertion_is_sorted_rejects_sets(actual: Collection[object]) -> None:
    """
    A set has no order that a test could rely on, so checking its order is a mistake in the test.

    Args:
        actual: A set or a set-like view.
    """
    with pytest.raises(ValueError, match="collection must not be a set, because a set has no order"):
        CollectionAssert(actual).is_sorted()


@pytest.mark.parametrize(
    ("actual", "key"),
    [
        pytest.param([3, 2, 1], None, id="descending"),
        pytest.param([2, 1, 1], None, id="equal-neighbours"),
        pytest.param([], None, id="empty"),
        pytest.param([1], None, id="one-element"),
        pytest.param(["ccc", "bb", "a"], len, id="key"),
    ],
)
def test_assertion_is_sorted_descending_passes_for_descending_elements(
    actual: list[object], key: Callable[[object], object] | None
) -> None:
    """
    The check passes if each element is greater than or equal to the next one, compared by `key` if given.

    Args:
        actual: Elements in descending order.
        key: A function that returns the value to compare, or `None` to compare the elements.
    """
    CollectionAssert(actual).is_sorted_descending(key=key)


@pytest.mark.parametrize(
    ("actual", "key", "unsorted"),
    [
        pytest.param([3, 1, 2], None, [1, 2], id="pair-in-the-middle"),
        pytest.param([1, 4, 6], None, [1, 4], id="ascending"),
        pytest.param(["a", "bb"], len, ["a", "bb"], id="key-shows-the-elements"),
    ],
)
def test_assertion_is_sorted_descending_fails_and_names_the_first_unsorted_pair(
    actual: list[object], key: Callable[[object], object] | None, unsorted: list[object]
) -> None:
    """
    The check fails if an element is less than the next one, and names the first such pair by its elements.

    Args:
        actual: Elements that are not in descending order.
        key: A function that returns the value to compare, or `None` to compare the elements.
        unsorted: The first two neighboring elements in the wrong order.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(actual).is_sorted_descending(key=key)

    assert error_info.value.failure.check == "to be sorted in descending order"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"first unsorted": unsorted}


def test_assertion_is_sorted_descending_passes_on_errors_of_the_comparison() -> None:
    """Elements that cannot be compared are a mistake in the test, so the `TypeError` is not turned into a failure."""
    with pytest.raises(TypeError):
        CollectionAssert([1, "a"]).is_sorted_descending()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param({1, 2}, id="set"),
        pytest.param(frozenset({1, 2}), id="frozenset"),
        pytest.param({1: "a", 2: "b"}.keys(), id="dict-keys"),
    ],
)
def test_assertion_is_sorted_descending_rejects_sets(actual: Collection[object]) -> None:
    """
    A set has no order that a test could rely on, so checking its order is a mistake in the test.

    Args:
        actual: A set or a set-like view.
    """
    with pytest.raises(ValueError, match="collection must not be a set, because a set has no order"):
        CollectionAssert(actual).is_sorted_descending()


@pytest.mark.parametrize(
    ("actual", "predicate"),
    [
        pytest.param([1, 2, 3], is_positive, id="all"),
        pytest.param([], is_positive, id="empty"),
        pytest.param(["a", "b"], str.strip, id="truthy-results"),
    ],
)
def test_assertion_all_satisfy_passes_if_every_element_satisfies_the_condition(
    actual: list[object], predicate: Callable[[object], object]
) -> None:
    """
    The check passes if the condition returns a truthy result for every element, so an empty collection passes.

    Args:
        actual: Elements that all satisfy the condition.
        predicate: The condition.
    """
    CollectionAssert(actual).all_satisfy(predicate)


@pytest.mark.parametrize(
    ("actual", "predicate", "label", "name", "failing"),
    [
        pytest.param([1, -2, 0], is_positive, None, "is_positive", [-2, 0], id="function-name"),
        pytest.param([1, -2], lambda number: number > 0, None, "the given condition", [-2], id="lambda"),
        pytest.param([1, -2], lambda number: number > 0, "a positive number", "a positive number", [-2], id="label"),
    ],
)
def test_assertion_all_satisfy_fails_and_names_the_condition_and_the_failing_elements(
    actual: list[int], predicate: Callable[[int], object], label: str | None, name: str, failing: list[int]
) -> None:
    """
    The check fails if an element does not satisfy the condition, and names the condition and all such elements.

    Args:
        actual: Elements of which some do not satisfy the condition.
        predicate: The condition.
        label: The name given for the condition, or `None`.
        name: The name of the condition in the failure message.
        failing: The elements that do not satisfy the condition.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(actual).all_satisfy(predicate, label=label)

    assert error_info.value.failure.check == f"to have only elements that satisfy {name}"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"failing": failing}


def test_assertion_all_satisfy_passes_on_errors_of_the_condition() -> None:
    """An error raised by the condition is a mistake in the test, so it is passed on and not turned into a failure."""
    with pytest.raises(TypeError):
        CollectionAssert(["a"]).all_satisfy(is_positive)  # ty: ignore[invalid-argument-type]


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param([-1, 2], id="one"),
        pytest.param([1, 2], id="all"),
    ],
)
def test_assertion_any_satisfy_passes_if_one_element_satisfies_the_condition(actual: list[int]) -> None:
    """
    The check passes if the condition returns a truthy result for at least one element.

    Args:
        actual: Elements of which at least one satisfies the condition.
    """
    CollectionAssert(actual).any_satisfy(lambda number: number > 0)


@pytest.mark.parametrize(
    ("actual", "predicate", "label", "name"),
    [
        pytest.param([-1, 0], is_positive, None, "is_positive", id="function-name"),
        pytest.param([], is_positive, None, "is_positive", id="empty"),
        pytest.param([-1], lambda number: number > 0, None, "the given condition", id="lambda"),
        pytest.param([-1], lambda number: number > 0, "a positive number", "a positive number", id="label"),
    ],
)
def test_assertion_any_satisfy_fails_if_no_element_satisfies_the_condition(
    actual: list[int], predicate: Callable[[int], object], label: str | None, name: str
) -> None:
    """
    The check fails if no element satisfies the condition, which is always the case for an empty collection.

    Args:
        actual: Elements of which none satisfies the condition.
        predicate: The condition.
        label: The name given for the condition, or `None`.
        name: The name of the condition in the failure message.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(actual).any_satisfy(predicate, label=label)

    assert error_info.value.failure.check == f"to have an element that satisfies {name}"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


def test_assertion_any_satisfy_passes_on_errors_of_the_condition() -> None:
    """An error raised by the condition is a mistake in the test, so it is passed on and not turned into a failure."""
    with pytest.raises(TypeError):
        CollectionAssert(["a"]).any_satisfy(is_positive)  # ty: ignore[invalid-argument-type]


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param([-1, 0], id="none"),
        pytest.param([], id="empty"),
    ],
)
def test_assertion_none_satisfy_passes_if_no_element_satisfies_the_condition(actual: list[int]) -> None:
    """
    The check passes if the condition returns a falsy result for every element, so an empty collection passes.

    Args:
        actual: Elements of which none satisfies the condition.
    """
    CollectionAssert(actual).none_satisfy(lambda number: number > 0)


@pytest.mark.parametrize(
    ("actual", "predicate", "label", "name", "matching"),
    [
        pytest.param([1, -2, 3], is_positive, None, "is_positive", [1, 3], id="function-name"),
        pytest.param([1], lambda number: number > 0, None, "the given condition", [1], id="lambda"),
        pytest.param([1], lambda number: number > 0, "a positive number", "a positive number", [1], id="label"),
    ],
)
def test_assertion_none_satisfy_fails_and_names_the_condition_and_the_matching_elements(
    actual: list[int], predicate: Callable[[int], object], label: str | None, name: str, matching: list[int]
) -> None:
    """
    The check fails if an element satisfies the condition, and names the condition and all such elements.

    Args:
        actual: Elements of which some satisfy the condition.
        predicate: The condition.
        label: The name given for the condition, or `None`.
        name: The name of the condition in the failure message.
        matching: The elements that satisfy the condition.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(actual).none_satisfy(predicate, label=label)

    assert error_info.value.failure.check == f"not to have an element that satisfies {name}"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {"matching": matching}


def test_assertion_none_satisfy_passes_on_errors_of_the_condition() -> None:
    """An error raised by the condition is a mistake in the test, so it is passed on and not turned into a failure."""
    with pytest.raises(TypeError):
        CollectionAssert(["a"]).none_satisfy(is_positive)  # ty: ignore[invalid-argument-type]


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param([1, 2, 3], id="list"),
        pytest.param([], id="empty"),
        pytest.param({1, 2}, id="set"),
        pytest.param([1, "1"], id="equal-text-of-another-type"),
        pytest.param([{"id": 1}, {"id": 2}], id="unhashable-elements"),
    ],
)
def test_assertion_has_no_duplicates_passes_if_every_element_is_unique(actual: Collection[object]) -> None:
    """
    The check passes if no element is equal to another one, also for elements that cannot be hashed.

    Args:
        actual: A collection of distinct elements.
    """
    CollectionAssert(actual).has_no_duplicates()


@pytest.mark.parametrize(
    ("actual", "duplicates"),
    [
        pytest.param([1, 2, 1], [1], id="one-duplicate"),
        pytest.param([1, 1, 1], [1], id="value-three-times"),
        pytest.param([2, 1, 1, 2], [1, 2], id="order-of-repetition"),
        pytest.param([1, 1.0], [1.0], id="equal-value-of-another-type"),
        pytest.param([{"id": 1}, {"id": 1}], [{"id": 1}], id="unhashable-elements"),
    ],
)
def test_assertion_has_no_duplicates_fails_and_names_each_duplicated_value_once(
    actual: Collection[object], duplicates: list[object]
) -> None:
    """
    The check fails if an element is equal to another one, and names each such value once, in the order it repeats.

    Args:
        actual: A collection with repeated elements.
        duplicates: The repeated values.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(actual).has_no_duplicates()

    assert error_info.value.failure.check == "not to have duplicates"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {"duplicates": duplicates}


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param([1, 2], [1, 2, 3], id="smaller"),
        pytest.param([1, 2], [2, 1], id="same-elements"),
        pytest.param([1, 1], [1, 2], id="duplicates"),
        pytest.param([], [1], id="empty"),
        pytest.param([], [], id="both-empty"),
        pytest.param(["a"], {"a": 1}, id="mapping-keys"),
        pytest.param([{"id": 1}], [{"id": 1}, {"id": 2}], id="unhashable-elements"),
    ],
)
def test_assertion_is_subset_of_passes_if_every_element_is_in_the_other_collection(
    actual: Collection[object], other: Collection[object]
) -> None:
    """
    The check passes if every element is in the other collection, whatever the order and repetitions.

    Args:
        actual: A collection whose elements are all in the other one.
        other: The collection that contains every element.
    """
    CollectionAssert(actual).is_subset_of(other)


@pytest.mark.parametrize(
    ("actual", "other", "unexpected"),
    [
        pytest.param([1, 3], [1, 2], [3], id="one-unexpected"),
        pytest.param([3, 3], [1, 2], [3], id="unexpected-element-twice"),
        pytest.param([1], [], [1], id="other-empty"),
    ],
)
def test_assertion_is_subset_of_fails_and_names_the_unexpected_elements(
    actual: Collection[object], other: Collection[object], unexpected: list[object]
) -> None:
    """
    The check fails if an element is not in the other collection, and names each such element once.

    Args:
        actual: A collection with elements that are not in the other one.
        other: The collection that does not contain every element.
        unexpected: The elements that the other collection does not contain.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(actual).is_subset_of(other)

    assert error_info.value.failure.check == "to be a subset of"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == other
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"unexpected": unexpected}


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param([1, 2, 3], [1, 2], id="larger"),
        pytest.param([2, 1], [1, 2], id="same-elements"),
        pytest.param([1, 2], [1, 1], id="duplicates"),
        pytest.param([1], [], id="other-empty"),
        pytest.param([], [], id="both-empty"),
    ],
)
def test_assertion_is_superset_of_passes_if_every_element_of_the_other_collection_is_contained(
    actual: Collection[object], other: Collection[object]
) -> None:
    """
    The check passes if every element of the other collection is in the collection, whatever the order and repetitions.

    Args:
        actual: A collection that contains every element of the other one.
        other: The collection whose elements must all be contained.
    """
    CollectionAssert(actual).is_superset_of(other)


@pytest.mark.parametrize(
    ("actual", "other", "missing"),
    [
        pytest.param([4, 3], [4, 3, 1], [1], id="one-missing"),
        pytest.param([1], [2, 2], [2], id="missing-element-twice"),
        pytest.param([], [1], [1], id="empty"),
    ],
)
def test_assertion_is_superset_of_fails_and_names_the_missing_elements(
    actual: Collection[object], other: Collection[object], missing: list[object]
) -> None:
    """
    The check fails if an element of the other collection is missing, and names each such element once.

    Args:
        actual: A collection without some elements of the other one.
        other: The collection whose elements must all be contained.
        missing: The elements of the other collection that are missing.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(actual).is_superset_of(other)

    assert error_info.value.failure.check == "to be a superset of"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == other
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"missing": missing}


@pytest.mark.parametrize(
    ("index", "assertion_class"),
    [
        pytest.param(0, NumberAssert, id="number"),
        pytest.param(1, StringAssert, id="string"),
        pytest.param(2, CollectionAssert, id="list"),
        pytest.param(3, MappingAssert, id="mapping"),
        pytest.param(4, BooleanAssert, id="boolean"),
        pytest.param(5, ObjectAssert, id="none"),
    ],
)
def test_conversion_element_at_returns_the_assertion_for_the_type_of_the_element(
    index: int, assertion_class: type[ObjectAssert[object]]
) -> None:
    """
    The conversion returns the assertion class that `assert_that` would choose for the element, also with `object`.

    Args:
        index: An index of the list.
        assertion_class: The assertion class for the type of its element.
    """
    assertion = CollectionAssert(ITEMS).element_at(index, object)

    assert type(assertion) is assertion_class


@pytest.mark.parametrize(
    ("actual", "index", "element"),
    [
        pytest.param(["a", "b", "c"], 0, "a", id="first"),
        pytest.param(["a", "b", "c"], 2, "c", id="last"),
        pytest.param(["a", "b", "c"], -1, "c", id="last-from-the-end"),
        pytest.param(["a", "b", "c"], -3, "a", id="first-from-the-end"),
        pytest.param(("a", "b"), 1, "b", id="tuple"),
        pytest.param(deque(["a", "b"]), 1, "b", id="deque"),
        pytest.param(range(10, 13), 1, 11, id="range"),
    ],
)
def test_conversion_element_at_picks_the_element_at_the_index(
    actual: Collection[object], index: int, element: object
) -> None:
    """
    The conversion picks the element at the index of any sequence, counted from zero or from the end if negative.

    Args:
        actual: A sequence.
        index: An index inside it.
        element: The element at that index.
    """
    CollectionAssert(actual).element_at(index, object).is_equal_to(element)


def test_conversion_element_at_runs_the_following_checks_on_the_element() -> None:
    """After the conversion, the chain checks the element and offers the checks of its type."""
    CollectionAssert(ITEMS).element_at(2, list).has_length(2).contains("a")


@pytest.mark.parametrize(
    ("description", "index", "path"),
    [
        pytest.param("items", 0, "items[0]", id="with-description"),
        pytest.param(None, 0, "[0]", id="without-description"),
        pytest.param("items", -1, "items[-1]", id="negative-index"),
    ],
)
def test_conversion_element_at_describes_the_element_by_its_path(
    description: str | None, index: int, path: str
) -> None:
    """
    A failed check on the element names it by its path, with the index as given, also a negative one.

    Args:
        description: The description of the collection, or `None`.
        index: The index of the element.
        path: The description of the element.
    """
    actual = ["apple", "pear"]

    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(actual, description=description).element_at(index, object).is_none()

    assert error_info.value.failure.actual is actual[index]
    assert error_info.value.failure.description == path


def test_conversion_element_at_builds_the_path_after_value_at() -> None:
    """After `value_at`, the path of the element continues the path of the value."""
    response = {"items": ["apple", "pear"]}

    with pytest.raises(AssertionFailedError) as error_info:
        MappingAssert(response, description="response").value_at("items", list).element_at(0, str).is_equal_to("kiwi")

    assert error_info.value.failure.actual == "apple"
    assert error_info.value.failure.description == "response['items'][0]"


@pytest.mark.parametrize(
    ("actual", "index", "length"),
    [
        pytest.param(["apple", "pear"], 2, 2, id="right-after-the-end"),
        pytest.param(["apple", "pear"], 5, 2, id="far-after-the-end"),
        pytest.param(["apple", "pear"], -3, 2, id="before-the-start"),
        pytest.param([], 0, 0, id="empty"),
    ],
)
def test_conversion_element_at_fails_for_an_index_outside_and_names_the_length(
    actual: list[str], index: int, length: int
) -> None:
    """
    An index outside the sequence fails, also a negative one, and names the length instead of repeating the elements.

    Args:
        actual: The checked sequence.
        index: An index outside it.
        length: The length of the sequence.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(actual, description="items").element_at(index, object)

    assert error_info.value.failure.check == f"to have an element at index {index}"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"length": length}
    assert error_info.value.failure.description == "items"


@pytest.mark.parametrize(
    ("index", "expected_type", "assertion_class"),
    [
        pytest.param(0, int, NumberAssert, id="number"),
        pytest.param(1, str, StringAssert, id="string"),
        pytest.param(2, list, CollectionAssert, id="list"),
        pytest.param(3, dict, MappingAssert, id="dict"),
        pytest.param(3, Mapping, MappingAssert, id="abstract-type"),
        pytest.param(4, int, BooleanAssert, id="subclass-gets-its-own-assertion"),
    ],
)
def test_conversion_element_at_passes_for_an_element_of_the_expected_type(
    index: int, expected_type: type[object], assertion_class: type[ObjectAssert[object]]
) -> None:
    """
    An element of the expected type or a subclass passes, and the assertion still follows the element.

    Args:
        index: An index of the list.
        expected_type: The type of its element, or a base class of it.
        assertion_class: The assertion class for the type of the element itself.
    """
    assertion = CollectionAssert(ITEMS).element_at(index, expected_type)

    assert type(assertion) is assertion_class


@pytest.mark.parametrize(
    ("index", "expected_type", "found"),
    [
        pytest.param(0, str, int, id="number-instead-of-string"),
        pytest.param(2, dict, list, id="list-instead-of-mapping"),
        pytest.param(5, str, type(None), id="none"),
    ],
)
def test_conversion_element_at_fails_for_an_element_of_another_type(
    index: int, expected_type: type[object], found: type[object]
) -> None:
    """
    An element of another type fails as with `is_instance_of`, named by its path.

    Args:
        index: An index of the list.
        expected_type: A type that the element does not have.
        found: The type of the element.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(ITEMS, description="items").element_at(index, expected_type)

    assert error_info.value.failure.check == "to be an instance of"
    assert error_info.value.failure.actual is ITEMS[index]
    assert error_info.value.failure.expected is expected_type
    assert error_info.value.failure.found is found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.description == f"items[{index}]"


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param({"apple", "pear"}, id="set"),
        pytest.param(frozenset({"apple"}), id="frozenset"),
        pytest.param({"apple": 1}.keys(), id="dict-keys"),
    ],
)
def test_conversion_element_at_rejects_a_collection_without_indexes(actual: Collection[str]) -> None:
    """
    Only a sequence has indexes, so a set or another collection without them is a mistake in the test.

    Args:
        actual: A collection that is not a sequence.
    """
    with pytest.raises(ValueError, match="collection must be a sequence, because only a sequence has indexes"):
        CollectionAssert(actual).element_at(0, object)


def test_conversion_element_at_returns_the_class_given_with_using() -> None:
    """With `using=`, the element gets the given class with the element, and the type checker knows the class."""
    assertion = CollectionAssert(PRICES).element_at(0, using=MoneyAssert)

    assert_type(assertion, MoneyAssert)
    assert type(assertion) is MoneyAssert
    assert assertion.actual is PRICES[0]
    assertion.is_expensive()


def test_conversion_element_at_with_using_describes_the_element_by_its_path() -> None:
    """A failed custom check on the element names it by its path."""
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert([Money(50, "EUR")], description="prices").element_at(-1, using=MoneyAssert).is_expensive()

    assert error_info.value.failure.check == "to be expensive"
    assert error_info.value.failure.description == "prices[-1]"


def test_conversion_element_at_with_using_fails_for_an_element_of_another_type() -> None:
    """An element of another type than the class is bound to fails as with `is_instance_of`, named by its path."""
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(PRICES, description="prices").element_at(1, using=MoneyAssert)

    assert error_info.value.failure.check == "to be an instance of"
    assert error_info.value.failure.actual == "20 EUR"
    assert error_info.value.failure.expected is Money
    assert error_info.value.failure.found is str
    assert error_info.value.failure.description == "prices[1]"


def test_conversion_element_at_with_using_fails_for_an_index_outside() -> None:
    """An index outside the sequence fails before the class is created, as without `using=`."""
    with pytest.raises(AssertionFailedError) as error_info:
        CollectionAssert(PRICES).element_at(5, using=MoneyAssert)

    assert error_info.value.failure.check == "to have an element at index 5"


def test_conversion_element_at_with_using_rejects_what_is_not_an_assertion_class() -> None:
    """`using=` raises a `TypeError` for a class that does not inherit `ObjectAssert`."""
    with pytest.raises(TypeError, match="using must be a subclass of ObjectAssert"):
        CollectionAssert(PRICES).element_at(0, using=Money)  # ty: ignore[invalid-argument-type]
