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


def _is_infinite(value: object) -> bool:
    """
    Tell whether a number is infinite.

    Args:
        value: The number to check.

    Returns:
        Whether the number is positive or negative infinity.
    """
    if isinstance(value, Decimal):
        return value.is_infinite()
    return isinstance(value, float) and math.isinf(value)


def _is_close(
    actual: int | float | Decimal | Fraction,
    expected: int | float | Decimal | Fraction,
    tolerance: int | float | Decimal | Fraction,
) -> bool:
    """
    Tell whether two numbers are at most `tolerance` apart, calculated exactly.

    Args:
        actual: The checked number. Must not be NaN.
        expected: The number to compare with. Must not be NaN.
        tolerance: The largest distance that counts as close. Must not be negative or NaN.

    Returns:
        Whether the distance between both numbers is at most the tolerance.
    """
    if _is_infinite(actual) or _is_infinite(expected):
        return actual == expected
    if _is_infinite(tolerance):
        return True
    return abs(Fraction(actual) - Fraction(expected)) <= Fraction(tolerance)


def _decimal_places(value: int | float | Decimal | Fraction) -> int | None:
    """
    Count the decimal places of a number.

    Args:
        value: The number to count the decimal places of.

    Returns:
        The number of decimal places, or `None` if the value is NaN, infinite or a fraction whose decimal
        representation never ends.
    """
    if isinstance(value, int):
        return 0

    if isinstance(value, float):
        value = Decimal(repr(value))

    if isinstance(value, Decimal):
        exponent = value.as_tuple().exponent
        return max(0, -exponent) if isinstance(exponent, int) else None

    denominator = value.denominator
    places = 0
    for prime in (2, 5):
        count = 0
        while denominator % prime == 0:
            denominator //= prime
            count += 1
        places = max(places, count)
    return places if denominator == 1 else None


