"""Tests for the assertions for numbers."""

from decimal import Decimal
from fractions import Fraction

import pytest

from stepline import assert_that
from stepline._core.failure import NotSet
from stepline.assertions import NumberAssert, ObjectAssert
from stepline.assertions._types._number_assert import Number
from stepline.errors import AssertionFailedError


def test_assert_class_is_an_object_assert() -> None:
    """The assertion is an `ObjectAssert`, so all generic checks work on numbers."""
    assert issubclass(NumberAssert, ObjectAssert)


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(1, id="int"),
        pytest.param(2.5, id="float"),
        pytest.param(float("inf"), id="inf"),
        pytest.param(Decimal(2), id="decimal"),
        pytest.param(Fraction(1, 2), id="fraction"),
    ],
)
def test_assertion_is_positive_passes_for_positive_values(actual: Number) -> None:
    """
    The check passes if the value is positive.

    Args:
        actual: A positive number.
    """
    NumberAssert(actual).is_positive()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(0, id="zero"),
        pytest.param(-0.0, id="negative-zero"),
        pytest.param(-2, id="int"),
        pytest.param(-4.2, id="float"),
        pytest.param(float("nan"), id="nan"),
        pytest.param(float("-inf"), id="negative-inf"),
        pytest.param(Decimal("nan"), id="decimal-nan"),
        pytest.param(Decimal("sNaN"), id="decimal-signaling-nan"),
        pytest.param(-Decimal(4), id="decimal"),
        pytest.param(-Fraction(1, 2), id="fraction"),
    ],
)
def test_assertion_is_positive_fails_for_non_positive_values(actual: Number) -> None:
    """
    The check fails if the value is not positive.

    Args:
        actual: A non-positive number.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_positive()

    assert error_info.value.failure.check == "to be positive"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(0, id="zero"),
        pytest.param(-0.0, id="negative-zero"),
        pytest.param(-2, id="int"),
        pytest.param(-4.2, id="float"),
        pytest.param(float("-inf"), id="negative-inf"),
        pytest.param(-Decimal(4), id="decimal"),
        pytest.param(-Fraction(1, 2), id="fraction"),
    ],
)
def test_assertion_is_not_positive_passes_for_values_that_are_not_positive(actual: Number) -> None:
    """
    The check passes if the value is zero or negative.

    Args:
        actual: A non-positive number.
    """
    NumberAssert(actual).is_not_positive()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(1, id="int"),
        pytest.param(2.5, id="float"),
        pytest.param(float("inf"), id="inf"),
        pytest.param(Decimal("0.01"), id="decimal"),
        pytest.param(Fraction(1, 2), id="fraction"),
        pytest.param(float("nan"), id="nan"),
        pytest.param(Decimal("NaN"), id="decimal-nan"),
        pytest.param(Decimal("sNaN"), id="decimal-signaling-nan"),
    ],
)
def test_assertion_is_not_positive_fails_for_positive_values_and_nan(actual: Number) -> None:
    """
    The check fails if the value is positive or NaN.

    Args:
        actual: A positive number or NaN.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_not_positive()

    assert error_info.value.failure.check == "not to be positive"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.negated


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(-1, id="int"),
        pytest.param(-0.5, id="float"),
        pytest.param(float("-inf"), id="negative-inf"),
        pytest.param(Decimal("-0.01"), id="decimal"),
        pytest.param(Fraction(-1, 3), id="fraction"),
    ],
)
def test_assertion_is_negative_passes_for_negative_values(actual: Number) -> None:
    """
    The check passes if the value is negative.

    Args:
        actual: A negative number.
    """
    NumberAssert(actual).is_negative()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(0, id="zero"),
        pytest.param(-0.0, id="negative-zero"),
        pytest.param(2, id="int"),
        pytest.param(4.2, id="float"),
        pytest.param(float("inf"), id="inf"),
        pytest.param(Decimal(4), id="decimal"),
        pytest.param(Fraction(1, 2), id="fraction"),
        pytest.param(float("nan"), id="nan"),
        pytest.param(Decimal("NaN"), id="decimal-nan"),
        pytest.param(Decimal("sNaN"), id="decimal-signaling-nan"),
    ],
)
def test_assertion_is_negative_fails_for_non_negative_values(actual: Number) -> None:
    """
    The check fails if the value is not negative.

    Args:
        actual: A non-negative number.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_negative()

    assert error_info.value.failure.check == "to be negative"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(0, id="zero"),
        pytest.param(-0.0, id="negative-zero"),
        pytest.param(2, id="int"),
        pytest.param(4.2, id="float"),
        pytest.param(float("inf"), id="inf"),
        pytest.param(Decimal(4), id="decimal"),
        pytest.param(Fraction(1, 2), id="fraction"),
    ],
)
def test_assertion_is_not_negative_passes_for_values_that_are_not_negative(actual: Number) -> None:
    """
    The check passes if the value is zero or positive.

    Args:
        actual: A non-negative number.
    """
    NumberAssert(actual).is_not_negative()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(-1, id="int"),
        pytest.param(-0.5, id="float"),
        pytest.param(float("-inf"), id="negative-inf"),
        pytest.param(Decimal("-0.01"), id="decimal"),
        pytest.param(Fraction(-1, 3), id="fraction"),
        pytest.param(float("nan"), id="nan"),
        pytest.param(Decimal("NaN"), id="decimal-nan"),
        pytest.param(Decimal("sNaN"), id="decimal-signaling-nan"),
    ],
)
def test_assertion_is_not_negative_fails_for_negative_values_and_nan(actual: Number) -> None:
    """
    The check fails if the value is negative or NaN.

    Args:
        actual: A negative number or NaN.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_not_negative()

    assert error_info.value.failure.check == "not to be negative"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.negated


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(0, id="int"),
        pytest.param(0.0, id="float"),
        pytest.param(-0.0, id="negative-zero"),
        pytest.param(Decimal("0.00"), id="decimal"),
        pytest.param(Fraction(0), id="fraction"),
    ],
)
def test_assertion_is_zero_passes_for_zero(actual: Number) -> None:
    """
    The check passes if the value is zero.

    Args:
        actual: Zero, in one of the number types.
    """
    NumberAssert(actual).is_zero()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(1, id="int"),
        pytest.param(-1e-300, id="tiny-float"),
        pytest.param(float("inf"), id="inf"),
        pytest.param(Decimal("0.01"), id="decimal"),
        pytest.param(Fraction(1, 1000), id="fraction"),
        pytest.param(float("nan"), id="nan"),
        pytest.param(Decimal("NaN"), id="decimal-nan"),
        pytest.param(Decimal("sNaN"), id="decimal-signaling-nan"),
    ],
)
def test_assertion_is_zero_fails_for_values_other_than_zero(actual: Number) -> None:
    """
    The check fails if the value is not zero.

    Args:
        actual: A non-zero number.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_zero()

    assert error_info.value.failure.check == "to be zero"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(1, id="int"),
        pytest.param(-1e-300, id="tiny-float"),
        pytest.param(float("inf"), id="inf"),
        pytest.param(Decimal("0.01"), id="decimal"),
        pytest.param(Fraction(1, 1000), id="fraction"),
    ],
)
def test_assertion_is_not_zero_passes_for_values_other_than_zero(actual: Number) -> None:
    """
    The check passes if the value is not zero.

    Args:
        actual: A non-zero number.
    """
    NumberAssert(actual).is_not_zero()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(0, id="int"),
        pytest.param(0.0, id="float"),
        pytest.param(-0.0, id="negative-zero"),
        pytest.param(Decimal("0.00"), id="decimal"),
        pytest.param(Fraction(0), id="fraction"),
        pytest.param(float("nan"), id="nan"),
        pytest.param(Decimal("NaN"), id="decimal-nan"),
        pytest.param(Decimal("sNaN"), id="decimal-signaling-nan"),
    ],
)
def test_assertion_is_not_zero_fails_for_zero_and_nan(actual: Number) -> None:
    """
    The check fails if the value is zero or NaN.

    Args:
        actual: Zero or NaN.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_not_zero()

    assert error_info.value.failure.check == "not to be zero"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.negated


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param(2, 1, id="ints"),
        pytest.param(1.5, 1, id="float-and-int"),
        pytest.param(Decimal("1.01"), 1, id="decimal-and-int"),
        pytest.param(Fraction(1, 2), 0.25, id="fraction-and-float"),
        pytest.param(Decimal("0.5"), Fraction(1, 3), id="decimal-and-fraction"),
        pytest.param(float("inf"), 10**100, id="inf-and-big-int"),
        pytest.param(-1, float("-inf"), id="int-and-negative-inf"),
    ],
)
def test_assertion_is_greater_than_passes_for_greater_values(actual: Number, other: Number) -> None:
    """
    The check passes if the value is greater than the given value, also across number types.

    Args:
        actual: A number that is greater than the other one.
        other: The number to compare with.
    """
    NumberAssert(actual).is_greater_than(other)


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param(1, 1, id="equal-ints"),
        pytest.param(1, 1.0, id="equal-int-and-float"),
        pytest.param(1, 2, id="smaller"),
        pytest.param(Decimal("0.1"), Fraction(1, 10), id="equal-decimal-and-fraction"),
        pytest.param(float("inf"), float("inf"), id="equal-infs"),
        pytest.param(float("nan"), 0, id="nan-actual"),
        pytest.param(Decimal("NaN"), 0, id="decimal-nan-actual"),
        pytest.param(1, float("nan"), id="nan-other"),
        pytest.param(1, Decimal("NaN"), id="decimal-nan-other"),
    ],
)
def test_assertion_is_greater_than_fails_for_values_that_are_not_greater(actual: Number, other: Number) -> None:
    """
    The check fails if the value is equal to or smaller than the given value, or if either value is NaN.

    Args:
        actual: A number that is not greater than the other one, or NaN.
        other: The number to compare with, or NaN.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_greater_than(other)

    assert error_info.value.failure.check == "to be greater than"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is other
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param(2, 1, id="ints"),
        pytest.param(1, 1, id="equal-ints"),
        pytest.param(1, 1.0, id="equal-int-and-float"),
        pytest.param(Decimal("0.1"), Fraction(1, 10), id="equal-decimal-and-fraction"),
        pytest.param(float("inf"), float("inf"), id="equal-infs"),
        pytest.param(Fraction(1, 2), 0.25, id="fraction-and-float"),
    ],
)
def test_assertion_is_greater_than_or_equal_to_passes_for_greater_or_equal_values(
    actual: Number, other: Number
) -> None:
    """
    The check passes if the value is greater than or equal to the given value, also across number types.

    Args:
        actual: A number that is greater than or equal to the other one.
        other: The number to compare with.
    """
    NumberAssert(actual).is_greater_than_or_equal_to(other)


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param(1, 2, id="smaller-ints"),
        pytest.param(0.5, 1, id="smaller-float"),
        pytest.param(Decimal("0.99"), 1, id="smaller-decimal"),
        pytest.param(float("-inf"), -(10**100), id="negative-inf"),
        pytest.param(float("nan"), 0, id="nan-actual"),
        pytest.param(Decimal("NaN"), 0, id="decimal-nan-actual"),
        pytest.param(1, float("nan"), id="nan-other"),
        pytest.param(1, Decimal("NaN"), id="decimal-nan-other"),
    ],
)
def test_assertion_is_greater_than_or_equal_to_fails_for_smaller_values(actual: Number, other: Number) -> None:
    """
    The check fails if the value is smaller than the given value, or if either value is NaN.

    Args:
        actual: A number that is smaller than the other one, or NaN.
        other: The number to compare with, or NaN.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_greater_than_or_equal_to(other)

    assert error_info.value.failure.check == "to be greater than or equal to"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is other
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param(1, 2, id="ints"),
        pytest.param(1, 1.5, id="int-and-float"),
        pytest.param(Decimal("0.99"), 1, id="decimal-and-int"),
        pytest.param(0.25, Fraction(1, 2), id="float-and-fraction"),
        pytest.param(Fraction(1, 3), Decimal("0.5"), id="fraction-and-decimal"),
        pytest.param(10**100, float("inf"), id="big-int-and-inf"),
    ],
)
def test_assertion_is_less_than_passes_for_smaller_values(actual: Number, other: Number) -> None:
    """
    The check passes if the value is less than the given value, also across number types.

    Args:
        actual: A number that is less than the other one.
        other: The number to compare with.
    """
    NumberAssert(actual).is_less_than(other)


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param(1, 1, id="equal-ints"),
        pytest.param(1.0, 1, id="equal-float-and-int"),
        pytest.param(2, 1, id="greater"),
        pytest.param(Fraction(1, 10), Decimal("0.1"), id="equal-fraction-and-decimal"),
        pytest.param(float("-inf"), float("-inf"), id="equal-negative-infs"),
        pytest.param(float("nan"), 0, id="nan-actual"),
        pytest.param(Decimal("NaN"), 0, id="decimal-nan-actual"),
        pytest.param(1, float("nan"), id="nan-other"),
        pytest.param(1, Decimal("NaN"), id="decimal-nan-other"),
    ],
)
def test_assertion_is_less_than_fails_for_values_that_are_not_smaller(actual: Number, other: Number) -> None:
    """
    The check fails if the value is equal to or greater than the given value, or if either value is NaN.

    Args:
        actual: A number that is not less than the other one, or NaN.
        other: The number to compare with, or NaN.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_less_than(other)

    assert error_info.value.failure.check == "to be less than"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is other
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param(1, 2, id="ints"),
        pytest.param(1, 1, id="equal-ints"),
        pytest.param(1.0, 1, id="equal-float-and-int"),
        pytest.param(Fraction(1, 10), Decimal("0.1"), id="equal-fraction-and-decimal"),
        pytest.param(float("-inf"), float("-inf"), id="equal-negative-infs"),
        pytest.param(0.25, Fraction(1, 2), id="float-and-fraction"),
    ],
)
def test_assertion_is_less_than_or_equal_to_passes_for_smaller_or_equal_values(actual: Number, other: Number) -> None:
    """
    The check passes if the value is less than or equal to the given value, also across number types.

    Args:
        actual: A number that is less than or equal to the other one.
        other: The number to compare with.
    """
    NumberAssert(actual).is_less_than_or_equal_to(other)


@pytest.mark.parametrize(
    ("actual", "other"),
    [
        pytest.param(2, 1, id="greater-ints"),
        pytest.param(1.5, 1, id="greater-float"),
        pytest.param(Decimal("1.01"), 1, id="greater-decimal"),
        pytest.param(float("inf"), 10**100, id="inf"),
        pytest.param(float("nan"), 0, id="nan-actual"),
        pytest.param(Decimal("NaN"), 0, id="decimal-nan-actual"),
        pytest.param(1, float("nan"), id="nan-other"),
        pytest.param(1, Decimal("NaN"), id="decimal-nan-other"),
    ],
)
def test_assertion_is_less_than_or_equal_to_fails_for_greater_values(actual: Number, other: Number) -> None:
    """
    The check fails if the value is greater than the given value, or if either value is NaN.

    Args:
        actual: A number that is greater than the other one, or NaN.
        other: The number to compare with, or NaN.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_less_than_or_equal_to(other)

    assert error_info.value.failure.check == "to be less than or equal to"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is other
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    ("actual", "lower", "upper"),
    [
        pytest.param(5, 1, 10, id="inside"),
        pytest.param(1, 1, 10, id="lower-bound"),
        pytest.param(10, 1, 10, id="upper-bound"),
        pytest.param(5, 5, 5, id="single-value-range"),
        pytest.param(2.5, 1, 3, id="float-inside"),
        pytest.param(Decimal("0.5"), 0, Fraction(1, 2), id="decimal-on-fraction-bound"),
        pytest.param(-5, float("-inf"), 0, id="negative-inf-bound"),
    ],
)
def test_assertion_is_between_passes_for_values_inside_the_range_including_the_bounds(
    actual: Number, lower: Number, upper: Number
) -> None:
    """
    The check passes if the value lies within the range, also on one of its bounds and across number types.

    Args:
        actual: A number inside the range or on one of its bounds.
        lower: The lower bound of the range.
        upper: The upper bound of the range.
    """
    NumberAssert(actual).is_between(lower, upper)


