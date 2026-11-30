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
