"""Assertions for collections."""

import contextlib
from collections.abc import Collection, Iterable, Set
from typing import Self

from stepline.assertions._sized_assert import SizedAssert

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


class CollectionAssert[E](SizedAssert[Collection[E]]):
    """Assertions for collections such as lists, tuples and sets."""

    # TODO: Extend class-docstring with the list of checks and examples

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

        if not all(value in self._actual for value in expected):
            self._fail(check="to contain all of", expected=list(expected))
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

        if any(value in self._actual for value in expected):
            self._fail(check="not to contain any of", expected=list(expected), negated=True)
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

        missing = [value for value in expected if value not in self._actual]
        unexpected = [value for value in self._actual if value not in expected]

        if missing or unexpected:
            self._fail(check="to contain only", expected=list(expected))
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
            self._fail(check="to contain exactly in any order", expected=list(expected))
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
            self._fail(check="to contain exactly", expected=list(expected))
        return self
