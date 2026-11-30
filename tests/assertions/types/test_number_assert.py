"""Tests for the assertions for numbers."""

from decimal import Decimal
from fractions import Fraction

import pytest

from stepline._core.failure import NotSet
from stepline.assertions import NumberAssert, ObjectAssert
from stepline.errors import AssertionFailedError

type Number = int | float | Decimal | Fraction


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
