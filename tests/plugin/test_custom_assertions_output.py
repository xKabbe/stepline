"""Tests for how pytest shows the failures of custom assertion classes."""

import pytest

MONEY_ASSERT = """
from dataclasses import dataclass

from stepline import assert_that
from stepline.assertions import ObjectAssert, check, fail_check


@dataclass
class Money:
    amount: int
    currency: str


class MoneyAssert(ObjectAssert[Money]):
    @check
    def is_expensive(self) -> None:
        if self.actual.amount <= 100:
            fail_check("to be expensive", details={"limit": 100})
"""


@pytest.fixture(autouse=True)
def wide_terminal(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Set a wide terminal, so that pytest does not cut the message from the short test summary.

    Args:
        monkeypatch: Sets the width of the terminal.
    """
    monkeypatch.setenv("COLUMNS", "200")


def test_failed_custom_check_points_at_the_line_of_the_test(pytester: pytest.Pytester) -> None:
    """
    A failed custom check shows the usual message at the line of the test, without the frames of the check.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
    """
    pytester.makepyfile(
        test_order=MONEY_ASSERT
        + """

def test_order() -> None:
    assert_that(Money(50, "EUR"), using=MoneyAssert, description="total").is_expensive()
"""
    )

    result = pytester.runpytest()

    result.stdout.fnmatch_lines(
        [
            '>       assert_that(Money(50, "EUR"), using=MoneyAssert, description="total").is_expensive()',
            "E   *AssertionFailedError: total: expected Money(amount=50, currency='EUR') to be expensive",
            "E       ╰─ limit  100",
            "test_order.py:*: AssertionFailedError",
        ]
    )
    result.stdout.no_fnmatch_line("*fail_check(*")
    result.stdout.no_fnmatch_line("*_check.py*")
    result.stdout.no_fnmatch_line("*During handling*")
    result.stdout.no_fnmatch_line("*_CheckFailed*")
    result.assert_outcomes(failed=1)


def test_value_of_another_type_points_at_the_line_of_the_test(pytester: pytest.Pytester) -> None:
    """
    A value of another type than the class is bound to fails at the line of the test, without stepline's frames.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
    """
    pytester.makepyfile(
        test_order=MONEY_ASSERT
        + """

def test_order() -> None:
    assert_that({"total": "150 EUR"}, description="order").value_at("total", using=MoneyAssert).is_expensive()
"""
    )

    result = pytester.runpytest()

    result.stdout.fnmatch_lines(
        [
            '>   *.value_at("total", using=MoneyAssert).is_expensive()',
            "E   *AssertionFailedError: order[[]'total'[]]: expected '150 EUR' to be an instance of Money",
            "E       ├─ expected  Money",
            "E       ╰─ actual    str",
            "test_order.py:*: AssertionFailedError",
        ]
    )
    result.stdout.no_fnmatch_line("*_object_assert.py*")
    result.stdout.no_fnmatch_line("*_mapping_assert.py*")
    result.stdout.no_fnmatch_line("*_assert_that.py*")
    result.assert_outcomes(failed=1)


def test_fail_check_outside_a_check_points_at_the_method(pytester: pytest.Pytester) -> None:
    """
    `fail_check` in a method without `@check` shows the mistake and the line of the method, not of `fail_check`.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
    """
    pytester.makepyfile(
        test_order="""
        from stepline.assertions import fail_check


        def is_expensive() -> None:
            fail_check("to be expensive")


        def test_order() -> None:
            is_expensive()
        """
    )

    result = pytester.runpytest()

    result.stdout.fnmatch_lines(
        [
            '>       fail_check("to be expensive")',
            "E   *_CheckFailed: fail_check() must be called inside a method marked with @check",
            "test_order.py:5: _CheckFailed",
        ]
    )
    result.stdout.no_fnmatch_line("*raise _CheckFailed*")
    result.assert_outcomes(failed=1)
