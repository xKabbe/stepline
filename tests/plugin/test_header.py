"""Tests for the stepline header line in a pytest run."""

from datetime import date

import pytest

CHRISTMAS = date(2026, 12, 24)


def test_header_line_is_shown(pytester: pytest.Pytester) -> None:
    """
    A test run shows the stepline header line with versions.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
    """
    pytester.makepyfile("def test_foo() -> None:\n  pass\n")

    result = pytester.runpytest()
    result.stdout.fnmatch_lines(["├─ stepline * · Python * · pytest *"])
    result.assert_outcomes(passed=1)


def test_greeting_is_shown_on_special_days(pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch) -> None:
    """
    On a special day, the header line is followed by a greeting.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
        monkeypatch: Replaces the current date with Christmas Eve.
    """
    monkeypatch.setattr("stepline._pytest.plugin._today", lambda: CHRISTMAS)
    pytester.makepyfile("def test_foo() -> None:\n  pass\n")

    result = pytester.runpytest()
    result.stdout.fnmatch_lines(
        ["├─ stepline * · Python * · pytest *", "╰─ 🎄 Merry Christmas! May all your tests be green. ✨"]
    )
    result.assert_outcomes(passed=1)


def test_greeting_can_be_turned_off_in_the_configuration(
    pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch
) -> None:
    """
    With `stepline_greetings = false`, a special day shows no greeting, and the option causes no warning.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
        monkeypatch: Replaces the current date with Christmas Eve.
    """
    monkeypatch.setattr("stepline._pytest.plugin._today", lambda: CHRISTMAS)
    pytester.makepyprojecttoml("[tool.pytest.ini_options]\nstepline_greetings = false\n")
    pytester.makepyfile("def test_foo() -> None:\n  pass\n")

    result = pytester.runpytest()
    result.stdout.fnmatch_lines(["├─ stepline * · Python * · pytest *"])
    result.stdout.no_fnmatch_line("╰─ *")
    result.assert_outcomes(passed=1)


def test_greeting_can_be_turned_off_for_a_single_run(
    pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch
) -> None:
    """
    With `-o stepline_greetings=false`, a special day shows no greeting for this run.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
        monkeypatch: Replaces the current date with Christmas Eve.
    """
    monkeypatch.setattr("stepline._pytest.plugin._today", lambda: CHRISTMAS)
    pytester.makepyfile("def test_foo() -> None:\n  pass\n")

    result = pytester.runpytest("-p", "no:stepline")
    result.stdout.no_fnmatch_line("╰─ *")
    result.assert_outcomes(passed=1)


def test_plugin_can_be_disabled(pytester: pytest.Pytester) -> None:
    """
    The plugin can be switched off with `-p no:stepline`.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
    """
    pytester.makepyfile("def test_foo() -> None:\n  pass\n")

    result = pytester.runpytest("-p", "no:stepline")
    result.stdout.no_fnmatch_line("├─ stepline *")
    result.assert_outcomes(passed=1)