@pytest.mark.parametrize(
    ("actual", "lower", "upper"),
    [
        pytest.param(0, 1, 10, id="below"),
        pytest.param(11, 1, 10, id="above"),
        pytest.param(0.999, 1, 10, id="just-below"),
        pytest.param(10.001, 1, 10, id="just-above"),
        pytest.param(float("nan"), 1, 10, id="nan-actual"),
        pytest.param(Decimal("NaN"), 1, 10, id="decimal-nan-actual"),
        pytest.param(5, float("nan"), 10, id="nan-lower"),
        pytest.param(5, 1, Decimal("NaN"), id="decimal-nan-upper"),
    ],
)
def test_assertion_is_between_fails_for_values_outside_the_range(actual: Number, lower: Number, upper: Number) -> None:
    """
    The check fails if the value lies outside the range, or if the value or a bound is NaN.

    Args:
        actual: A number outside the range, or NaN.
        lower: The lower bound of the range, or NaN.
        upper: The upper bound of the range, or NaN.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_between(lower, upper)

    assert error_info.value.failure.check == f"to be between {lower!r} and {upper!r}"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert not error_info.value.failure.negated


def test_assertion_is_between_rejects_swapped_bounds() -> None:
    """A lower bound greater than the upper bound is a mistake in the test, not a failed check."""
    with pytest.raises(ValueError, match="lower bound"):
        NumberAssert(5).is_between(10, 1)


@pytest.mark.parametrize(
    ("actual", "lower", "upper"),
    [
        pytest.param(0, 1, 10, id="below"),
        pytest.param(11, 1, 10, id="above"),
        pytest.param(0.999, 1, 10, id="just-below"),
        pytest.param(10.001, 1, 10, id="just-above"),
        pytest.param(float("inf"), 1, 10, id="inf"),
    ],
)
def test_assertion_is_not_between_passes_for_values_outside_the_range(
    actual: Number, lower: Number, upper: Number
) -> None:
    """
    The check passes if the value lies below the lower or above the upper bound.

    Args:
        actual: A number outside the range.
        lower: The lower bound of the range.
        upper: The upper bound of the range.
    """
    NumberAssert(actual).is_not_between(lower, upper)


@pytest.mark.parametrize(
    ("actual", "lower", "upper"),
    [
        pytest.param(5, 1, 10, id="inside"),
        pytest.param(1, 1, 10, id="lower-bound"),
        pytest.param(10, 1, 10, id="upper-bound"),
        pytest.param(Decimal("0.5"), 0, Fraction(1, 2), id="decimal-on-fraction-bound"),
        pytest.param(float("nan"), 1, 10, id="nan-actual"),
        pytest.param(Decimal("NaN"), 1, 10, id="decimal-nan-actual"),
        pytest.param(5, float("nan"), 10, id="nan-lower"),
        pytest.param(5, 1, Decimal("NaN"), id="decimal-nan-upper"),
    ],
)
def test_assertion_is_not_between_fails_for_values_inside_the_range_including_the_bounds(
    actual: Number, lower: Number, upper: Number
) -> None:
    """
    The check fails if the value lies within the range or on one of its bounds, or if the value or a bound is NaN.

    Args:
        actual: A number inside the range or on one of its bounds, or NaN.
        lower: The lower bound of the range, or NaN.
        upper: The upper bound of the range, or NaN.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_not_between(lower, upper)

    assert error_info.value.failure.check == f"not to be between {lower!r} and {upper!r}"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.negated


