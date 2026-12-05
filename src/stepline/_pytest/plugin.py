"""pytest plugin that integrates stepline into every test run."""

from datetime import date

import pytest

from stepline._render.header import build_header


def pytest_addoption(parser: pytest.Parser) -> None:
    """
    Register the options of stepline.

    Args:
        parser: The pytest parser for command-line and ini options.
    """
    parser.addini(
        "stepline_greetings",
        help="Show a greeting on special days in the test session header.",
        type="bool",
        default=True,
    )


def pytest_report_header(config: pytest.Config) -> list[str]:
    """
    Add the stepline header lines to the start of a test run.

    Args:
        config: The pytest configuration object.

    Returns:
        The header lines shown below pytest's own session information.
    """
    greetings: bool = config.getini("stepline_greetings")
    return build_header(today=_today(), greetings=greetings)


def _today() -> date:
    """
    Return the current date, as a separate function so that tests can replace it.

    Returns:
        The current date.
    """
    return date.today()
