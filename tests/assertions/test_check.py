"""Tests for `@check` and `fail_check`, with which custom assertion classes write their own checks."""

import inspect
from dataclasses import dataclass

import pytest

from stepline._core.failure import NotSet
from stepline.assertions import ObjectAssert, check, fail_check
from stepline.assertions._check import is_check
from stepline.errors import AssertionFailedError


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

    @check
    def has_currency(self, expected: str) -> None:
        """
        Check that the amount is in the given currency.

        Args:
            expected: The currency that the amount must have.
        """
        if self.actual.currency != expected:
            fail_check("to have the currency", expected=expected, found=self.actual.currency)

    @check
    def is_not_free(self) -> None:
        """Check that the amount is not 0."""
        if self.actual.amount == 0:
            fail_check("not to be free", expected=0, negated=True)

    @check
    def is_at_least(self, minimum: int, *, currency: str) -> None:
        """
        Check that the amount is at least the minimum in the given currency.

        Args:
            minimum: The smallest amount that passes.
            currency: The currency of the minimum.
        """
        if self.actual.currency != currency or self.actual.amount < minimum:
            fail_check("to be at least", expected=Money(minimum, currency))


def test_check_returns_the_assertion_for_chaining() -> None:
    """A passing check returns the assertion itself, so that further checks can be chained."""
    assertion = MoneyAssert(Money(150, "EUR"))

    assert assertion.is_expensive() is assertion
    assert assertion.has_currency("EUR").is_expensive().is_not_none() is assertion


def test_check_passes_positional_and_keyword_arguments_to_the_method() -> None:
    """The arguments of the call reach the method, positional and keyword ones."""
    MoneyAssert(Money(150, "EUR")).is_at_least(100, currency="EUR")

    with pytest.raises(AssertionFailedError) as error_info:
        MoneyAssert(Money(150, "EUR")).is_at_least(200, currency="EUR")

    assert error_info.value.failure.expected == Money(200, "EUR")


def test_check_keeps_the_name_and_docstring_of_the_method() -> None:
    """The check keeps the name and docstring of the method, for the API reference and error messages."""
    assert MoneyAssert.has_currency.__name__ == "has_currency"
    assert MoneyAssert.has_currency.__qualname__ == "MoneyAssert.has_currency"
    assert str(inspect.getdoc(MoneyAssert.has_currency)).startswith("Check that the amount is in the given currency.")


def test_check_turns_fail_check_into_a_failure_of_the_assertion() -> None:
    """A call of `fail_check` fails with the value and the description of the assertion."""
    actual = Money(150, "USD")

    with pytest.raises(AssertionFailedError) as error_info:
        MoneyAssert(actual, description="price").has_currency("EUR")

    assert error_info.value.failure.check == "to have the currency"
    assert error_info.value.failure.actual == actual
    assert error_info.value.failure.expected == "EUR"
    assert error_info.value.failure.found == "USD"
    assert error_info.value.failure.description == "price"
    assert not error_info.value.failure.negated
    assert error_info.value.failure.details == {}


def test_check_leaves_out_what_fail_check_does_not_get() -> None:
    """Without `expected` and `found`, the failure has neither, and the details are kept in order."""
    with pytest.raises(AssertionFailedError) as error_info:
        MoneyAssert(Money(50, "EUR")).is_expensive()

    assert error_info.value.failure.check == "to be expensive"
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.description is None
    assert error_info.value.failure.details == {"limit": 100}


def test_check_passes_on_a_negated_failure() -> None:
    """A negated failure keeps its flag."""
    with pytest.raises(AssertionFailedError) as error_info:
        MoneyAssert(Money(0, "EUR")).is_not_free()

    assert error_info.value.failure.check == "not to be free"
    assert error_info.value.failure.expected == 0
    assert error_info.value.failure.negated


def test_check_fails_without_the_internal_exception_as_its_context() -> None:
    """The failure does not carry the exception of `fail_check`, so pytest shows no "During handling" part."""
    with pytest.raises(AssertionFailedError) as error_info:
        MoneyAssert(Money(50, "EUR")).is_expensive()

    assert error_info.value.__context__ is None
    assert error_info.value.__cause__ is None


def test_check_passes_on_other_errors_of_the_method() -> None:
    """An error raised by the method is passed on unchanged, as it is a mistake in the check."""

    class BrokenAssert(ObjectAssert[Money]):
        """An assertion class with a check that raises an error."""

        @check
        def is_broken(self) -> None:
            """
            Raise an error for every value.

            Raises:
                RuntimeError: Always.
            """
            raise RuntimeError("broken check")

    with pytest.raises(RuntimeError, match="broken check"):
        BrokenAssert(Money(1, "EUR")).is_broken()


@pytest.mark.parametrize(
    ("result", "type_name"),
    [
        pytest.param(True, "bool", id="bool"),
        pytest.param(0, "int", id="falsy-int"),
        pytest.param("", "str", id="empty-string"),
    ],
)
def test_check_rejects_a_method_that_returns_a_value(result: object, type_name: str) -> None:
    """
    A method that returns anything other than `None` raises a `TypeError` with its name and the found type.

    Args:
        result: The value that the method returns.
        type_name: The name of the type of the value, as the error message names it.
    """

    class ReturningAssert(ObjectAssert[Money]):
        """An assertion class with a check that returns a value."""

        @check
        def returns_a_value(self) -> None:
            """Return the value of the test, against the contract of `@check`."""
            return result  # ty: ignore[invalid-explicit-return]

    with pytest.raises(TypeError) as error_info:
        ReturningAssert(Money(1, "EUR")).returns_a_value()

    assert str(error_info.value) == (
        f"test_check_rejects_a_method_that_returns_a_value.<locals>.ReturningAssert.returns_a_value() "
        f"is marked with @check and must return None, not {type_name}"
    )


def test_check_rejects_a_method_that_returns_the_assertion() -> None:
    """A leftover `return self` raises a `TypeError` as well, as the decorator already returns the assertion."""

    class SelfReturningAssert(ObjectAssert[Money]):
        """An assertion class with a check that returns the assertion itself."""

        @check
        def returns_self(self) -> None:
            """Return the assertion, as checks without `@check` do."""
            return self  # ty: ignore[invalid-explicit-return]

    with pytest.raises(TypeError, match="must return None, not SelfReturningAssert"):
        SelfReturningAssert(Money(1, "EUR")).returns_self()


def test_fail_check_outside_a_check_says_so() -> None:
    """`fail_check` outside a method marked with `@check` raises an error that names the mistake."""
    with pytest.raises(Exception, match=r"fail_check\(\) must be called inside a method marked with @check"):
        fail_check("to be expensive")


def test_is_check_is_true_for_methods_marked_with_check() -> None:
    """A method marked with `@check` is recognized as a check, and the method itself is not."""

    def is_free(self: MoneyAssert) -> None:
        """
        Check that the amount is 0.

        Args:
            self: The assertion the check runs on.
        """

    assert is_check(check(is_free))
    assert not is_check(is_free)


@pytest.mark.parametrize(
    "value",
    [
        pytest.param(ObjectAssert.is_equal_to, id="built-in-check"),
        pytest.param(len, id="function"),
        pytest.param(fail_check, id="fail-check"),
    ],
)
def test_is_check_is_false_for_other_values(value: object) -> None:
    """
    Functions that are not marked with `@check` are not recognized as checks.

    Args:
        value: A function that is not marked with `@check`.
    """
    assert not is_check(value)
