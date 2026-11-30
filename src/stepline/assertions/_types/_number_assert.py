"""Assertions for numbers."""

import math
from decimal import Decimal
from fractions import Fraction
from typing import Self

from stepline.assertions._object_assert import ObjectAssert


def _is_nan(value: object) -> bool:
    """
    Tell whether a number is "not a number".

    Only `float` and `Decimal` have NaN values. `int` and `Fraction` can never be NaN.

    Args:
        value: The number to check.

    Returns:
        Whether the number is NaN.
    """
    if isinstance(value, Decimal):
        return value.is_nan()
    return isinstance(value, float) and math.isnan(value)


class NumberAssert[N: int | float | Decimal | Fraction](ObjectAssert[N]):
    """Assertions for numbers: `int`, `float`, `Decimal` and `Fraction`, but not `bool`."""

    # TODO: Extend class-docstring with the list of checks and examples

    def is_positive(self) -> Self:
        """
        Check that the value is positive.

        Examples:
            ```python
            assert_that(order.total, description="order total").is_positive()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is not positive.
        """
        __tracebackhide__ = True

        if _is_nan(value=self._actual) or self._actual <= 0:
            self._fail(check="to be positive")
        return self

    def is_not_positive(self) -> Self:
        """
        Check that the value is zero or negative.

        Unlike `is_negative`, zero passes.

        Examples:
            ```python
            assert_that(invoice.discount, description="discount").is_not_positive()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is positive or NaN.
        """
        __tracebackhide__ = True

        if _is_nan(value=self._actual) or self._actual > 0:
            self._fail(check="not to be positive", negated=True)
        return self

    def is_negative(self) -> Self:
        """
        Check that the value is negative.

        Examples:
            ```python
            assert_that(freezer.temperature, description="freezer temperature").is_negative()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is not negative.
        """
        __tracebackhide__ = True

        if _is_nan(value=self._actual) or self._actual >= 0:
            self._fail(check="to be negative")
        return self

    def is_not_negative(self) -> Self:
        """
        Check that the value is zero or positive.

        Unlike `is_positive`, zero passes.

        Examples:
            ```python
            assert_that(cart.item_count, description="item count").is_not_negative()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is negative or NaN.
        """
        __tracebackhide__ = True

        if _is_nan(value=self._actual) or self._actual < 0:
            self._fail(check="not to be negative", negated=True)
        return self

    def is_zero(self) -> Self:
        """
        Check that the value is zero.

        Examples:
            ```python
            assert_that(result.exit_code, description="exit code").is_zero()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is not zero.
        """
        __tracebackhide__ = True

        if _is_nan(value=self._actual) or self._actual != 0:
            self._fail(check="to be zero")
        return self

    def is_not_zero(self) -> Self:
        """
        Check that the value is not zero.

        Examples:
            ```python
            assert_that(result.exit_code, description="exit code").is_not_zero()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is zero or NaN.
        """
        __tracebackhide__ = True

        if _is_nan(value=self._actual) or self._actual == 0:
            self._fail(check="not to be zero", negated=True)
        return self

    def is_greater_than(self, other: int | float | Decimal | Fraction) -> Self:
        """
        Check that the value is greater than the given value.

        Numbers of different types are compared by their value, so `1.5` is greater than `1` and `Decimal("0.5")` is
        greater than `Fraction(1, 3)`. The check fails if either value is NaN.

        Examples:
            ```python
            assert_that(response.elapsed_ms, description="response time").is_greater_than(0)
            assert_that(user.age).is_greater_than(17)
            ```

        Args:
            other: The value that the checked value must be greater than. It does not pass itself.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is not greater than the given value, or if either value is NaN.
        """
        __tracebackhide__ = True

        if _is_nan(value=self._actual) or _is_nan(value=other) or self._actual <= other:
            self._fail(check="to be greater than", expected=other)
        return self

    def is_greater_than_or_equal_to(self, other: int | float | Decimal | Fraction) -> Self:
        """
        Check that the value is greater than or equal to the given value.

        Unlike `is_greater_than`, the given value itself passes. Numbers of different types are compared by their value,
        so `1.0` is equal to `1`. The check fails if either value is NaN.

        Examples:
            ```python
            assert_that(user.age, description="age").is_greater_than_or_equal_to(18)
            ```

        Args:
            other: The value that the checked value must be greater than or equal to.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is less than the given value, or if either value is NaN.
        """
        __tracebackhide__ = True

        if _is_nan(value=self._actual) or _is_nan(value=other) or self._actual < other:
            self._fail(check="to be greater than or equal to", expected=other)
        return self

    def is_less_than(self, other: int | float | Decimal | Fraction) -> Self:
        """
        Check that the value is less than the given value.

        Numbers of different types are compared by their value, so `2.5` is less that `3` and `Fraction(1, 3)` is
        less than `Decimal("0.5")`. The check fails if either value is NaN.

        Examples:
            ```python
            assert_that(response.elapsed_ms, description="response time").is_less_than(7)
            assert_that(user.age).is_less_than(18)
            ```

        Args:
            other: The value that the checked value must be less than. It does not pass itself.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is not less than the given value, or if either value is NaN.
        """
        __tracebackhide__ = True

        if _is_nan(value=self._actual) or _is_nan(value=other) or self._actual >= other:
            self._fail(check="to be less than", expected=other)
        return self

    def is_less_than_or_equal_to(self, other: int | float | Decimal | Fraction) -> Self:
        """
        Check that the value is less than or equal to the given value.

        Unlike `is_less_than`, the given value itself passes. Numbers of different types are compared by their value,
        so `1.0` is equal to `1`. The check fails if either value is NaN.

        Examples:
            ```python
            assert_that(user.age, description="age").is_less_than_or_equal_to(17)
            ```

        Args:
            other: The value that the checked value must be less than or equal to.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is greater than the given value, or if either value is NaN.
        """
        __tracebackhide__ = True

        if _is_nan(value=self._actual) or _is_nan(value=other) or self._actual > other:
            self._fail(check="to be less than or equal to", expected=other)
        return self

    def is_between(self, lower: int | float | Decimal | Fraction, upper: int | float | Decimal | Fraction) -> Self:
        """
        Check that the value lies within a range, with both bounds included.

        The value passes if it is greater than or equal to `lower` and less than or equal to `upper`, so the bounds
        themselves pass. Numbers of different types are compared by their value. The check fails if the value or a
        bound is NaN.

        Examples:
            ```python
            assert_that(response.status_code, description="status code").is_between(200, 299)
            assert_that(progress).is_between(0, 100)
            ```

        Args:
            lower: The smallest value that passes.
            upper: The largest value that passes.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value lies outside the range, or if the value or a bound is NaN.
            ValueError: If `lower` is greater than `upper`.
        """
        __tracebackhide__ = True

        check = f"to be between {lower!r} and {upper!r}"

        if _is_nan(value=self._actual) or _is_nan(value=lower) or _is_nan(value=upper):
            self._fail(check=check)

        if lower > upper:
            raise ValueError("lower bound must be less than or equal to upper bound")

        if self._actual < lower or self._actual > upper:
            self._fail(check=check)
        return self

    def is_not_between(self, lower: int | float | Decimal | Fraction, upper: int | float | Decimal | Fraction) -> Self:
        """
        Check that the value lies outside a range, with both bounds belonging to the range.

        The value passes if it is less than `lower` or greater than `upper`. A value equal to a bound lies inside the
        range and fails. Numbers of different types are compared by their value. The check fails if the value or a
        bound is NaN.

        Examples:
            ```python
            assert_that(response.status_code, description="status code").is_not_between(500, 599)
            ```

        Args:
            lower: The smallest value of the range that must be avoided.
            upper: The largest value of the range that must be avoided.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value lies inside the range or on a bound, or if the value or a bound is NaN.
            ValueError: If `lower` is greater than `upper`.
        """
        __tracebackhide__ = True

        check = f"not to be between {lower!r} and {upper!r}"

        if _is_nan(value=self._actual) or _is_nan(value=lower) or _is_nan(value=upper):
            self._fail(check=check, negated=True)

        if lower > upper:
            raise ValueError("lower bound must be less than or equal to upper bound")

        if lower <= self._actual <= upper:
            self._fail(check=check, negated=True)
        return self

    def is_strictly_between(
        self, lower: int | float | Decimal | Fraction, upper: int | float | Decimal | Fraction
    ) -> Self:
        """
        Check that the value lies within a range, with both bounds excluded.

        The value passes if it is greater than `lower` and less than `upper`. Unlike `is_between`, the bounds themselves
        fail. Numbers of different types are compared by their value. The check fails if the value or a bound is NaN.

        Examples:
            ```python
            assert_that(model.confidence, description="confidence").is_strictly_between(0, 1)
            ```

        Args:
            lower: The bound that the value must be greater than.
            upper: The bound that the value must be less than.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value lies outside the range or on a bound, or if the value or a bound is NaN.
            ValueError: If `lower` is greater than `upper`.
        """
        __tracebackhide__ = True

        check = f"to be strictly between {lower!r} and {upper!r}"

        if _is_nan(value=self._actual) or _is_nan(value=lower) or _is_nan(value=upper):
            self._fail(check=check)

        if lower > upper:
            raise ValueError("lower bound must be less than or equal to upper bound")

        if self._actual <= lower or self._actual >= upper:
            self._fail(check=check)
        return self
