"""Tests for how pytest shows a failed stepline assertion."""

import pytest


def test_failed_assertion_shows_the_message_at_the_line_of_the_test(
    pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch
) -> None:
    """
    A failed assertion points at the line of the test, shows the full message and puts its headline in the summary.

    Stepline's own frames are hidden, so that the failure is shown right below the line that made it.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
        monkeypatch: Sets a wide terminal, so that pytest does not cut the message from the short test summary.
    """
    monkeypatch.setenv("COLUMNS", "200")
    pytester.makepyfile(
        test_status="""
        from stepline import assert_that

        def test_status() -> None:
            assert_that(404, description="status code").is_equal_to(200)
        """
    )

    result = pytester.runpytest()
    result.stdout.fnmatch_lines(
        [
            '> * assert_that(404, description="status code").is_equal_to(200)',
            "E * stepline.errors.AssertionFailedError: status code: expected 404 to be equal to 200",
            "E * ├─ expected  200",
            "E * ╰─ actual    404",
            "FAILED test_status.py::test_status - stepline.errors.AssertionFailedError: "
            "status code: expected 404 to be equal to 200",
        ]
    )
    result.stdout.no_fnmatch_line("*_object_assert.py*")
    result.assert_outcomes(failed=1)
