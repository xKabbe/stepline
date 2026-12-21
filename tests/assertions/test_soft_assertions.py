"""Tests for soft assertions, which collect failed checks inside a block and report them together at its end."""

import inspect
import os
from collections.abc import Callable
from dataclasses import dataclass

import pytest

from stepline import assert_that, soft_assertions
from stepline.assertions import ObjectAssert, StringAssert, UrlAssert, check, fail_check
from stepline.errors import AssertionFailedError, SoftAssertionsFailedError


def _line() -> int:
    """
    Return the line of the call, so that tests can name the lines of the checks below it.

    Returns:
        The line number of the caller.
    """
    return inspect.stack()[1].lineno


def _location(line: int) -> str:
    """
    Return the location of a line in this file, as soft assertions name it.

    Args:
        line: A line number in this file.

    Returns:
        The location as "path:line", with the path relative to the current directory.
    """
    return f"{os.path.relpath(__file__)}:{line}"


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


def test_block_without_failed_checks_raises_nothing() -> None:
    """A block whose checks all pass ends without an error."""
    with soft_assertions():
        assert_that(4).is_equal_to(4)
        assert_that("stepline").starts_with("step")


def test_block_without_checks_raises_nothing() -> None:
    """An empty block ends without an error."""
    with soft_assertions():
        pass


def test_single_failure_is_raised_as_without_the_block() -> None:
    """One failed check raises the usual error with the usual message, and names the line of its check as a note."""
    start = _line()

    def run_block() -> None:
        """Run the checks of the test inside a block of soft assertions."""
        with soft_assertions():
            assert_that(4).is_equal_to(5)

    with pytest.raises(AssertionFailedError) as error_info:
        run_block()

    assert type(error_info.value) is AssertionFailedError
    assert str(error_info.value) == "\n".join(["expected 4 to be equal to 5", "├─ expected  5", "╰─ actual    4"])
    assert error_info.value.__notes__ == [f"at {_location(start + 5)}"]


def test_several_failures_are_raised_together_with_their_locations() -> None:
    """Several failed checks are raised together at the end of the block, in order and with their lines."""
    start = _line()

    def run_block() -> None:
        """Run the checks of the test inside a block of soft assertions."""
        with soft_assertions():
            assert_that(4).is_equal_to(5)
            assert_that("stepline").starts_with("step")
            assert_that([1, 2, 3]).contains(4)

    with pytest.raises(SoftAssertionsFailedError) as error_info:
        run_block()

    assert [collected.failure.check for collected in error_info.value.failures] == ["to be equal to", "to contain"]
    assert [collected.location for collected in error_info.value.failures] == [
        _location(start + 5),
        _location(start + 7),
    ]
    assert error_info.value.checks == 3
    assert str(error_info.value).splitlines()[0] == "2 of 3 checks failed"


def test_checks_after_the_block_raise_at_once_again() -> None:
    """After the block, a failed check raises at once, as without soft assertions."""
    with soft_assertions():
        assert_that(4).is_equal_to(4)

    with pytest.raises(AssertionFailedError):
        assert_that(4).is_equal_to(5)


def test_chain_goes_on_after_a_failed_check() -> None:
    """A failed check returns the assertion itself, so the next check of the chain still runs."""

    def run_block() -> None:
        """Run the checks of the test inside a block of soft assertions."""
        with soft_assertions():
            assert_that(17).is_greater_than(18).is_less_than(10)

    with pytest.raises(SoftAssertionsFailedError) as error_info:
        run_block()

    assert [collected.failure.check for collected in error_info.value.failures] == [
        "to be greater than",
        "to be less than",
    ]


def test_passed_checks_are_counted() -> None:
    """Every check that ran counts, also the ones that passed, so the summary can say how many checks ran."""

    def run_block() -> None:
        """Run the checks of the test inside a block of soft assertions."""
        with soft_assertions():
            assert_that(4).is_equal_to(4).is_positive().is_even()
            assert_that(4).is_equal_to(5)
            assert_that(4).is_negative()

    with pytest.raises(SoftAssertionsFailedError) as error_info:
        run_block()

    assert error_info.value.checks == 5


def test_failed_custom_checks_are_collected() -> None:
    """Checks of a custom assertion class are collected and counted like the built-in ones."""
    start = _line()

    def run_block() -> None:
        """Run the checks of the test inside a block of soft assertions."""
        with soft_assertions():
            assert_that(Money(50, "EUR"), using=MoneyAssert).is_expensive().is_not_none()
            assert_that(Money(20, "EUR"), using=MoneyAssert).is_expensive()

    with pytest.raises(SoftAssertionsFailedError) as error_info:
        run_block()

    assert [collected.failure.check for collected in error_info.value.failures] == [
        "to be expensive",
        "to be expensive",
    ]
    assert [collected.location for collected in error_info.value.failures] == [
        _location(start + 5),
        _location(start + 6),
    ]
    assert error_info.value.checks == 3