def test_assertion_is_not_between_rejects_swapped_bounds() -> None:
    """A lower bound greater than the upper bound is a mistake in the test, not a failed check."""
    with pytest.raises(ValueError, match="lower bound"):
        NumberAssert(5).is_not_between(10, 1)


@pytest.mark.parametrize(
    ("actual", "lower", "upper"),
    [
        pytest.param(5, 1, 10, id="inside"),
        pytest.param(1.000001, 1, 10, id="just-above-lower-bound"),
        pytest.param(9.999999, 1, 10, id="just-below-upper-bound"),
        pytest.param(Fraction(1, 3), 0, Decimal("0.5"), id="fraction-and-decimal"),
    ],
)
def test_assertion_is_strictly_between_passes_for_values_inside_the_range(
    actual: Number, lower: Number, upper: Number
) -> None:
    """
    The check passes if the value lies within the range, even just next to one of its bounds.

    Args:
        actual: A number inside the range, but not on a bound.
        lower: The lower bound of the range.
        upper: The upper bound of the range.
    """
    NumberAssert(actual).is_strictly_between(lower, upper)


@pytest.mark.parametrize(
    ("actual", "lower", "upper"),
    [
        pytest.param(1, 1, 10, id="lower-bound"),
        pytest.param(10, 1, 10, id="upper-bound"),
        pytest.param(1.0, 1, 10, id="float-on-int-bound"),
        pytest.param(5, 5, 5, id="single-value-range"),
        pytest.param(0, 1, 10, id="below"),
        pytest.param(11, 1, 10, id="above"),
        pytest.param(float("nan"), 1, 10, id="nan-actual"),
        pytest.param(Decimal("NaN"), 1, 10, id="decimal-nan-actual"),
        pytest.param(5, float("nan"), 10, id="nan-lower"),
    ],
)
def test_assertion_is_strictly_between_fails_for_values_on_or_outside_the_bounds(
    actual: Number, lower: Number, upper: Number
) -> None:
    """
    The check fails if the value lies on a bound or outside the range, or if the value or a bound is NaN.

    Args:
        actual: A number on a bound or outside the range, or NaN.
        lower: The lower bound of the range, or NaN.
        upper: The upper bound of the range, or NaN.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_strictly_between(lower, upper)

    assert error_info.value.failure.check == f"to be strictly between {lower!r} and {upper!r}"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert not error_info.value.failure.negated


def test_assertion_is_strictly_between_rejects_swapped_bounds() -> None:
    """A lower bound greater than the upper bound is a mistake in the test, not a failed check."""
    with pytest.raises(ValueError, match="lower bound"):
        NumberAssert(5).is_strictly_between(10, 1)


@pytest.mark.parametrize(
    ("actual", "expected", "tolerance"),
    [
        pytest.param(0.1 + 0.2, 0.3, 1e-9, id="float-rounding"),
        pytest.param(10, 10, 0, id="equal-with-zero-tolerance"),
        pytest.param(10.5, 10, 0.5, id="on-the-tolerance"),
        pytest.param(9.5, 10, 0.5, id="on-the-tolerance-below"),
        pytest.param(Decimal("1.004"), 1, Decimal("0.005"), id="decimal"),
        pytest.param(Fraction(1, 3), 0.333, 0.001, id="fraction-and-float"),
        pytest.param(Decimal("0.3"), 0.3, 1e-9, id="decimal-and-float"),
        pytest.param(float("inf"), float("inf"), 1, id="equal-infs"),
        pytest.param(1, 100, float("inf"), id="infinite-tolerance"),
    ],
)
def test_assertion_is_close_to_passes_for_values_within_the_tolerance(
    actual: Number, expected: Number, tolerance: Number
) -> None:
    """
    The check passes if the distance is at most the tolerance, also exactly on it and across number types.

    Args:
        actual: A number close to the expected one.
        expected: The number to compare with.
        tolerance: The largest distance that passes.
    """
    NumberAssert(actual).is_close_to(expected, tolerance=tolerance)


@pytest.mark.parametrize(
    ("actual", "expected", "tolerance"),
    [
        pytest.param(0.1 + 0.2, 0.3, 0, id="float-rounding-with-zero-tolerance"),
        pytest.param(10.6, 10, 0.5, id="beyond-the-tolerance"),
        pytest.param(9.4, 10, 0.5, id="beyond-the-tolerance-below"),
        pytest.param(Decimal("1.006"), 1, Decimal("0.005"), id="decimal"),
        pytest.param(float("inf"), 10**100, 1, id="inf-and-big-int"),
        pytest.param(float("inf"), float("-inf"), 1, id="opposite-infs"),
        pytest.param(float("nan"), 0, 1, id="nan-actual"),
        pytest.param(Decimal("NaN"), 0, 1, id="decimal-nan-actual"),
        pytest.param(0, float("nan"), 1, id="nan-expected"),
    ],
)
def test_assertion_is_close_to_fails_for_values_beyond_the_tolerance(
    actual: Number, expected: Number, tolerance: Number
) -> None:
    """
    The check fails if the distance is greater than the tolerance, or if the value or the expected value is NaN.

    Args:
        actual: A number too far from the expected one, or NaN.
        expected: The number to compare with, or NaN.
        tolerance: The largest distance that passes.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_close_to(expected, tolerance=tolerance)

    assert error_info.value.failure.check == f"to be within {tolerance!r} of"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is expected
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    "tolerance",
    [
        pytest.param(-1, id="negative"),
        pytest.param(float("nan"), id="nan"),
        pytest.param(Decimal("NaN"), id="decimal-nan"),
    ],
)
def test_assertion_is_close_to_rejects_an_invalid_tolerance(tolerance: Number) -> None:
    """
    A negative or NaN tolerance is a mistake in the test, not a failed check.

    Args:
        tolerance: A negative or NaN tolerance.
    """
    with pytest.raises(ValueError, match="tolerance"):
        NumberAssert(1).is_close_to(1, tolerance=tolerance)


