"""Tests for the stepline lines in the header of a test run."""

import platform
from datetime import date

import pytest

import stepline
from stepline._render.header import build_header

VERSION_LINE = f"├─ stepline {stepline.__version__} · Python {platform.python_version()} · pytest {pytest.__version__}"
CHRISTMAS = date(2026, 12, 24)
ORDINARY_DAY = date(2026, 11, 30)


def test_shows_the_versions_of_stepline_python_and_pytest() -> None:
    """The first line names the versions in use, so that a test run shows what it ran with."""
    assert build_header(today=ORDINARY_DAY, greetings=True)[0] == VERSION_LINE


def test_has_only_the_version_line_on_ordinary_days() -> None:
    """On an ordinary day, the header has a single line."""
    assert build_header(today=ORDINARY_DAY, greetings=True) == [VERSION_LINE]


def test_adds_the_greeting_as_second_line_on_special_days() -> None:
    """On a special day, the greeting follows as a second line that closes the tree."""
    assert build_header(today=CHRISTMAS, greetings=True) == [
        VERSION_LINE,
        "╰─ 🎄 Merry Christmas! May all your tests be green. ✨",
    ]


def test_has_only_the_version_line_with_greetings_turned_off() -> None:
    """With greetings turned off, a special day has no greeting either."""
    assert build_header(today=CHRISTMAS, greetings=False) == [VERSION_LINE]
