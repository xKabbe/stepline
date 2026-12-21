"""Structured pytest tests with steps, typed assertions, and test documentation."""

from importlib.metadata import version

from stepline.assertions._assert_that import assert_that
from stepline.assertions._check import check, fail_check
from stepline.assertions._soft_assertions import soft_assertions

__version__ = version("pytest-stepline")
__all__ = ["__version__", "assert_that", "check", "fail_check", "soft_assertions"]