@pytest.mark.parametrize(
    ("actual", "expected", "tolerance"),
    [
        pytest.param(0.1 + 0.2, 0.3, 0, id="float-rounding-with-zero-tolerance"),
        pytest.param(10.6, 10, 0.5, id="beyond-the-tolerance"),
        pytest.param(9.4, 10, 0.5, id="beyond-the-tolerance-below"),
        pytest.param(Decimal("1.006"), 1, Decimal("0.005"), id="decimal"),
        pytest.param(float("inf"), 10**100, 1, id="inf-and-big-int"),
        pytest.param(float("inf"), float("-inf"), 1, id="opposite-infs"),
    ],
)
def test_assertion_is_not_close_to_passes_for_values_beyond_the_tolerance(
    actual: Number, expected: Number, tolerance: Number
) -> None:
    """
    The check passes if the distance is greater than the tolerance, also across number types.

    Args:
        actual: A number too far from the given one.
        expected: The number to compare with.
        tolerance: The largest distance that counts as close.
    """
    NumberAssert(actual).is_not_close_to(expected, tolerance=tolerance)


@pytest.mark.parametrize(
    ("actual", "expected", "tolerance"),
    [
        pytest.param(0.1 + 0.2, 0.3, 1e-9, id="float-rounding"),
        pytest.param(10, 10, 0, id="equal-with-zero-tolerance"),
        pytest.param(10.5, 10, 0.5, id="on-the-tolerance"),
        pytest.param(Decimal("0.3"), 0.3, 1e-9, id="decimal-and-float"),
        pytest.param(float("inf"), float("inf"), 1, id="equal-infs"),
        pytest.param(float("nan"), 0, 1, id="nan-actual"),
        pytest.param(Decimal("NaN"), 0, 1, id="decimal-nan-actual"),
        pytest.param(0, float("nan"), 1, id="nan-expected"),
        pytest.param(1, 100, float("inf"), id="infinite-tolerance"),
    ],
)
def test_assertion_is_not_close_to_fails_for_values_within_the_tolerance_and_nan(
    actual: Number, expected: Number, tolerance: Number
) -> None:
    """
    The check fails if the distance is at most the tolerance, or if the value or the given value is NaN.

    Args:
        actual: A number close to the given one, or NaN.
        expected: The number to compare with, or NaN.
        tolerance: The largest distance that counts as close.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_not_close_to(expected, tolerance=tolerance)

    assert error_info.value.failure.check == f"not to be within {tolerance!r} of"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is expected
    assert error_info.value.failure.negated


@pytest.mark.parametrize(
    "tolerance",
    [
        pytest.param(-1, id="negative"),
        pytest.param(float("nan"), id="nan"),
        pytest.param(Decimal("NaN"), id="decimal-nan"),
    ],
)
def test_assertion_is_not_close_to_rejects_an_invalid_tolerance(tolerance: Number) -> None:
    """
    A negative or NaN tolerance is a mistake in the test, not a failed check.

    Args:
        tolerance: A negative or NaN tolerance.
    """
    with pytest.raises(ValueError, match="tolerance"):
        NumberAssert(1).is_not_close_to(2, tolerance=tolerance)


@pytest.mark.parametrize(
    ("actual", "expected", "percent"),
    [
        pytest.param(105, 100, 5, id="on-the-limit-above"),
        pytest.param(95, 100, 5, id="on-the-limit-below"),
        pytest.param(100, 100, 0, id="equal-with-zero-percent"),
        pytest.param(Decimal("10.2"), 10, 2, id="decimal"),
        pytest.param(-103, -100, 5, id="negative-values"),
        pytest.param(0, 0, 10, id="both-zero"),
        pytest.param(1.1, 1, 10.0000001, id="float-percent"),
    ],
)
def test_assertion_is_within_percent_of_passes_for_values_within_the_percentage(
    actual: Number, expected: Number, percent: Number
) -> None:
    """
    The check passes if the distance is at most the percentage of the expected value, also exactly on the limit.

    Args:
        actual: A number close enough to the expected one.
        expected: The number to compare with.
        percent: The allowed distance in percent of the absolute expected value.
    """
    NumberAssert(actual).is_within_percent_of(expected, percent=percent)


@pytest.mark.parametrize(
    ("actual", "expected", "percent"),
    [
        pytest.param(106, 100, 5, id="beyond-the-limit-above"),
        pytest.param(94, 100, 5, id="beyond-the-limit-below"),
        pytest.param(101, 100, 0, id="different-with-zero-percent"),
        pytest.param(0.001, 0, 50, id="expected-zero"),
        pytest.param(103, -100, 5, id="opposite-sign"),
        pytest.param(float("inf"), 100, 5, id="inf"),
        pytest.param(float("nan"), 100, 5, id="nan-actual"),
        pytest.param(Decimal("NaN"), 100, 5, id="decimal-nan-actual"),
        pytest.param(100, float("nan"), 5, id="nan-expected"),
    ],
)
def test_assertion_is_within_percent_of_fails_for_values_beyond_the_percentage(
    actual: Number, expected: Number, percent: Number
) -> None:
    """
    The check fails if the distance is beyond the percentage, or if a value is NaN or infinite.

    Args:
        actual: A number too far from the expected one, NaN or infinite.
        expected: The number to compare with, or NaN.
        percent: The allowed distance in percent of the absolute expected value.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_within_percent_of(expected, percent=percent)

    assert error_info.value.failure.check == f"to be within {percent!r} percent of"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is expected
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    "percent",
    [
        pytest.param(-1, id="negative"),
        pytest.param(float("nan"), id="nan"),
        pytest.param(Decimal("NaN"), id="decimal-nan"),
        pytest.param(float("inf"), id="inf"),
    ],
)
def test_assertion_is_within_percent_of_rejects_an_invalid_percentage(percent: Number) -> None:
    """
    A negative, NaN or infinite percentage is a mistake in the test, not a failed check.

    Args:
        percent: A negative, NaN or infinite percentage.
    """
    with pytest.raises(ValueError, match="percent"):
        NumberAssert(100).is_within_percent_of(100, percent=percent)


