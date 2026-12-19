"""Soft assertions: collect failed checks inside a block and report them together at its end."""

import functools
from collections.abc import Callable
from contextlib import ExitStack
from types import TracebackType
from typing import Self

from stepline._core.failure_collector import FailureCollector, collecting
from stepline._core.failure_message import format_collected_failures
from stepline.errors import AssertionFailedError, SoftAssertionsFailedError


class soft_assertions:
    """
    Collect every failed check inside the `with` block and report them together at its end.

    Inside the block, a failed check does not stop the test. The chain goes on with its next check, and the block
    goes on with its next line. At the end of the block, one failure is raised as without the block, with the line
    of its check as a note, and several failures are raised together. A block inside another one joins it, so all
    failures are reported once, at the end of the outermost block.

    It is a class so that pytest shows the line of the `with` statement and no frames of stepline when the block
    fails. The name is written in lower case, as it is used like a function. It also works as a decorator, so that
    `@soft_assertions()` collects the failures of a whole test function.

    Examples:
        ```python
        with soft_assertions():
            assert_that(response.status_code).is_equal_to(200)
            assert_that(response.json()).contains_entries({"status": "ok", "count": 3})
        ```

        ```python
        @soft_assertions()
        def test_order() -> None:
            assert_that(order.total).is_positive()
            assert_that(order.lines).is_not_empty()
        ```

    Raises:
        AssertionFailedError: At the end of the block, if one check inside it failed.
        SoftAssertionsFailedError: At the end of the block, if several checks inside it failed.
    """

    def __init__(self) -> None:
        self._stack = ExitStack()
        self._collector = FailureCollector()
        self._outermost = False

    def __call__[**P, R](self, function: Callable[P, R]) -> Callable[P, R]:
        """
        Use the block as a decorator, so that each call of the function collects its failures in a block of its own.

        Args:
            function: The function whose checks are collected, usually a test function.

        Returns:
            The function, wrapped in a new block for each call.
        """

        @functools.wraps(function)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            """
            Call the function inside a new block.

            Args:
                *args: The positional arguments of the function.
                **kwargs: The keyword arguments of the function.

            Returns:
                What the function returns.
            """
            __tracebackhide__ = True

            with type(self)():
                return function(*args, **kwargs)

        return wrapper

    def __enter__(self) -> Self:
        """
        Start collecting, or join the block that is already collecting.

        Returns:
            The block itself.
        """
        self._collector, self._outermost = self._stack.enter_context(collecting())
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """
        Stop collecting, and report the collected failures if this is the outermost block.

        A block inside another one reports nothing, as the outermost block reports all failures. If the block ended
        with another exception, the failures collected so far are added to it as a note, and it passes through
        unchanged, so its type and traceback stay as they are. Otherwise, one failure is raised as without the block,
        with the line of its check as a note, and several failures are raised together.

        Args:
            exc_type: The type of the exception that ended the block, or `None`.
            exc: The exception that ended the block, or `None`.
            traceback: The traceback of the exception, or `None`.

        Raises:
            AssertionFailedError: If one check inside the block failed.
            SoftAssertionsFailedError: If several checks inside the block failed.
        """
        __tracebackhide__ = True

        self._stack.close()

        if not self._outermost:
            return

        failures = self._collector.failures

        if exc is not None:
            if failures:
                exc.add_note(format_collected_failures(failures, checks=self._collector.checks, before_error=True))
            return

        if len(failures) == 1:
            error = AssertionFailedError(failures[0].failure)
            error.add_note(f"at {failures[0].location}")
            raise error
        if failures:
            raise SoftAssertionsFailedError(failures=failures, checks=self._collector.checks)
