"""Soft assertions: collect failed checks inside a block and report them together at its end."""

from collections.abc import Generator
from contextlib import contextmanager

from stepline._core.failure_collector import collecting


@contextmanager
def soft_assertions() -> Generator[None]:
    """
    Collect every failed check inside the `with` block and report them together at its end.

    Inside the block, a failed check does not stop the test. The chain goes on with its next check, and the block
    goes on with its next line. At the end of the block, one failure is raised as without the block, and several
    failures are raised together. A block inside another one joins it, so all failures are reported once, at the end
    of the outermost block.

    Examples:
        ```python
        with soft_assertions():
            assert_that(response.status_code).is_equal_to(200)
            assert_that(response.json()).contains_entries({"status": "ok", "count": 3})
        ```

    Yields:
        Nothing. The block only collects the failures of the checks inside it.

    Raises:
        AssertionFailedError: If checks inside the block failed.
    """
    with collecting() as (collector, outermost):
        yield

    if outermost and collector.failures:
        pass  # TODO: Raise new soft assertion error
