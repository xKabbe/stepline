"""The base assertion class with the length checks for strings, bytes, collections and mappings."""

from collections.abc import Sized
from typing import Self

from stepline.assertions._object_assert import ObjectAssert

_NOT_BE_NEGATIVE = "limit must not be negative"


class SizedAssert[S: Sized](ObjectAssert[S]):
    """
    Length checks for every value that `len()` can measure, and the base of the assertions for such values.

    `StringAssert`, `BytesAssert`, `CollectionAssert` and `MappingAssert` inherit these checks, so they work the same
    for all of them. The length is always `len(value)`: the number of characters of a string, the number of bytes, the
    number of elements of a collection and the number of keys of a mapping.

    - Emptiness: `is_empty`, `is_not_empty`
    - Length: `has_length`, `has_length_greater_than`, `has_length_greater_than_or_equal_to`,
        `has_length_less_than`, `has_length_less_than_or_equal_to`

    Examples:
        ```python
        assert_that(order.items, description="order items").is_not_empty().has_length_less_than_or_equal_to(100)
        assert_that(user.password).has_length_greater_than_or_equal_to(12)
        assert_that(response.headers).has_length(3)
        ```
    """

    def is_empty(self) -> Self:
        """
        Check that the value has a length of zero.

        Examples:
            ```python
            assert_that(cart.items, description="cart items").is_empty()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is not empty.
        """
        __tracebackhide__ = True

        if len(self._actual) != 0:
            self._fail(check="to be empty")
        return self

    def is_not_empty(self) -> Self:
        """
        Check that the value has a length greater than zero.

        Examples:
            ```python
            assert_that(search.results, description="search results").is_not_empty()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is empty.
        """
        __tracebackhide__ = True

        if len(self._actual) == 0:
            self._fail(check="not to be empty", negated=True)
        return self

    def has_length(self, expected: int) -> Self:
        """
        Check that the value has exactly the given length.

        Examples:
            ```python
            assert_that(order.items).has_length(3)
            ```

        Args:
            expected: The length that the value must have.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value has another length.
            ValueError: If the expected length is negative.
        """
        __tracebackhide__ = True

        if expected < 0:
            raise ValueError("length must not be negative")

        if len(self._actual) != expected:
            self._fail(check="to have a length of", expected=expected, found=len(self._actual))
        return self

    def has_length_greater_than(self, limit: int) -> Self:
        """
        Check that the length of the value is greater than the given limit.

        Examples:
            ```python
            assert_that(search.results).has_length_greater_than(1)
            ```

        Args:
            limit: The length that the value must exceed.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the length is equal to or less than the limit.
            ValueError: If the limit is negative.
        """
        __tracebackhide__ = True

        if limit < 0:
            raise ValueError(_NOT_BE_NEGATIVE)

        if len(self._actual) <= limit:
            self._fail(check="to have a length greater than", expected=limit, found=len(self._actual))
        return self

    def has_length_greater_than_or_equal_to(self, limit: int) -> Self:
        """
        Check that the length of the value is greater than or equal to the given limit.

        Unlike `has_length_greater_than`, a length equal to the limit passes.

        Examples:
            ```python
            assert_that(user.password).has_length_greater_than_or_equal_to(12)
            ```

        Args:
            limit: The length that the value must reach at least.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the length is less than the limit.
            ValueError: If the limit is negative.
        """
        __tracebackhide__ = True

        if limit < 0:
            raise ValueError(_NOT_BE_NEGATIVE)

        if len(self._actual) < limit:
            self._fail(check="to have a length greater than or equal to", expected=limit, found=len(self._actual))
        return self

    def has_length_less_than(self, limit: int) -> Self:
        """
        Check that the length of the value is less than the given limit.

        Examples:
            ```python
            assert_that(batch.items).has_length_less_than(1000)
            ```

        Args:
            limit: The length that the value must stay below.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the length is equal to or greater than the limit.
            ValueError: If the limit is not positive, because no length is less than zero.
        """
        __tracebackhide__ = True

        if limit <= 0:
            raise ValueError("limit must be positive")

        if len(self._actual) >= limit:
            self._fail(check="to have a length less than", expected=limit, found=len(self._actual))
        return self

    def has_length_less_than_or_equal_to(self, limit: int) -> Self:
        """
        Check that the length of the value is less than or equal to the given limit.

        Unlike `has_length_less_than`, a length equal to the limit passes.

        Examples:
            ```python
            assert_that(post.title).has_length_less_than_or_equal_to(80)
            ```

        Args:
            limit: The length that the value must not exceed.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the length is greater than the limit.
            ValueError: If the limit is negative.
        """
        __tracebackhide__ = True

        if limit < 0:
            raise ValueError(_NOT_BE_NEGATIVE)

        if len(self._actual) > limit:
            self._fail(check="to have a length less than or equal to", expected=limit, found=len(self._actual))
        return self