def test_check_that_calls_another_check_counts_once() -> None:
    """A check that runs another check inside, as `value_at` runs `contains_key`, is counted and collected once."""

    def run_block() -> None:
        """Run the checks of the test inside a block of soft assertions."""
        with soft_assertions():
            assert_that({}).value_at("status", int)
            assert_that({"status": 200}).value_at("status", int).is_equal_to(201)

    with pytest.raises(SoftAssertionsFailedError) as error_info:
        run_block()

    assert [collected.failure.check for collected in error_info.value.failures] == [
        "to contain the key",
        "to be equal to",
    ]
    assert error_info.value.checks == 3


def test_check_that_calls_another_check_raises_at_once_outside_the_block() -> None:
    """Outside a block, a check that runs another check inside raises the failure of the inner check at once."""
    with pytest.raises(AssertionFailedError) as error_info:
        assert_that({}).value_at("status", int)

    assert error_info.value.failure.check == "to contain the key"


def test_checks_keep_their_name_and_docstring() -> None:
    """Wrapping a check keeps its name and docstring, which the API reference and the editor show."""
    check = ObjectAssert.is_equal_to

    assert check.__name__ == "is_equal_to"
    assert check.__doc__ is not None
    assert check.__doc__.strip().startswith("Check that the value is equal to")


@pytest.mark.parametrize(
    ("convert", "check"),
    [
        pytest.param(
            lambda: assert_that({}).value_at("email", str).ends_with("@example.com"),
            "to contain the key",
            id="value-at",
        ),
        pytest.param(
            lambda: assert_that(["apple"]).element_at(5, str).starts_with("a"),
            "to have an element at index 5",
            id="element-at",
        ),
        pytest.param(
            lambda: assert_that("not a url").as_url().has_scheme("https"),
            "to be a URL",
            id="as-url",
        ),
        pytest.param(
            lambda: assert_that("150 EUR", using=MoneyAssert).is_expensive(),
            "to be an instance of",
            id="using-with-a-value-of-another-type",
        ),
        pytest.param(
            lambda: assert_that({"total": "150 EUR"}).value_at("total", using=MoneyAssert).is_expensive(),
            "to be an instance of",
            id="value-at-using-with-a-value-of-another-type",
        ),
        pytest.param(
            lambda: assert_that({}).value_at("total", using=MoneyAssert).is_expensive(),
            "to contain the key",
            id="value-at-using-with-a-missing-key",
        ),
        pytest.param(
            lambda: assert_that(["150 EUR"]).element_at(0, using=MoneyAssert).is_expensive(),
            "to be an instance of",
            id="element-at-using-with-an-element-of-another-type",
        ),
    ],
)
def test_failed_conversion_skips_the_rest_of_its_chain(convert: Callable[[], object], check: str) -> None:
    """
    A failed conversion records its failure, and the checks after it in the chain neither run nor count.

    Args:
        convert: A chain with a conversion that fails and a check after it.
        check: The check of the failed conversion.
    """

    def run_block() -> None:
        """Run the checks of the test inside a block of soft assertions."""
        with soft_assertions():
            convert()

    with pytest.raises(AssertionFailedError) as error_info:
        run_block()

    assert type(error_info.value) is AssertionFailedError
    assert error_info.value.failure.check == check


@pytest.mark.parametrize(
    ("convert", "assertion_class"),
    [
        pytest.param(lambda: assert_that({}).value_at("email", str), StringAssert, id="value-at"),
        pytest.param(lambda: assert_that([]).element_at(0, object), ObjectAssert, id="element-at-with-object"),
        pytest.param(lambda: assert_that("not a url").as_url(), UrlAssert, id="as-url"),
        pytest.param(lambda: assert_that("150 EUR", using=MoneyAssert), MoneyAssert, id="using"),
        pytest.param(lambda: assert_that({}).value_at("total", using=MoneyAssert), MoneyAssert, id="value-at-using"),
        pytest.param(lambda: assert_that([]).element_at(0, using=MoneyAssert), MoneyAssert, id="element-at-using"),
    ],
)
def test_failed_conversion_returns_the_class_it_would_have_returned(
    convert: Callable[[], object], assertion_class: type[ObjectAssert[object]]
) -> None:
    """
    A failed conversion returns an assertion of the class it would have returned, so its checks can be chained.

    Args:
        convert: A conversion that fails.
        assertion_class: The class the conversion would have returned.
    """
    returned: list[object] = []

    def run_block() -> None:
        """Keep what the failed conversion returns."""
        with soft_assertions():
            returned.append(convert())

    with pytest.raises(AssertionFailedError):
        run_block()

    assert type(returned[0]) is assertion_class