class NumberAssert[N: int | float | Decimal | Fraction](ObjectAssert[N]):
    """
    Assertions for numbers: `int`, `float`, `Decimal` and `Fraction`, but not `bool`.

    `assert_that` returns this class for all four number types. `True` and `False` get a `BooleanAssert` instead,
    even though `bool` is a subclass of `int` in Python.

    The number checks, grouped by what they look at:

    - Sign: `is_positive`, `is_not_positive`, `is_negative`, `is_not_negative`, `is_zero`, `is_not_zero`
    - Comparisons: `is_greater_than`, `is_greater_than_or_equal_to`, `is_less_than`, `is_less_than_or_equal_to`
    - Ranges: `is_between`, `is_not_between`, `is_strictly_between`
    - Approximate equality: `is_close_to`, `is_not_close_to`, `is_within_percent_of`
    - Absolute value: `has_absolute_value`, `has_absolute_value_greater_than`, `has_absolute_value_less_than`
    - Whole numbers: `is_whole_number`, `is_even`, `is_odd`, `is_multiple_of`, `is_not_multiple_of`,
      `is_power_of`, `is_prime`
    - Decimal places: `has_decimal_places`, `has_at_most_decimal_places`
    - Special values: `is_nan`, `is_not_nan`, `is_infinite`, `is_finite`

    All generic checks of `ObjectAssert`, such as `is_equal_to` or `is_instance_of`, are available as well.

    Numbers of different types can be mixed: comparisons work by value, and calculations such as distances or
    multiples are done exactly, without the rounding errors of `float`. NaN fails every check except `is_nan` and
    `is_not_nan`, including the negated ones, because NaN is neither equal to, nor greater or less than any number.
    Invalid arguments, such as a negative tolerance or a lower bound above the upper bound, raise a `ValueError`,
    as they are a mistake in the test and not a failed check.

    Every check returns the assertion itself, so checks can be chained. A failed check raises `AssertionFailedError`.

    Examples:
        ```python
        assert_that(order.total, description="order total").is_positive().has_at_most_decimal_places(2)
        assert_that(response.status_code).is_between(200, 299)
        assert_that(0.1 + 0.2).is_close_to(0.3, tolerance=1e-9)
        ```
    """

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

    def is_close_to(
        self, expected: int | float | Decimal | Fraction, *, tolerance: int | float | Decimal | Fraction
    ) -> Self:
        """
        Check that the value is close to the expected value, within an absolute tolerance.

        The value passes if its distance to `expected` is at most `tolerance`, so a distance equal to the tolerance
        passes. The distance is calculated exactly, without the rounding errors of `float`, and numbers of different
        types can be mixed. An infinite value is only close to the same infinity. The check fails if the value or the
        expected value is NaN.

        Examples:
            ```python
            assert_that(0.1 + 0.2).is_close_to(0.3, tolerance=1e-9)
            assert_that(sensor.temperature, description="temperature").is_close_to(21.5, tolerance=0.5)
            ```

        Args:
            expected: The value that the checked value must be close to.
            tolerance: The largest distance that passes. Must not be negative.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the distance is greater than the tolerance, or if the value or the expected value
                is NaN.
            ValueError: If `tolerance` is negative.
        """
        __tracebackhide__ = True

        check = f"to be within {tolerance!r} of"

        if _is_nan(value=self._actual) or _is_nan(value=expected):
            self._fail(check=check, expected=expected)

        if _is_nan(value=tolerance) or tolerance < 0:
            raise ValueError("tolerance must not be negative or NaN")

        if not _is_close(self._actual, expected, tolerance):
            self._fail(check=check, expected=expected)
        return self

    def is_not_close_to(
        self, expected: int | float | Decimal | Fraction, *, tolerance: int | float | Decimal | Fraction
    ) -> Self:
        """
        Check that the value is not close to the given value, so that its distance is greater than the tolerance.

        A distance equal to the tolerance counts as close and fails. The distance is calculated exactly, and numbers
        of different types can be mixed. An infinite value is only close to the same infinity. The check fails if the
        value or the given value is NaN.

        Examples:
            ```python
            assert_that(new_price).is_not_close_to(old_price, tolerance=Decimal("0.01"))
            ```

        Args:
            expected: The value that the checked value must not be close to.
            tolerance: The largest distance that counts as close. Must not be negative.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the distance is at most the tolerance, or if the value or the given value is NaN.
            ValueError: If `tolerance` is negative.
        """
        __tracebackhide__ = True

        check = f"not to be within {tolerance!r} of"

        if _is_nan(value=self._actual) or _is_nan(value=expected):
            self._fail(check=check, expected=expected, negated=True)

        if _is_nan(value=tolerance) or tolerance < 0:
            raise ValueError("tolerance must not be negative or NaN")

        if _is_close(self._actual, expected, tolerance):
            self._fail(check=check, expected=expected, negated=True)
        return self

    def is_within_percent_of(
        self, expected: int | float | Decimal | Fraction, *, percent: int | float | Decimal | Fraction
    ) -> Self:
        """
        Check that the value is close to the expected value, within a percentage of the expected value.

        The allowed distance is `percent` percent of the absolute expected value, so `105` is within 5 percent of
        `100`, and so is `95`. A distance equal to the allowed one passes. The distance is calculated exactly, and
        numbers of different types can be mixed. If the expected value is zero, only zero passes. The check fails if
        the value or the expected value is NaN or infinite.

        Examples:
            ```python
            assert_that(response_time, description="response time").is_within_percent_of(200, percent=10)
            assert_that(invoice.total).is_within_percent_of(Decimal("99.90"), percent=1)
            ```

        Args:
            expected: The value that the checked value must be close to.
            percent: The allowed distance in percent of the absolute expected value. Must be a finite number that is
                not negative.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the distance is greater than the allowed one, or if the value or the expected
                value is NaN or infinite.
            ValueError: If `percent` is negative, NaN or infinite.
        """
        __tracebackhide__ = True

        check = f"to be within {percent!r} percent of"

        if (
            _is_nan(value=self._actual)
            or _is_nan(value=expected)
            or _is_infinite(value=self._actual)
            or _is_infinite(value=expected)
        ):
            self._fail(check=check, expected=expected)

        if _is_nan(value=percent) or _is_infinite(value=percent) or percent < 0:
            raise ValueError("percent must not be negative or NaN")

        distance = abs(Fraction(self._actual) - Fraction(expected))
        allowed = abs(Fraction(expected)) * Fraction(percent) / 100
        if distance > allowed:
            self._fail(check=check, expected=expected)
        return self

    def has_absolute_value(self, value: int | float | Decimal | Fraction) -> Self:
        """
        Check that the absolute value equals the given value.

        The sign of the checked value does not matter, so both `5` and `-5` have the absolute value `5`. Numbers of
        different types are compared by their value. The check fails if the checked or the given value is NaN, and for
        a negative given value, because no absolute value is negative.

        Examples:
            ```python
            assert_that(balance_change, description="balance change").has_absolute_value(50)
            ```

        Args:
            value: The absolute value that the checked value must have.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the absolute value differs from the given value, or if either value is NaN.
        """
        __tracebackhide__ = True

        if _is_nan(value=self._actual) or _is_nan(value=value) or value < 0 or abs(self._actual) != value:
            self._fail(check="to have an absolute value of", expected=value, found=abs(self._actual))
        return self

    def has_absolute_value_greater_than(self, value: int | float | Decimal | Fraction) -> Self:
        """
        Check that the absolute value is greater than the given value.

        The sign of the checked value does not matter, so `-6` passes for `5`. The given value itself does not pass.
        Numbers of different types are compared by their value. The check fails if the checked or the given value is
        NaN.

        Examples:
            ```python
            assert_that(price_change, description="price change").has_absolute_value_greater_than(Decimal("0.01"))
            ```

        Args:
            value: The value that the absolute value must be greater than.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the absolute value is not greater than the given value, or if either value is NaN.
        """
        __tracebackhide__ = True

        if _is_nan(value=self._actual) or _is_nan(value=value) or abs(self._actual) <= value:
            self._fail(check="to have an absolute value greater than", expected=value, found=abs(self._actual))
        return self

    def has_absolute_value_less_than(self, value: int | float | Decimal | Fraction) -> Self:
        """
        Check that the absolute value is less than the given value.

        The sign of the checked value does not matter, so `-4` passes for `5`. The given value itself does not pass.
        Numbers of different types are compared by their value. The check fails if the checked or the given value is
        NaN.

        Examples:
            ```python
            assert_that(sensor.offset, description="sensor offset").has_absolute_value_less_than(0.5)
            ```

        Args:
            value: The value that the absolute value must be less than.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the absolute value is not less than the given value, or if either value is NaN.
        """
        __tracebackhide__ = True

        if _is_nan(value=self._actual) or _is_nan(value=value) or abs(self._actual) >= value:
            self._fail(check="to have an absolute value less than", expected=value, found=abs(self._actual))
        return self

    def is_whole_number(self) -> Self:
        """
        Check that the value has no fractional part.

        The check looks at the value, not at the type, so `2.0`, `Decimal("4.00")` and `Fraction(6, 3)` pass as well
        as `2`. To check for the type `int`, use `is_instance_of(int)`. The check fails if the value is NaN or
        infinite.

        Examples:
            ```python
            assert_that(order.total / item.price, description="number of items").is_whole_number()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value has a fractional part, or if it is NaN or infinite.
        """
        __tracebackhide__ = True

        if _is_nan(value=self._actual) or _is_infinite(value=self._actual) or Fraction(self._actual).denominator != 1:
            self._fail(check="to be a whole number")
        return self

    def is_even(self) -> Self:
        """
        Check that the value is an even whole number.

        Like `is_whole_number`, the check looks at the value, not at the type, so `6.0` and `Decimal("8")` pass as
        well as `6`. Zero is even. The check fails for values with a fractional part, and for NaN and infinite values.

        Examples:
            ```python
            assert_that(len(players), description="number of players").is_even()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is odd, has a fractional part, or is NaN or infinite.
        """
        __tracebackhide__ = True

        if (
            _is_nan(value=self._actual)
            or _is_infinite(value=self._actual)
            or Fraction(self._actual).denominator != 1
            or Fraction(self._actual).numerator % 2 == 1
        ):
            self._fail(check="to be even")
        return self

    def is_odd(self) -> Self:
        """
        Check that the value is an odd whole number.

        Like `is_whole_number`, the check looks at the value, not at the type, so `5.0` and `Decimal("7")` pass as
        well as `5`. Negative odd numbers such as `-3` pass, too. The check fails for values with a fractional part,
        and for NaN and infinite values.

        Examples:
            ```python
            assert_that(jury.size, description="jury size").is_odd()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is even, has a fractional part, or is NaN or infinite.
        """
        __tracebackhide__ = True

        if (
            _is_nan(value=self._actual)
            or _is_infinite(value=self._actual)
            or Fraction(self._actual).denominator != 1
            or Fraction(self._actual).numerator % 2 == 0
        ):
            self._fail(check="to be odd")
        return self

    def is_multiple_of(self, divisor: int | float | Decimal | Fraction) -> Self:
        """
        Check that the value is a whole-number multiple of the divisor.

        The check is calculated exactly, so `Decimal("0.3")` is a multiple of `Decimal("0.1")`. The `float` values
        `0.3` and `0.1` are not, because `float` cannot store them exactly; use `Decimal` for such values. Zero is a
        multiple of every divisor, and the signs of value and divisor do not matter. The check fails if the value is
        NaN or infinite.

        Examples:
            ```python
            assert_that(page_size, description="page size").is_multiple_of(10)
            assert_that(cash_price).is_multiple_of(Decimal("0.05"))
            ```

        Args:
            divisor: The number that the value must be a multiple of. Must be a finite number other than zero.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is not a multiple of the divisor, or if it is NaN or infinite.
            ValueError: If `divisor` is zero, NaN or infinite.
        """
        __tracebackhide__ = True

        if _is_nan(value=divisor) or _is_infinite(value=divisor) or divisor == 0:
            raise ValueError("divisor must be a finite number other than zero")

        if (
            _is_nan(value=self._actual)
            or _is_infinite(value=self._actual)
            or (Fraction(self._actual) / Fraction(divisor)).denominator != 1
        ):
            self._fail(check=f"to be a multiple of {divisor!r}")
        return self

    def is_not_multiple_of(self, divisor: int | float | Decimal | Fraction) -> Self:
        """
        Check that the value is not a whole-number multiple of the divisor.

        The check is calculated exactly, so `Decimal("0.35")` is not a multiple of `Decimal("0.1")`. Zero is a
        multiple of every divisor and fails. The check fails if the value is NaN or infinite.

        Examples:
            ```python
            assert_that(batch_size, description="batch size").is_not_multiple_of(1024)
            ```

        Args:
            divisor: The number that the value must not be a multiple of. Must be a finite number other than zero.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is a multiple of the divisor, or if it is NaN or infinite.
            ValueError: If `divisor` is zero, NaN or infinite.
        """
        __tracebackhide__ = True

        if _is_nan(value=divisor) or _is_infinite(value=divisor) or divisor == 0:
            raise ValueError("divisor must be a finite number other than zero")

        if (
            _is_nan(value=self._actual)
            or _is_infinite(value=self._actual)
            or (Fraction(self._actual) / Fraction(divisor)).denominator == 1
        ):
            self._fail(check=f"not to be a multiple of {divisor!r}", negated=True)
        return self

    def is_power_of(self, base: int) -> Self:
        """
        Check that the value is a whole-number power of the base.

        The value passes if it equals `base` raised to a whole exponent of zero or more, so `1` is a power of every
        base. Like `is_whole_number`, the check looks at the value, not at the type, so `1024.0` passes for base `2`.
        The check fails for zero, negative values, values with a fractional part, and for NaN and infinite values.

        Examples:
            ```python
            assert_that(buffer.size, description="buffer size").is_power_of(2)
            ```

        Args:
            base: The base that the value must be a power of. Must be at least 2.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is not a power of the base, or if it is NaN or infinite.
            ValueError: If `base` is less than 2.
        """
        __tracebackhide__ = True

        check = f"to be a power of {base!r}"

        if base < 2:
            raise ValueError("base must be at least 2")

        if _is_nan(value=self._actual) or _is_infinite(value=self._actual) or Fraction(self._actual).denominator != 1:
            self._fail(check=check)

        number = Fraction(self._actual).numerator
        if number < 1:
            self._fail(check=check)

        while number % base == 0:
            number //= base
        if number != 1:
            self._fail(check=check)
        return self

    def is_prime(self) -> Self:
        """
        Check that the value is a prime number.

        A prime number is a whole number greater than 1 that is divisible only by 1 and by itself. Like
        `is_whole_number`, the check looks at the value, not at the type, so `7.0` passes. The check fails for 0, 1,
        negative values, values with a fractional part, and for NaN and infinite values.

        Examples:
            ```python
            assert_that(hash_table.capacity, description="capacity").is_prime()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is not a prime number, or if it is NaN or infinite.
        """
        __tracebackhide__ = True

        check = "to be a prime number"

        if _is_nan(value=self._actual) or _is_infinite(value=self._actual) or Fraction(self._actual).denominator != 1:
            self._fail(check=check)

        number = Fraction(self._actual).numerator
        if number < 2 or any(number % divisor == 0 for divisor in range(2, math.isqrt(number) + 1)):
            self._fail(check=check)
        return self

    def has_decimal_places(self, places: int) -> Self:
        """
        Check that the value has exactly the given number of decimal places.

        How the places are counted depends on the type:

        - `int`: always zero places.
        - `Decimal`: the places as written, including trailing zeros, so `Decimal("1.50")` has two places.
        - `float`: the places of its shortest representation, so `1.5` has one place and `1e-05` has five.
        - `Fraction`: the places of its decimal representation, so `Fraction(1, 4)` has two. A fraction whose decimal
            representation never ends, such as `Fraction(1, 3)`, fails.

        The check fails if the value is NaN or infinite.

        Examples:
            ```python
            assert_that(invoice.total, description="invoice total").has_decimal_places(2)
            ```

        Args:
            places: The number of decimal places that the value must have. Must not be negative.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value has another number of decimal places, or if it is NaN or infinite.
            ValueError: If `places` is negative.
        """
        __tracebackhide__ = True

        if places < 0:
            raise ValueError("places must not be negative")

        if (
            _is_nan(value=self._actual)
            or _is_infinite(value=self._actual)
            or _decimal_places(value=self._actual) != places
        ):
            self._fail(check=f"to have {places!r} decimal places")
        return self

    def has_at_most_decimal_places(self, places: int) -> Self:
        """
        Check that the value has at most the given number of decimal places.

        The places are counted as for `has_decimal_places`, so trailing zeros of a `Decimal` count:
        `Decimal("1.50")` has two places and fails for one. A fraction whose decimal representation never ends,
        such as `Fraction(1, 3)`, always fails. The check fails if the value is NaN or infinite.

        Examples:
            ```python
            assert_that(product.price, description="price").has_at_most_decimal_places(2)
            ```

        Args:
            places: The largest number of decimal places that passes. Must not be negative.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value has more decimal places, or if it is NaN or infinite.
            ValueError: If `places` is negative.
        """
        __tracebackhide__ = True

        if places < 0:
            raise ValueError("places must not be negative")

        count = _decimal_places(value=self._actual)
        if _is_nan(value=self._actual) or _is_infinite(value=self._actual) or count is None or count > places:
            self._fail(check=f"to have at most {places!r} decimal places")
        return self

    def is_nan(self) -> Self:
        """
        Check that the value is NaN ("not a number").

        NaN is not equal to anything, not even to itself, so `is_equal_to(float("nan"))` always fails. Use this check
        instead. It recognizes the NaN of `float` and both kinds of `Decimal` NaN, `Decimal("NaN")` and
        `Decimal("sNaN")`. `int` and `Fraction` are never NaN.

        Examples:
            ```python
            assert_that(average_of([]), description="average of no values").is_nan()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is not NaN.
        """
        __tracebackhide__ = True

        if not _is_nan(value=self._actual):
            self._fail(check="to be NaN")
        return self

    def is_not_nan(self) -> Self:
        """
        Check that the value is not NaN ("not a number").

        Infinite values are not NaN and pass. To exclude them as well, use `is_finite`.

        Examples:
            ```python
            assert_that(model.loss, description="training loss").is_not_nan()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is NaN.
        """
        __tracebackhide__ = True

        if _is_nan(value=self._actual):
            self._fail(check="not to be NaN", negated=True)
        return self

    def is_infinite(self) -> Self:
        """
        Check that the value is positive or negative infinity.

        Both signs pass. Only `float` and `Decimal` can be infinite. A very large `int`, `Decimal` or `Fraction` is
        still finite, while a `float` calculation that exceeds the largest `float` results in infinity. NaN is not
        infinite and fails.

        Examples:
            ```python
            assert_that(connection.timeout, description="timeout without limit").is_infinite()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is finite or NaN.
        """
        __tracebackhide__ = True

        if _is_nan(value=self._actual) or not _is_infinite(value=self._actual):
            self._fail(check="to be infinite")
        return self

    def is_finite(self) -> Self:
        """
        Check that the value is a finite number, so neither infinite nor NaN.

        `int` and `Fraction` are always finite, however large they are. Unlike `is_not_nan`, infinite values fail.

        Examples:
            ```python
            assert_that(sensor.reading, description="sensor reading").is_finite()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the value is infinite or NaN.
        """
        __tracebackhide__ = True

        if _is_nan(value=self._actual) or _is_infinite(value=self._actual):
            self._fail(check="to be finite")
        return self
