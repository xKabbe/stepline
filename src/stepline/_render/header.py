"""The stepline lines in the header of a test run."""

import platform
from datetime import date

import pytest

import stepline
from stepline._render.greetings import greeting_for


def build_header(today: date, greetings: bool) -> list[str]:
    """
    Build the stepline lines for the header of a test run.

    The first line shows the versions of stepline, Python and pytest. On special days, such as Christmas, New Year,
    Easter or the birthday of stepline, a second line with a greeting follows.

    Args:
        today: The current date, which decides about the greeting.
        greetings: Whether to show a greeting on special days.

    Returns:
        The header lines: the version line, followed by a greeting on special days.
    """
    header = f"├─ stepline {stepline.__version__} · Python {platform.python_version()} · pytest {pytest.__version__}"

    if not greetings:
        return [header]

    greeting = greeting_for(today=today)
    return [header, f"╰─ {greeting}"] if greeting else [header]