def test_skipped_assertion_stays_skipped_after_the_block() -> None:
    """The assertion of a failed conversion does nothing even after the block, as it has no value to check."""
    skipped: list[StringAssert] = []

    def run_block() -> None:
        """Keep the assertion of a failed conversion for after the block."""
        with soft_assertions():
            skipped.append(assert_that({}).value_at("email", str))

    with pytest.raises(AssertionFailedError):
        run_block()

    assert skipped[0].ends_with("@example.com") is skipped[0]


def test_nested_block_joins_the_outer_block() -> None:
    """A block inside another one reports nothing at its end, and the outer block reports all failures once."""

    def run_block() -> None:
        """Run the checks of the test inside a block of soft assertions."""
        with soft_assertions():
            assert_that(4).is_equal_to(5)
            with soft_assertions():
                assert_that(4).is_negative()
            assert_that(4).is_odd()

    with pytest.raises(SoftAssertionsFailedError) as error_info:
        run_block()

    assert [collected.failure.check for collected in error_info.value.failures] == [
        "to be equal to",
        "to be negative",
        "to be odd",
    ]


def test_helper_with_its_own_block_joins_the_block_of_the_test() -> None:
    """A helper with a block of its own reports at its end when called alone, and joins the block of a caller."""

    def check_positive(value: int) -> None:
        """
        Check that the value is positive and even, with a block of its own.

        Args:
            value: The value to check.
        """
        with soft_assertions():
            assert_that(value).is_positive().is_even()

    with pytest.raises(SoftAssertionsFailedError) as alone:
        check_positive(-3)

    def run_block() -> None:
        """Run the checks of the test inside a block of soft assertions."""
        with soft_assertions():
            check_positive(-3)
            assert_that(4).is_equal_to(5)

    with pytest.raises(SoftAssertionsFailedError) as joined:
        run_block()

    assert alone.value.checks == 2
    assert joined.value.checks == 3


def test_other_exception_passes_through_with_the_failures_as_a_note() -> None:
    """An exception ends the block at once and passes through unchanged, with the failures collected so far."""
    start = _line()

    def run_block() -> None:
        """Run the checks of the test inside a block of soft assertions."""
        with soft_assertions():
            assert_that(4).is_equal_to(5)
            assert_that(4).is_positive()
            raise KeyError("email")

    with pytest.raises(KeyError) as error_info:
        run_block()

    assert error_info.value.args == ("email",)
    assert error_info.value.__notes__ == [
        "\n".join(
            [
                "1 of 2 checks failed before this error",
                "",
                f"[1] {_location(start + 5)}",
                "expected 4 to be equal to 5",
                "├─ expected  5",
                "╰─ actual    4",
            ]
        )
    ]


def test_other_exception_without_failures_passes_through_without_a_note() -> None:
    """An exception in a block without failed checks passes through without a note."""

    def run_block() -> None:
        """Run the checks of the test inside a block of soft assertions."""
        with soft_assertions():
            assert_that(4).is_equal_to(4)
            raise KeyError("email")

    with pytest.raises(KeyError) as error_info:
        run_block()

    assert not hasattr(error_info.value, "__notes__")


def test_decorator_collects_the_failures_of_the_function() -> None:
    """As a decorator, the block covers the whole function."""

    @soft_assertions()
    def check_order() -> None:
        """Check an order with two failing checks."""
        assert_that(4).is_equal_to(5)
        assert_that(4).is_negative()

    with pytest.raises(SoftAssertionsFailedError) as error_info:
        check_order()

    assert error_info.value.checks == 2


def test_decorator_uses_a_new_block_for_each_call() -> None:
    """Each call of a decorated function collects in a block of its own, so calls do not share their failures."""

    @soft_assertions()
    def check_value(value: int) -> None:
        """
        Check that the value is positive.

        Args:
            value: The value to check.
        """
        assert_that(value).is_positive()

    with pytest.raises(AssertionFailedError):
        check_value(-1)

    check_value(1)

    with pytest.raises(AssertionFailedError) as error_info:
        check_value(-2)

    assert type(error_info.value) is AssertionFailedError
    assert error_info.value.failure.actual == -2


def test_decorator_keeps_the_function_name_and_return_value() -> None:
    """The decorated function keeps its name and returns what the function returns."""

    @soft_assertions()
    def total() -> int:
        """
        Return a total.

        Returns:
            The total.
        """
        return 42

    assert total.__name__ == "total"
    assert total() == 42