@pytest.mark.parametrize(
    ("actual", "value"),
    [
        pytest.param(-5, 5, id="negative-int"),
        pytest.param(5, 5, id="positive-int"),
        pytest.param(-2.5, 2.5, id="float"),
        pytest.param(Decimal("-0.5"), Fraction(1, 2), id="decimal-and-fraction"),
        pytest.param(0, 0, id="zero"),
        pytest.param(-0.0, 0, id="negative-zero"),
        pytest.param(float("-inf"), float("inf"), id="negative-inf"),
    ],
)
def test_assertion_has_absolute_value_passes_for_matching_absolute_values(actual: Number, value: Number) -> None:
    """
    The check passes if the absolute value equals the given value, whatever the sign and across number types.

    Args:
        actual: A number whose absolute value matches the given one.
        value: The absolute value to compare with.
    """
    NumberAssert(actual).has_absolute_value(value)


@pytest.mark.parametrize(
    ("actual", "value"),
    [
        pytest.param(-5, -5, id="negative-expected-value"),
        pytest.param(-5, 4, id="different"),
        pytest.param(2.5, 2.4, id="float"),
        pytest.param(float("nan"), 0, id="nan-actual"),
        pytest.param(Decimal("NaN"), 0, id="decimal-nan-actual"),
    ],
)
def test_assertion_has_absolute_value_fails_for_other_absolute_values(actual: Number, value: Number) -> None:
    """
    The check fails if the absolute value differs, if the given value is negative, or if a value is NaN.

    Args:
        actual: A number whose absolute value does not match, or NaN.
        value: The absolute value to compare with, possibly negative.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).has_absolute_value(value)

    assert error_info.value.failure.check == "to have an absolute value of"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is value
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    ("actual", "value"),
    [
        pytest.param(-6, 5, id="negative-int"),
        pytest.param(6, 5, id="positive-int"),
        pytest.param(-2.5, 2, id="float"),
        pytest.param(Decimal("-0.51"), Fraction(1, 2), id="decimal-and-fraction"),
        pytest.param(float("-inf"), 10**100, id="negative-inf"),
    ],
)
def test_assertion_has_absolute_value_greater_than_passes_for_greater_absolute_values(
    actual: Number, value: Number
) -> None:
    """
    The check passes if the absolute value is greater than the given value, whatever the sign.

    Args:
        actual: A number whose absolute value is greater than the given one.
        value: The value to compare the absolute value with.
    """
    NumberAssert(actual).has_absolute_value_greater_than(value)


@pytest.mark.parametrize(
    ("actual", "value"),
    [
        pytest.param(-5, 5, id="equal"),
        pytest.param(4, 5, id="smaller"),
        pytest.param(-4.9, 5, id="smaller-negative"),
        pytest.param(0, 0, id="zero"),
        pytest.param(float("nan"), 0, id="nan-actual"),
        pytest.param(Decimal("NaN"), 0, id="decimal-nan-actual"),
        pytest.param(5, Decimal("NaN"), id="decimal-nan-value"),
    ],
)
def test_assertion_has_absolute_value_greater_than_fails_for_absolute_values_that_are_not_greater(
    actual: Number, value: Number
) -> None:
    """
    The check fails if the absolute value is equal to or smaller than the given value, or if a value is NaN.

    Args:
        actual: A number whose absolute value is not greater than the given one, or NaN.
        value: The value to compare the absolute value with.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).has_absolute_value_greater_than(value)

    assert error_info.value.failure.check == "to have an absolute value greater than"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is value
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    ("actual", "value"),
    [
        pytest.param(-4, 5, id="negative-int"),
        pytest.param(4, 5, id="positive-int"),
        pytest.param(-0.5, 1, id="float"),
        pytest.param(0, 1, id="zero"),
        pytest.param(Decimal("-0.49"), Fraction(1, 2), id="decimal-and-fraction"),
    ],
)
def test_assertion_has_absolute_value_less_than_passes_for_smaller_absolute_values(
    actual: Number, value: Number
) -> None:
    """
    The check passes if the absolute value is less than the given value, whatever the sign.

    Args:
        actual: A number whose absolute value is less than the given one.
        value: The value to compare the absolute value with.
    """
    NumberAssert(actual).has_absolute_value_less_than(value)


