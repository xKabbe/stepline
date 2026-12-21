"""Assertions for collections."""

import contextlib
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence, Set
from datetime import date
from decimal import Decimal
from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from typing import TYPE_CHECKING, Any, Self, overload

from stepline.assertions._object_assert import ObjectAssert, _assertion_with, _class_of_expected_type, _conversion
from stepline.assertions._sized_assert import SizedAssert

if TYPE_CHECKING:
    from stepline.assertions._types._boolean_assert import BooleanAssert
    from stepline.assertions._types._bytes_assert import BytesAssert
    from stepline.assertions._types._date_assert import DateAssert
    from stepline.assertions._types._exception_assert import ExceptionAssert
    from stepline.assertions._types._mapping_assert import MappingAssert
    from stepline.assertions._types._number_assert import NumberAssert
    from stepline.assertions._types._path_assert import PathAssert
    from stepline.assertions._types._string_assert import StringAssert

_NO_VALUES = "at least one value must be given"


def _without(items: Iterable[object], removed: Iterable[object]) -> list[object]:
    """
    Return the items without the removed values, one occurrence for each removed value, compared with `==`.

    Args:
        items: The values to remove from.
        removed: The values to remove, each one once.

    Returns:
        The items that are left, in their original order.
    """
    remaining = list(items)
    for value in removed:
        with contextlib.suppress(ValueError):
            remaining.remove(value)
    return remaining


def _unique(items: Iterable[object]) -> list[object]:
    """
    Return the items without repetitions, compared with `==`, so that they do not need to be hashable.

    Args:
        items: The values to remove repetitions from.

    Returns:
        Each value once, in the order of its first occurrence.
    """
    unique: list[object] = []
    for item in items:
        if item not in unique:
            unique.append(item)
    return unique


def _not_in(items: Iterable[object], other: Collection[object]) -> list[object]:
    """
    Return the items that are not in the other collection, each once, compared with `in`.

    Args:
        items: The values to look for.
        other: The collection to look in.

    Returns:
        The values that the other collection does not contain, in their original order.
    """
    return _unique(item for item in items if item not in other)


def _non_empty(details: Mapping[str, list[object]]) -> dict[str, list[object]]:
    """
    Return the details without the empty ones, so that a failure message shows only what went wrong.

    Args:
        details: Lists of values, by label.

    Returns:
        The details whose list is not empty, in the given order.
    """
    return {label: values for label, values in details.items() if values}


