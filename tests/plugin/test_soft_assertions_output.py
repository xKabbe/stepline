"""Tests for how pytest shows the failures collected by soft assertions."""

import pytest


@pytest.fixture(autouse=True)
def wide_terminal(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Set a wide terminal, so that pytest does not cut the message from the short test summary.

    Args:
        monkeypatch: Sets the width of the terminal.
    """
    monkeypatch.setenv("COLUMNS", "200")


def test_several_failures_point_at_the_block_and_list_each_failure(pytester: pytest.Pytester) -> None:
    """
    Several failures point at the line of the block, list each failure with its line and put the count in the summary.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
    """
    pytester.makepyfile(
        test_order="""
        from stepline import assert_that, soft_assertions

        def test_order() -> None:
            with soft_assertions():
                assert_that(4).is_equal_to(5)
                assert_that("stepline").starts_with("step")
                assert_that([1, 2, 3]).contains(4)
        """
    )

    result = pytester.runpytest()

    result.stdout.fnmatch_lines(
        [
            ">       with soft_assertions():",
            "E       stepline.errors.SoftAssertionsFailedError: 2 of 3 checks failed",
            "E       [1] test_order.py:5",
            "E       expected 4 to be equal to 5",
            "E       ├─ expected  5",
            "E       ╰─ actual    4",
            "E       [2] test_order.py:7",
            "E       expected [1, 2, 3] to contain 4",
            "test_order.py:4: SoftAssertionsFailedError",
            "FAILED test_order.py::test_order - stepline.errors.SoftAssertionsFailedError: 2 of 3 checks failed",
        ]
    )
    result.stdout.no_fnmatch_line("*_soft_assertions.py*")
    result.stdout.no_fnmatch_line("*contextlib*")
    result.assert_outcomes(failed=1)


def test_single_failure_is_shown_as_without_the_block_with_its_line(pytester: pytest.Pytester) -> None:
    """
    A single failure is shown with the usual message, and the line of its check follows as a note.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
    """
    pytester.makepyfile(
        test_status="""
        from stepline import assert_that, soft_assertions

        def test_status() -> None:
            with soft_assertions():
                assert_that(404, description="status code").is_equal_to(200)
        """
    )

    result = pytester.runpytest()

    result.stdout.fnmatch_lines(
        [
            ">       with soft_assertions():",
            "E       stepline.errors.AssertionFailedError: status code: expected 404 to be equal to 200",
            "E       ├─ expected  200",
            "E       ╰─ actual    404",
            "E       at test_status.py:5",
        ]
    )
    result.assert_outcomes(failed=1)


def test_decorated_test_points_at_its_call(pytester: pytest.Pytester) -> None:
    """
    A decorated function that fails is shown at the line that called it, without frames of stepline.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
    """
    pytester.makepyfile(
        test_helper="""
        from stepline import assert_that, soft_assertions

        @soft_assertions()
        def check_value(value: int) -> None:
            assert_that(value).is_positive()
            assert_that(value).is_even()

        def test_value() -> None:
            check_value(-3)
        """
    )

    result = pytester.runpytest()

    result.stdout.fnmatch_lines(
        [
            ">       check_value(-3)",
            "E       stepline.errors.SoftAssertionsFailedError: 2 of 2 checks failed",
        ]
    )
    result.stdout.no_fnmatch_line("*_soft_assertions.py*")
    result.stdout.no_fnmatch_line("*contextlib*")
    result.assert_outcomes(failed=1)


def test_other_exception_shows_the_collected_failures_as_a_note(pytester: pytest.Pytester) -> None:
    """
    An exception from the block is shown as usual, with the failures collected before it below.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
    """
    pytester.makepyfile(
        test_customer="""
        from stepline import assert_that, soft_assertions

        def test_customer() -> None:
            customer = {"name": "Ada"}
            with soft_assertions():
                assert_that(customer["name"]).is_equal_to("Grace")
                email = customer["email"]
        """
    )

    result = pytester.runpytest()

    result.stdout.fnmatch_lines(
        [
            ">*email = customer*",
            "E * KeyError: 'email'",
            "E * 1 of 1 check failed before this error",
            "E * [[]1] test_customer.py:6",
            "E * expected 'Ada' to be equal to 'Grace'",
        ]
    )
    result.assert_outcomes(failed=1)