@pytest.mark.parametrize(
    ("actual", "value"),
    [
        pytest.param(-5, 5, id="equal"),
        pytest.param(6, 5, id="greater"),
        pytest.param(-5.1, 5, id="greater-negative"),
        pytest.param(float("-inf"), 10**100, id="negative-inf"),
        pytest.param(float("nan"), 1, id="nan-actual"),
        pytest.param(Decimal("NaN"), 1, id="decimal-nan-actual"),
        pytest.param(5, Decimal("NaN"), id="decimal-nan-value"),
    ],
)
def test_assertion_has_absolute_value_less_than_fails_for_absolute_values_that_are_not_smaller(
    actual: Number, value: Number
) -> None:
    """
    The check fails if the absolute value is equal to or greater than the given value, or if a value is NaN.

    Args:
        actual: A number whose absolute value is not less than the given one, or NaN.
        value: The value to compare the absolute value with.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).has_absolute_value_less_than(value)

    assert error_info.value.failure.check == "to have an absolute value less than"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is value
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(3, id="int"),
        pytest.param(0, id="zero"),
        pytest.param(-7, id="negative-int"),
        pytest.param(2.0, id="whole-float"),
        pytest.param(Decimal("4.00"), id="whole-decimal"),
        pytest.param(Fraction(6, 3), id="whole-fraction"),
        pytest.param(10**100, id="big-int"),
        pytest.param(Decimal("1E+30"), id="huge-decimal"),
        pytest.param(Decimal("12345678901234567890123456789"), id="decimal-beyond-precision"),
    ],
)
def test_assertion_is_whole_number_passes_for_whole_numbers(actual: Number) -> None:
    """
    The check passes for values without a fractional part, whatever their type and size.

    Args:
        actual: A whole number, also as `float`, `Decimal` or `Fraction`.
    """
    NumberAssert(actual).is_whole_number()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(2.5, id="float"),
        pytest.param(Decimal("4.01"), id="decimal"),
        pytest.param(Fraction(1, 3), id="fraction"),
        pytest.param(float("inf"), id="inf"),
        pytest.param(Decimal("Infinity"), id="decimal-inf"),
        pytest.param(float("nan"), id="nan"),
        pytest.param(Decimal("NaN"), id="decimal-nan"),
        pytest.param(Decimal("sNaN"), id="decimal-signaling-nan"),
        pytest.param(Decimal("12345678901234567890123456789.5"), id="decimal-beyond-precision"),
    ],
)
def test_assertion_is_whole_number_fails_for_numbers_with_a_fraction_part(actual: Number) -> None:
    """
    The check fails for values with a fractional part, and for NaN and infinite values.

    Args:
        actual: A number with a fractional part, NaN or infinite.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_whole_number()

    assert error_info.value.failure.check == "to be a whole number"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(0, id="zero"),
        pytest.param(2, id="int"),
        pytest.param(-4, id="negative-int"),
        pytest.param(6.0, id="whole-float"),
        pytest.param(Decimal("8"), id="decimal"),
        pytest.param(Fraction(10, 1), id="fraction"),
        pytest.param(Decimal("1E+30"), id="huge-decimal"),
    ],
)
def test_assertion_is_even_passes_for_even_numbers(actual: Number) -> None:
    """
    The check passes for even whole numbers, including zero and negative ones, whatever their type.

    Args:
        actual: An even whole number.
    """
    NumberAssert(actual).is_even()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(1, id="odd-int"),
        pytest.param(-3, id="negative-odd-int"),
        pytest.param(2.5, id="float"),
        pytest.param(Fraction(1, 2), id="fraction"),
        pytest.param(float("inf"), id="inf"),
        pytest.param(float("nan"), id="nan"),
        pytest.param(Decimal("NaN"), id="decimal-nan"),
        pytest.param(Decimal("sNaN"), id="decimal-signaling-nan"),
    ],
)
def test_assertion_is_even_fails_for_odd_numbers_and_numbers_with_a_fraction_part(actual: Number) -> None:
    """
    The check fails for odd numbers, for values with a fractional part, and for NaN and infinite values.

    Args:
        actual: An odd number, a number with a fractional part, NaN or infinite.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_even()

    assert error_info.value.failure.check == "to be even"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(1, id="int"),
        pytest.param(-3, id="negative-int"),
        pytest.param(5.0, id="whole-float"),
        pytest.param(Decimal("7"), id="decimal"),
        pytest.param(Fraction(9, 1), id="fraction"),
        pytest.param(Decimal("12345678901234567890123456789"), id="decimal-beyond-precision"),
    ],
)
def test_assertion_is_odd_passes_for_odd_numbers(actual: Number) -> None:
    """
    The check passes for odd whole numbers, including negative ones, whatever their type.

    Args:
        actual: An odd whole number.
    """
    NumberAssert(actual).is_odd()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(0, id="zero"),
        pytest.param(2, id="even-int"),
        pytest.param(-4, id="negative-even-int"),
        pytest.param(1.5, id="float"),
        pytest.param(Fraction(1, 3), id="fraction"),
        pytest.param(float("inf"), id="inf"),
        pytest.param(float("nan"), id="nan"),
        pytest.param(Decimal("NaN"), id="decimal-nan"),
        pytest.param(Decimal("sNaN"), id="decimal-signaling-nan"),
    ],
)
def test_assertion_is_odd_fails_for_even_numbers_and_numbers_with_a_fraction_part(actual: Number) -> None:
    """
    The check fails for even numbers, including zero, values with a fractional part, NaN and infinite values.

    Args:
        actual: An even number, a number with a fractional part, NaN or infinite.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_odd()

    assert error_info.value.failure.check == "to be odd"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    ("actual", "divisor"),
    [
        pytest.param(15, 5, id="int"),
        pytest.param(0, 7, id="zero"),
        pytest.param(-15, 5, id="negative-int"),
        pytest.param(15, -5, id="negative-divisor"),
        pytest.param(7.5, 2.5, id="floats"),
        pytest.param(Decimal("0.3"), Decimal("0.1"), id="decimals"),
        pytest.param(Fraction(3, 4), Fraction(1, 4), id="fractions"),
        pytest.param(10, 2.5, id="int-and-float"),
    ],
)
def test_assertion_is_multiple_of_passes_for_multiples(actual: Number, divisor: Number) -> None:
    """
    The check passes for exact multiples, including zero, negative values and mixed number types.

    Args:
        actual: A multiple of the divisor.
        divisor: The number to divide by.
    """
    NumberAssert(actual).is_multiple_of(divisor)


@pytest.mark.parametrize(
    ("actual", "divisor"),
    [
        pytest.param(14, 5, id="int"),
        pytest.param(0.3, 0.1, id="float-rounding"),
        pytest.param(Decimal("0.35"), Decimal("0.1"), id="decimals"),
        pytest.param(Fraction(1, 3), Fraction(1, 2), id="fractions"),
        pytest.param(float("inf"), 5, id="inf"),
        pytest.param(float("nan"), 5, id="nan"),
        pytest.param(Decimal("NaN"), 5, id="decimal-nan"),
    ],
)
def test_assertion_is_multiple_of_fails_for_values_that_are_not_multiples(actual: Number, divisor: Number) -> None:
    """
    The check fails for values that are not exact multiples, including `float` rounding, and for NaN and infinity.

    Args:
        actual: A number that is not a multiple of the divisor, NaN or infinite.
        divisor: The number to divide by.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_multiple_of(divisor)

    assert error_info.value.failure.check == f"to be a multiple of {divisor!r}"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    "divisor",
    [
        pytest.param(0, id="zero"),
        pytest.param(Decimal("0.00"), id="decimal-zero"),
        pytest.param(float("nan"), id="nan"),
        pytest.param(Decimal("NaN"), id="decimal-nan"),
        pytest.param(float("inf"), id="inf"),
    ],
)
def test_assertion_is_multiple_of_rejects_an_invalid_divisor(divisor: Number) -> None:
    """
    A divisor that is zero, NaN or infinite is a mistake in the test, not a failed check.

    Args:
        divisor: A divisor that is zero, NaN or infinite.
    """
    with pytest.raises(ValueError, match="divisor"):
        NumberAssert(10).is_multiple_of(divisor)


@pytest.mark.parametrize(
    ("actual", "divisor"),
    [
        pytest.param(14, 5, id="int"),
        pytest.param(0.3, 0.1, id="float-rounding"),
        pytest.param(Decimal("0.35"), Decimal("0.1"), id="decimals"),
        pytest.param(Fraction(1, 3), Fraction(1, 2), id="fractions"),
    ],
)
def test_assertion_is_not_multiple_of_passes_for_values_that_are_not_multiples(actual: Number, divisor: Number) -> None:
    """
    The check passes for values that are not exact multiples, including `float` rounding.

    Args:
        actual: A number that is not a multiple of the divisor.
        divisor: The number to divide by.
    """
    NumberAssert(actual).is_not_multiple_of(divisor)


@pytest.mark.parametrize(
    ("actual", "divisor"),
    [
        pytest.param(15, 5, id="int"),
        pytest.param(0, 7, id="zero"),
        pytest.param(-15, 5, id="negative-int"),
        pytest.param(Decimal("0.3"), Decimal("0.1"), id="decimals"),
        pytest.param(float("inf"), 5, id="inf"),
        pytest.param(float("nan"), 5, id="nan"),
        pytest.param(Decimal("NaN"), 5, id="decimal-nan"),
    ],
)
def test_assertion_is_not_multiple_of_fails_for_multiples_and_special_values(actual: Number, divisor: Number) -> None:
    """
    The check fails for exact multiples, including zero, and for NaN and infinite values.

    Args:
        actual: A multiple of the divisor, NaN or infinite.
        divisor: The number to divide by.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_not_multiple_of(divisor)

    assert error_info.value.failure.check == f"not to be a multiple of {divisor!r}"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.negated