class CollectionAssert[E](SizedAssert[Collection[E]]):
    """
    Assertions for collections: lists, tuples, sets, deques and other collections, but not strings, bytes or mappings.

    `assert_that` returns this class for every `Collection` that has no assertion class of its own. Strings, bytes and
    mappings are collections in Python as well, but get a `StringAssert`, a `BytesAssert` or a `MappingAssert`.

    The collection checks, grouped by what they look at:

    - Membership: `contains`, `does_not_contain`, `contains_all_of`, `contains_any_of`, `contains_none_of`
    - Exact content: `contains_only`, `contains_exactly_in_any_order`, `contains_exactly`
    - Order: `is_sorted`, `is_sorted_descending`
    - Elements: `all_satisfy`, `any_satisfy`, `none_satisfy`, `has_no_duplicates`
    - Subsets: `is_subset_of`, `is_superset_of`
    - Conversion: `element_at`, which returns the assertions for the element at an index

    The length checks of `SizedAssert`, such as `is_empty` or `has_length`, and all generic checks of `ObjectAssert`
    are available as well.

    Elements are compared with `==`, so they do not need to be hashable, and lists of dictionaries work like lists of
    numbers. The exact-content checks differ in what they count: `contains_only` ignores duplicates and order,
    `contains_exactly_in_any_order` counts duplicates but ignores order, and `contains_exactly` counts both. Checks
    that rely on the order reject sets with a `ValueError`, because the order of a set cannot be relied on, and
    `element_at` rejects every collection that is not a sequence. Failure messages name the elements that caused the
    failure, such as the missing or the unexpected ones.

    Every check returns the assertion itself, so checks can be chained. A failed check raises `AssertionFailedError`.

    Examples:
        ```python
        assert_that(user.roles, description="roles").contains("admin").does_not_contain("guest")
        assert_that(steps.names).contains_exactly("login", "search", "checkout")
        assert_that(order.prices).all_satisfy(lambda price: price > 0, label="a positive price")
        assert_that(response.json()["items"]).element_at(0, dict).contains_entry("name", "apple")
        ```
    """

    def contains(self, expected: object) -> Self:
        """
        Check that the collection contains the given value, using `in`.

        Examples:
            ```python
            assert_that(user.roles).contains("admin")
            ```

        Args:
            expected: The value that must be an element of the collection.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the collection does not contain the value.
        """
        __tracebackhide__ = True

        if expected not in self._actual:
            self._fail(check="to contain", expected=expected)
        return self

    def does_not_contain(self, expected: object) -> Self:
        """
        Check that the collection does not contain the given value, using `in`.

        Examples:
            ```python
            assert_that(user.roles).does_not_contain("guest")
            ```

        Args:
            expected: The value that must not be an element of the collection.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the collection contains the value.
        """
        __tracebackhide__ = True

        if expected in self._actual:
            self._fail(check="not to contain", expected=expected, negated=True)
        return self

    def contains_all_of(self, *expected: object) -> Self:
        """
        Check that the collection contains every one of the given values, in any order.

        The collection may contain other values as well. The failure message names the values that are missing.

        Examples:
            ```python
            assert_that(user.roles).contains_all_of("admin", "editor")
            ```

        Args:
            expected: The values that must all be elements of the collection.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If one of the values is missing.
            ValueError: If no values are given.
        """
        __tracebackhide__ = True

        if not expected:
            raise ValueError(_NO_VALUES)

        missing = _not_in(expected, self._actual)

        if missing:
            self._fail(check="to contain all of", expected=list(expected), details={"missing": missing})
        return self

    def contains_any_of(self, *expected: object) -> Self:
        """
        Check that the collection contains at least one of the given values.

        Examples:
            ```python
            assert_that(user.roles).contains_any_of("admin", "owner")
            ```

        Args:
            expected: The values of which at least one must be an element of the collection.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If none of the values is in the collection.
            ValueError: If no values are given.
        """
        __tracebackhide__ = True

        if not expected:
            raise ValueError(_NO_VALUES)

        if not any(value in self._actual for value in expected):
            self._fail(check="to contain any of", expected=list(expected))
        return self

    def contains_none_of(self, *expected: object) -> Self:
        """
        Check that the collection contains none of the given values.

        The failure message names the values that are in the collection.

        Examples:
            ```python
            assert_that(user.roles).contains_none_of("guest", "banned")
            ```

        Args:
            expected: The values that must not be elements of the collection.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If one of the values is in the collection.
            ValueError: If no values are given.
        """
        __tracebackhide__ = True

        if not expected:
            raise ValueError(_NO_VALUES)

        found = _unique(value for value in expected if value in self._actual)

        if found:
            self._fail(check="not to contain any of", expected=list(expected), negated=True, details={"found": found})
        return self

    def contains_only(self, *expected: object) -> Self:
        """
        Check that the collection contains all the given values and no others, in any order.

        Duplicates do not matter: `[1, 1, 2]` passes `contains_only(1, 2)`, and so does `[1, 2]` with
        `contains_only(1, 1, 2)`. Use `contains_exactly_in_any_order` to count them. Without any values, the check
        passes only for an empty collection. The failure message names the values that are missing and the ones that
        are unexpected.

        Examples:
            ```python
            assert_that(user.roles).contains_only("admin", "editor")
            ```

        Args:
            expected: The values that the collection must consist of.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If a value is missing or the collection contains other values.
        """
        __tracebackhide__ = True

        missing = _not_in(expected, self._actual)
        unexpected = _not_in(self._actual, expected)

        if missing or unexpected:
            self._fail(
                check="to contain only",
                expected=list(expected),
                details=_non_empty({"missing": missing, "unexpected": unexpected}),
            )
        return self

    def contains_exactly_in_any_order(self, *expected: object) -> Self:
        """
        Check that the collection contains exactly the given values, in any order.

        Duplicates count: `[1, 1, 2]` does not pass `contains_exactly_in_any_order(1, 2)`, use `contains_only` to ignore
        them. Without any values, the check passes only for an empty collection. The failure message names the values
        that are missing and the ones that are unexpected.

        Examples:
            ```python
            assert_that(cart.items).contains_exactly_in_any_order("apple", "apple", "pear")
            assert_that(set_of_ids).contains_exactly_in_any_order(1, 2, 3)
            ```

        Args:
            expected: The values that the collection must consist of, each as often as given.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If a value is missing, appears more or less often than given, or the collection
                contains other values.
        """
        __tracebackhide__ = True

        missing = _without(items=expected, removed=self._actual)
        unexpected = _without(items=self._actual, removed=expected)

        if missing or unexpected:
            self._fail(
                check="to contain exactly in any order",
                expected=list(expected),
                details=_non_empty({"missing": missing, "unexpected": unexpected}),
            )
        return self

    def contains_exactly(self, *expected: object) -> Self:
        """
        Check that the collection contains exactly the given values, in the given order.

        Duplicates count, as for `contains_exactly_in_any_order`. Sets have no order that a test could rely on, so they
        are rejected. Use `contains_exactly_in_any_order` for them.

        Examples:
            ```python
            assert_that(steps.names).contains_exactly("login", "search", "checkout")
            ```

        Args:
            expected: The values that the collection must consist of, in order.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the collection has other values or the values are in another order.
            ValueError: If the collection is a set.
        """
        __tracebackhide__ = True

        if isinstance(self._actual, Set):
            raise ValueError("collection must not be a set, use contains_exactly_in_any_order for sets")

        if list(self._actual) != list(expected):
            missing = _without(expected, self._actual)
            unexpected = _without(self._actual, expected)

            self._fail(
                check="to contain exactly",
                expected=list(expected),
                details=_non_empty({"missing": missing, "unexpected": unexpected}),
            )
        return self

    def is_sorted(self, *, key: Callable[[E], Any] | None = None) -> Self:
        """
        Check that the elements are in ascending order, each one less than or equal to the next.

        Equal neighbors are allowed, and empty collections and collections with one element are sorted. With `key`,
        the elements are compared by its result, as with `sorted(key=...)`. If two elements cannot be compared, the
        `TypeError` is passed on, because it is a mistake in the test.

        Examples:
            ```python
            assert_that(invoice.dates).is_sorted()
            assert_that(users).is_sorted(key=lambda user: user.name)
            ```

        Args:
            key: A function that returns the value to compare for each element.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If an element is greater than the one after it.
            ValueError: If the collection is a set.
        """
        __tracebackhide__ = True

        if isinstance(self._actual, Set):
            raise ValueError("collection must not be a set, because a set has no order")

        elements = list(self._actual)
        values: list[Any] = elements if key is None else [key(element) for element in elements]

        for i, (previous, current) in enumerate(pairwise(values)):
            if previous > current:
                self._fail(check="to be sorted", details={"first unsorted": [elements[i], elements[i + 1]]})
        return self

    def is_sorted_descending(self, *, key: Callable[[E], Any] | None = None) -> Self:
        """
        Check that the elements are in descending order, each one greater than or equal to the next.

        The rules are the same as for `is_sorted`, in the other direction.

        Examples:
            ```python
            assert_that(leaderboard.scores).is_sorted_descending()
            assert_that(posts).is_sorted_descending(key=lambda post: post.created_at)
            ```

        Args:
            key: A function that returns the value to compare for each element.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If an element is less than the one after it.
            ValueError: If the collection is a set.
        """
        __tracebackhide__ = True

        if isinstance(self._actual, Set):
            raise ValueError("collection must not be a set, because a set has no order")

        elements = list(self._actual)
        values: list[Any] = elements if key is None else [key(element) for element in elements]

        for i, (previous, current) in enumerate(pairwise(values)):
            if previous < current:
                self._fail(
                    check="to be sorted in descending order", details={"first unsorted": [elements[i], elements[i + 1]]}
                )
        return self

    def all_satisfy(self, predicate: Callable[[E], object], *, label: str | None = None) -> Self:
        """
        Check that every element satisfies a condition of your own.

        The condition works as for `satisfies`: truthy results pass, errors of `predicate` are passed on, and `label`
        names the condition. An empty collection passes, because no element fails. The failure message names the
        elements that do not satisfy the condition.

        Examples:
            ```python
            assert_that(order.prices).all_satisfy(lambda price: price > 0, label="a positive price")
            ```

        Args:
            predicate: The condition, called with each element. Its result decides whether the element passes.
            label: A name for the condition, shown in the failure message, e.g. "a positive price".

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If an element does not satisfy the condition.
        """
        __tracebackhide__ = True

        failing = [element for element in self._actual if not predicate(element)]

        if failing:
            self._fail(
                check=f"to have only elements that satisfy {self._condition_name(predicate=predicate, label=label)}",
                details={"failing": failing},
            )
        return self

    def any_satisfy(self, predicate: Callable[[E], object], *, label: str | None = None) -> Self:
        """
        Check that at least one element satisfies a condition of your own.

        The condition works as for `satisfies`. An empty collection fails, because no element satisfies the condition.

        Examples:
            ```python
            assert_that(users).any_satisfy(lambda user: user.is_admin, label="an admin")
            ```

        Args:
            predicate: The condition, called with each element. Its result decides whether the element passes.
            label: A name for the condition, shown in the failure message, e.g. "an admin".

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If no element satisfies the condition.
        """
        __tracebackhide__ = True

        if not any(predicate(element) for element in self._actual):
            self._fail(
                check=f"to have an element that satisfies {self._condition_name(predicate=predicate, label=label)}"
            )
        return self

    def none_satisfy(self, predicate: Callable[[E], object], *, label: str | None = None) -> Self:
        """
        Check that no element satisfies a condition of your own.

        The condition works as for `satisfies`. An empty collection passes. The failure message names the elements that
        satisfy the condition.

        Examples:
            ```python
            assert_that(log.lines).none_satisfy(lambda line: "ERROR" in line, label="an error line")
            ```

        Args:
            predicate: The condition, called with each element. Its result decides whether the element fails.
            label: A name for the condition, shown in the failure message, e.g. "an error line".

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If an element satisfies the condition.
        """
        __tracebackhide__ = True

        matching = [element for element in self._actual if predicate(element)]

        if matching:
            self._fail(
                check=f"not to have an element that satisfies {self._condition_name(predicate=predicate, label=label)}",
                negated=True,
                details={"matching": matching},
            )
        return self

    def has_no_duplicates(self) -> Self:
        """
        Check that no element is equal to another one, using `==`.

        Sets and mappings never have duplicates, so the check is meant for lists, tuples and similar collections. The
        elements do not need to be hashable. The failure message names the duplicated values.

        Examples:
            ```python
            assert_that(users.emails).has_no_duplicates()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If an element appears more than once.
        """
        __tracebackhide__ = True

        seen = []
        duplicates = []

        for element in self._actual:
            if element not in seen:
                seen.append(element)
            elif element not in duplicates:
                duplicates.append(element)

        if duplicates:
            self._fail(check="not to have duplicates", negated=True, details={"duplicates": duplicates})
        return self

    def is_subset_of(self, other: Collection[object]) -> Self:
        """
        Check that every element of the collection is also an element of the other collection.

        Duplicates and order do not matter, and the other collection may contain more elements. An empty collection is a
        subset of every collection. The failure message names the elements that are not in the other collection.

        Examples:
            ```python
            assert_that(user.permissions).is_subset_of(role.permissions)
            ```

        Args:
            other: The collection that must contain every element.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If an element is not in the other collection.
        """
        __tracebackhide__ = True

        unexpected = _not_in(self._actual, other)

        if unexpected:
            self._fail(check="to be a subset of", expected=other, details={"unexpected": unexpected})
        return self

    def is_superset_of(self, other: Collection[object]) -> Self:
        """
        Check that every element of the other collection is also an element of this collection.

        Duplicates and order do not matter, and this collection may contain more elements. Every collection is a
        superset of an empty one. The failure message names the elements that are missing.

        Examples:
            ```python
            assert_that(role.permissions).is_superset_of(required_permissions)
            ```

        Args:
            other: The collection whose elements must all be in this collection.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If an element of the other collection is missing.
        """
        __tracebackhide__ = True

        missing = _not_in(other, self._actual)

        if missing:
            self._fail(check="to be a superset of", expected=other, details={"missing": missing})
        return self

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def element_at[A: ObjectAssert[Any]](self, index: int, *, using: type[A]) -> A: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def element_at(self, index: int, expected_type: type[bool]) -> BooleanAssert: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def element_at[N: int | float | Decimal | Fraction](
        self, index: int, expected_type: type[N]
    ) -> NumberAssert[N]: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def element_at(self, index: int, expected_type: type[str]) -> StringAssert: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def element_at(self, index: int, expected_type: type[bytes | bytearray]) -> BytesAssert: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def element_at(self, index: int, expected_type: type[Mapping[Any, Any]]) -> MappingAssert[Any, Any]: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def element_at(self, index: int, expected_type: type[Collection[Any]]) -> CollectionAssert[Any]: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def element_at(self, index: int, expected_type: type[Path]) -> PathAssert: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def element_at(self, index: int, expected_type: type[date]) -> DateAssert: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def element_at(self, index: int, expected_type: type[BaseException]) -> ExceptionAssert: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def element_at[T](self, index: int, expected_type: type[T]) -> ObjectAssert[T]: ...

    @_conversion(_class_of_expected_type)
    def element_at(
        self, index: int, expected_type: type = object, *, using: type[ObjectAssert[Any]] | None = None
    ) -> ObjectAssert[Any]:
        """
        Check that the sequence has an element of the given type at the index, and return the assertions for it.

        The element gets the assertion class that `assert_that` would choose for it, so all checks of its type are
        available: `NumberAssert` for a number, `MappingAssert` for a dictionary and so on. After the conversion, the
        chain checks the element and not the collection, so checks on the collection come first.

        Indexes count from zero, and negative indexes count from the end as in Python, so `-1` is the last element. An
        index outside the sequence fails, and the failure message names the length.

        The expected type tells type checkers which checks the element offers. The element is checked with
        `isinstance` first, so the type must be a class such as `int`, `str`, `dict` or `list`, not a generic alias
        such as `list[str]`. Use `object` for an element of any type. The assertion class still follows the element
        itself, so `True` gets a `BooleanAssert` even if `int` was given.

        For a custom assertion class, pass it with `using=` instead of the expected type. The element is then checked
        against the type the class is bound to, such as `Money` for `ObjectAssert[Money]`, and gets an assertion of that
        class.

        The element is named by its path in failure messages, built on the description of the collection, for
        example `response['items'][0]` after `value_at("items", list)`. Without a description, the path is `[0]`.

        Examples:
            ```python
            assert_that(response.json()["items"]).element_at(0, dict).contains_entry("name", "apple")
            assert_that(order.lines).element_at(-1, OrderLine).satisfies(lambda line: line.quantity > 0)
            assert_that(response.json(), description="response").value_at("items", list).element_at(0, str)
            assert_that(order.prices).element_at(0, using=MoneyAssert).has_currency("EUR")
            ```

        Args:
            index: The position of the element, counted from zero, or from the end if negative.
            expected_type: The type that the element must have, or `object` for an element of any type.
            using: A custom assertion class for the element, instead of the class that fits its type.

        Returns:
            The assertions for the element, of the class given by `using`, or else of the class that fits its type.

        Raises:
            AssertionFailedError: If the index is outside the sequence, or the element is not of the expected type or of
                the type that `using` is bound to.
            ValueError: If the collection is not a sequence, such as a set, because only a sequence has indexes.
            TypeError: If `using` is not a subclass of `ObjectAssert`.
        """
        __tracebackhide__ = True

        if not isinstance(self._actual, Sequence):
            raise ValueError("collection must be a sequence, because only a sequence has indexes")

        length = len(self._actual)
        if not -length <= index < length:
            self._fail(check=f"to have an element at index {index}", details={"length": length})

        element = self._actual[index]
        path = f"{self._description or ''}[{index!r}]"

        ObjectAssert(element, description=path).is_instance_of(expected_type)

        if using is not None:
            return _assertion_with(element, using=using, description=path)

        from stepline.assertions._assert_that import assert_that

        return assert_that(element, description=path)
