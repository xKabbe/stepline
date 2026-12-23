"""Laps, which book the time since the previous lap of the running test under a name, like a stopwatch."""

import inspect
from types import FrameType

from stepline._core.timeline import Location, current_timeline


def lap(name: str) -> None:
    """
    Book the time since the previous lap of the running test under a name.

    The first lap measures from the start of the test. Laps with the same name are added up, so a lap in a loop shows
    its count, average and slowest run in the summary at the end of the run. A test that calls `lap()` is measured and
    shown without any option. Outside a test, `lap()` does nothing.

    Laps are meant for finding out where a slow test spends its time, like a log statement that is removed again.

    Examples:
        ```python
        products = catalog.seed(count=20)
        lap("seed catalog")

        for customer in customers:
            order = shop.checkout(customer)
            lap("checkout")
            shop.delete_orders(customer)
            lap("cleanup")
        ```

    Args:
        name: The name to book the time under, such as "checkout".
    """
    timeline = current_timeline()
    if timeline is None:
        return

    frame = inspect.currentframe()
    timeline.lap(name, _caller_location(frame.f_back if frame is not None else None))


def skip_lap() -> None:
    """
    Start a new lap without booking the time since the previous one.

    The time before it is shown as "untimed", for parts of a test that are not of interest, such as waiting for a
    search index. Outside a test, `skip_lap()` does nothing.

    Examples:
        ```python
        shop.wait_until_indexed(products)
        skip_lap()

        order = shop.checkout(customer)
        lap("checkout")
        ```
    """
    timeline = current_timeline()
    if timeline is None:
        return

    frame = inspect.currentframe()
    timeline.skip_lap(_caller_location(frame.f_back if frame is not None else None))


def _caller_location(frame: FrameType | None) -> Location:
    """
    Return the place in the code that a frame is at, for the start or the end of a lap.

    Args:
        frame: The frame of the code that called `lap()` or `skip_lap()`, or `None` if Python gives no frames.

    Returns:
        The full path of the file and the line of the frame, or `<unknown>` and line 0 without a frame.
    """
    if frame is None:
        return Location(file="<unknown>", line=0)

    return Location(file=frame.f_code.co_filename, line=frame.f_lineno)