@pytest.mark.parametrize(
    "divisor",
    [
        pytest.param(0, id="zero"),
        pytest.param(Decimal("0.00"), id="decimal-zero"),
        pytest.param(float("nan"), id="nan"),
        pytest.param(Decimal("NaN"), id="decimal-nan"),
        pytest.param(float("inf"), id="inf"),
    ],
)
def test_assertion_is_not_multiple_of_rejects_an_invalid_divisor(divisor: Number) -> None:
    """
    A divisor that is zero, NaN or infinite is a mistake in the test, not a failed check.

    Args:
        divisor: A divisor that is zero, NaN or infinite.
    """
    with pytest.raises(ValueError, match="divisor"):
        NumberAssert(10).is_not_multiple_of(divisor)


@pytest.mark.parametrize(
    ("actual", "base"),
    [
        pytest.param(8, 2, id="int"),
        pytest.param(1, 2, id="zeroth-power"),
        pytest.param(2, 2, id="first-power"),
        pytest.param(81, 3, id="base-three"),
        pytest.param(1024.0, 2, id="whole-float"),
        pytest.param(Decimal("1000"), 10, id="decimal"),
        pytest.param(2**100, 2, id="big-int"),
    ],
)
def test_assertion_is_power_of_passes_for_powers(actual: Number, base: int) -> None:
    """
    The check passes for whole-number powers of the base, including the zeroth power `1`, whatever the type.

    Args:
        actual: A power of the base.
        base: The base to check against.
    """
    NumberAssert(actual).is_power_of(base)


@pytest.mark.parametrize(
    ("actual", "base"),
    [
        pytest.param(6, 2, id="int"),
        pytest.param(0, 2, id="zero"),
        pytest.param(-8, 2, id="negative"),
        pytest.param(12, 3, id="base-three"),
        pytest.param(2.5, 2, id="float"),
        pytest.param(Fraction(1, 2), 2, id="fraction"),
        pytest.param(float("inf"), 2, id="inf"),
        pytest.param(float("nan"), 2, id="nan"),
    ],
)
def test_assertion_is_power_of_fails_for_values_that_are_not_powers(actual: Number, base: int) -> None:
    """
    The check fails for values that are not powers, for zero, negative and fractional values, NaN and infinity.

    Args:
        actual: A number that is not a power of the base, NaN or infinite.
        base: The base to check against.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_power_of(base)

    assert error_info.value.failure.check == f"to be a power of {base!r}"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    "base",
    [pytest.param(1, id="one"), pytest.param(0, id="zero"), pytest.param(-2, id="negative")],
)
def test_assertion_is_power_of_rejects_a_base_below_two(base: int) -> None:
    """
    A base below 2 is a mistake in the test, not a failed check.

    Args:
        base: A base below 2.
    """
    with pytest.raises(ValueError, match="base"):
        NumberAssert(8).is_power_of(base)


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(2, id="smallest-prime"),
        pytest.param(3, id="odd-prime"),
        pytest.param(97, id="int"),
        pytest.param(7.0, id="whole-float"),
        pytest.param(Decimal("13"), id="decimal"),
        pytest.param(Fraction(11, 1), id="fraction"),
        pytest.param(7919, id="bigger-prime"),
    ],
)
def test_assertion_is_prime_passes_for_prime_numbers(actual: Number) -> None:
    """
    The check passes for prime numbers, including the smallest prime 2, whatever their type.

    Args:
        actual: A prime number.
    """
    NumberAssert(actual).is_prime()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(0, id="zero"),
        pytest.param(1, id="one"),
        pytest.param(-7, id="negative"),
        pytest.param(4, id="even"),
        pytest.param(9, id="odd-composite"),
        pytest.param(91, id="composite"),
        pytest.param(2.5, id="float"),
        pytest.param(float("inf"), id="inf"),
        pytest.param(float("nan"), id="nan"),
        pytest.param(Decimal("NaN"), id="decimal-nan"),
        pytest.param(Decimal("sNaN"), id="decimal-signaling-nan"),
    ],
)
def test_assertion_is_prime_fails_for_other_numbers(actual: Number) -> None:
    """
    The check fails for composite numbers, 0, 1, negative and fractional values, NaN and infinity.

    Args:
        actual: A number that is not prime, NaN or infinite.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_prime()

    assert error_info.value.failure.check == "to be a prime number"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    ("actual", "places"),
    [
        pytest.param(3, 0, id="int"),
        pytest.param(Decimal("1.50"), 2, id="decimal-with-trailing-zero"),
        pytest.param(Decimal("10"), 0, id="whole-decimal"),
        pytest.param(1.5, 1, id="float"),
        pytest.param(0.25, 2, id="float-two-places"),
        pytest.param(1e-05, 5, id="small-float"),
        pytest.param(Fraction(1, 4), 2, id="terminating-fraction"),
        pytest.param(Fraction(1, 8), 3, id="fraction-three-places"),
    ],
)
def test_assertion_has_decimal_places_passes_for_values_with_the_number_of_places(actual: Number, places: int) -> None:
    """
    The check passes if the value has exactly the given number of places, counted according to its type.

    Args:
        actual: A number with the given number of decimal places.
        places: The number of decimal places.
    """
    NumberAssert(actual).has_decimal_places(places)


@pytest.mark.parametrize(
    ("actual", "places"),
    [
        pytest.param(Decimal("1.50"), 1, id="decimal-with-trailing-zero"),
        pytest.param(1.5, 2, id="float"),
        pytest.param(3, 1, id="int"),
        pytest.param(Fraction(1, 3), 2, id="repeating-fraction"),
        pytest.param(float("inf"), 0, id="inf"),
        pytest.param(float("nan"), 0, id="nan"),
        pytest.param(Decimal("NaN"), 0, id="decimal-nan"),
    ],
)
def test_assertion_has_decimal_places_fails_for_values_with_another_number_of_places(
    actual: Number, places: int
) -> None:
    """
    The check fails for another number of places, for repeating fractions, NaN and infinity.

    Args:
        actual: A number with another number of decimal places, NaN or infinite.
        places: The number of decimal places.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).has_decimal_places(places)

    assert error_info.value.failure.check == f"to have {places!r} decimal places"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert not error_info.value.failure.negated


def test_assertion_has_decimal_places_rejects_a_negative_number_of_places() -> None:
    """A negative number of decimal places is a mistake in the test, not a failed check."""
    with pytest.raises(ValueError, match="places"):
        NumberAssert(Decimal("1.5")).has_decimal_places(-1)


@pytest.mark.parametrize(
    ("actual", "places"),
    [
        pytest.param(3, 0, id="int"),
        pytest.param(3, 2, id="int-with-places"),
        pytest.param(Decimal("19.99"), 2, id="decimal-price"),
        pytest.param(Decimal("19.9"), 2, id="decimal-fewer-places"),
        pytest.param(0.5, 2, id="float"),
        pytest.param(Fraction(1, 4), 2, id="terminating-fraction"),
    ],
)
def test_assertion_has_at_most_decimal_places_passes_for_values_with_few_enough_places(
    actual: Number, places: int
) -> None:
    """
    The check passes if the value has the given number of places or fewer.

    Args:
        actual: A number with at most the given number of decimal places.
        places: The largest number of decimal places.
    """
    NumberAssert(actual).has_at_most_decimal_places(places)


@pytest.mark.parametrize(
    ("actual", "places"),
    [
        pytest.param(Decimal("19.999"), 2, id="decimal"),
        pytest.param(Decimal("1.50"), 1, id="decimal-with-trailing-zero"),
        pytest.param(0.125, 2, id="float"),
        pytest.param(Fraction(1, 3), 10, id="repeating-fraction"),
        pytest.param(float("inf"), 2, id="inf"),
        pytest.param(float("nan"), 2, id="nan"),
        pytest.param(Decimal("NaN"), 2, id="decimal-nan"),
    ],
)
def test_assertion_has_at_most_decimal_places_fails_for_values_with_too_many_places(
    actual: Number, places: int
) -> None:
    """
    The check fails for too many places, including trailing zeros of a `Decimal`, repeating fractions, NaN and infinity.

    Args:
        actual: A number with too many decimal places, NaN or infinite.
        places: The largest number of decimal places.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).has_at_most_decimal_places(places)

    assert error_info.value.failure.check == f"to have at most {places!r} decimal places"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert not error_info.value.failure.negated


def test_assertion_has_at_most_decimal_places_rejects_a_negative_number_of_places() -> None:
    """A negative number of decimal places is a mistake in the test, not a failed check."""
    with pytest.raises(ValueError, match="places"):
        NumberAssert(Decimal("1.5")).has_at_most_decimal_places(-1)


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(float("nan"), id="nan"),
        pytest.param(Decimal("NaN"), id="decimal-nan"),
        pytest.param(Decimal("sNaN"), id="decimal-signaling-nan"),
        pytest.param(float("inf") - float("inf"), id="computed-nan"),
    ],
)
def test_assertion_is_nan_passes_for_nan(actual: Number) -> None:
    """
    The check passes for every kind of NaN, also for a NaN that results from a calculation.

    Args:
        actual: A NaN value.
    """
    NumberAssert(actual).is_nan()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(0, id="zero"),
        pytest.param(1.5, id="float"),
        pytest.param(float("inf"), id="inf"),
        pytest.param(Decimal("Infinity"), id="decimal-inf"),
        pytest.param(Decimal(1), id="decimal"),
        pytest.param(Fraction(1, 2), id="fraction"),
    ],
)
def test_assertion_is_nan_fails_for_numbers(actual: Number) -> None:
    """
    The check fails for real numbers, including infinite ones.

    Args:
        actual: A number that is not NaN.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_nan()

    assert error_info.value.failure.check == "to be NaN"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(0, id="zero"),
        pytest.param(1.5, id="float"),
        pytest.param(float("inf"), id="inf"),
        pytest.param(Decimal("Infinity"), id="decimal-inf"),
        pytest.param(Decimal(1), id="decimal"),
        pytest.param(Fraction(1, 2), id="fraction"),
    ],
)
def test_assertion_is_not_nan_passes_for_numbers(actual: Number) -> None:
    """
    The check passes for real numbers, including infinite ones.

    Args:
        actual: A number that is not NaN.
    """
    NumberAssert(actual).is_not_nan()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(float("nan"), id="nan"),
        pytest.param(Decimal("NaN"), id="decimal-nan"),
        pytest.param(Decimal("sNaN"), id="decimal-signaling-nan"),
    ],
)
def test_assertion_is_not_nan_fails_for_nan(actual: Number) -> None:
    """
    The check fails for every kind of NaN.

    Args:
        actual: A NaN value.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_not_nan()

    assert error_info.value.failure.check == "not to be NaN"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.negated


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(float("inf"), id="inf"),
        pytest.param(float("-inf"), id="negative-inf"),
        pytest.param(Decimal("Infinity"), id="decimal-inf"),
        pytest.param(Decimal("-Infinity"), id="decimal-negative-inf"),
        pytest.param(1e308 * 10, id="overflowed-float"),
    ],
)
def test_assertion_is_infinite_passes_for_infinite_values(actual: Number) -> None:
    """
    The check passes for both signs of infinity, also for a `float` calculation that overflows.

    Args:
        actual: Positive or negative infinity.
    """
    NumberAssert(actual).is_infinite()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(0, id="zero"),
        pytest.param(10**1000, id="huge-int"),
        pytest.param(1.7976931348623157e308, id="largest-float"),
        pytest.param(Decimal("1e1000"), id="huge-decimal"),
        pytest.param(Fraction(1, 3), id="fraction"),
        pytest.param(float("nan"), id="nan"),
        pytest.param(Decimal("NaN"), id="decimal-nan"),
    ],
)
def test_assertion_is_infinite_fails_for_finite_values_and_nan(actual: Number) -> None:
    """
    The check fails for finite values, however large, and for NaN.

    Args:
        actual: A finite number or NaN.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_infinite()

    assert error_info.value.failure.check == "to be infinite"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(0, id="zero"),
        pytest.param(10**1000, id="huge-int"),
        pytest.param(1.7976931348623157e308, id="largest-float"),
        pytest.param(-2.5, id="float"),
        pytest.param(Decimal("1e1000"), id="huge-decimal"),
        pytest.param(Fraction(1, 3), id="fraction"),
    ],
)
def test_assertion_is_finite_passes_for_finite_values(actual: Number) -> None:
    """
    The check passes for finite values, however large, including the largest `float`.

    Args:
        actual: A finite number.
    """
    NumberAssert(actual).is_finite()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(float("inf"), id="inf"),
        pytest.param(float("-inf"), id="negative-inf"),
        pytest.param(Decimal("Infinity"), id="decimal-inf"),
        pytest.param(float("nan"), id="nan"),
        pytest.param(Decimal("NaN"), id="decimal-nan"),
        pytest.param(Decimal("sNaN"), id="decimal-signaling-nan"),
    ],
)
def test_assertion_is_finite_fails_for_infinite_values_and_nan(actual: Number) -> None:
    """
    The check fails for both signs of infinity and for every kind of NaN.

    Args:
        actual: An infinite value or NaN.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        NumberAssert(actual).is_finite()

    assert error_info.value.failure.check == "to be finite"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    "actual",
    [pytest.param(True, id="true"), pytest.param(False, id="false")],
)
def test_assert_that_gives_no_number_assertion_for_booleans(actual: bool) -> None:
    """
    `True` and `False` get a `BooleanAssert`, even though `bool` is a subclass of `int`.

    Args:
        actual: A boolean.
    """
    assert type(assert_that(actual)) is not NumberAssert
