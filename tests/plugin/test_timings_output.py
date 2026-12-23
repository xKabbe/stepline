"""Tests for the summary of laps that the plugin shows at the end of a run."""

import json

import pytest

from stepline._core.timeline import Location, timing
from stepline._pytest.timings import _laps_from_data, _laps_to_data

TIMES = "\N{MULTIPLICATION SIGN}"
"""The sign behind the count of a lap, written as an escape, as it looks like an `x`."""

SLOW_TEST = """
import time

from stepline.performance import lap, skip_lap


def test_checkout() -> None:
    time.sleep(0.005)
    lap("seed")

    time.sleep(0.01)
    skip_lap()

    for _ in range(3):
        time.sleep(0.02)
        lap("checkout")
"""


@pytest.fixture(autouse=True)
def wide_terminal(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Set a wide terminal, so that pytest does not wrap the lines of the summary.

    Args:
        monkeypatch: Sets the width of the terminal.
    """
    monkeypatch.setenv("COLUMNS", "200")


def test_summary_shows_a_test_with_laps(pytester: pytest.Pytester) -> None:
    """
    A test with laps appears in a section of its own, with setup, call, teardown and its laps.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
    """
    pytester.makepyfile(test_shop=SLOW_TEST)

    result = pytester.runpytest()

    result.stdout.fnmatch_lines(
        [
            "*= stepline timings =*",
            "test_shop.py::test_checkout  * ms",
            "├─ setup  *",
            "├─ call  *",
            f"│  ├─ checkout  * ms  * %  *  3{TIMES}  avg * ms  max * ms  lines 11 → 15, 15 → 15",
            "│  ├─ seed  * ms  * %  *lines 6 → 8",
            "│  ╰─ untimed  * ms  * %*",
            "╰─ teardown  *",
        ]
    )
    result.assert_outcomes(passed=1)


def test_summary_is_left_out_without_laps(pytester: pytest.Pytester) -> None:
    """
    A run without laps has no section for timings, so the feature costs nothing until it is used.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
    """
    pytester.makepyfile(
        test_shop="""
        def test_checkout() -> None:
            assert True
        """
    )

    result = pytester.runpytest()

    result.stdout.no_fnmatch_line("*stepline timings*")
    result.assert_outcomes(passed=1)


def test_summary_leaves_out_tests_without_laps(pytester: pytest.Pytester) -> None:
    """
    Only tests that called `lap()` appear, also if other tests in the run did not.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
    """
    pytester.makepyfile(
        test_shop=SLOW_TEST
        + """

def test_without_laps() -> None:
    assert True
"""
    )

    result = pytester.runpytest()

    result.stdout.fnmatch_lines(["*= stepline timings =*", "test_shop.py::test_checkout  *"])
    result.stdout.no_fnmatch_line("test_shop.py::test_without_laps*")


def test_summary_shows_the_slowest_test_first(pytester: pytest.Pytester) -> None:
    """
    Tests are sorted by their duration, with an empty line between them.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
    """
    pytester.makepyfile(
        test_shop="""
        import time

        from stepline.performance import lap


        def test_fast() -> None:
            lap("fast")


        def test_slow() -> None:
            time.sleep(0.05)
            lap("slow")
        """
    )

    result = pytester.runpytest()

    result.stdout.fnmatch_lines(
        [
            "*= stepline timings =*",
            "test_shop.py::test_slow  *",
            "*",
            "*",
            "*",
            "*",
            "*",
            "",
            "test_shop.py::test_fast  *",
        ]
    )


def test_summary_shows_the_laps_of_a_failing_test(pytester: pytest.Pytester) -> None:
    """
    A failing test keeps its laps, as a slow test that fails is the one whose laps matter most.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
    """
    pytester.makepyfile(
        test_shop="""
        from stepline.performance import lap


        def test_checkout() -> None:
            lap("checkout")
            assert False
        """
    )

    result = pytester.runpytest()

    result.stdout.fnmatch_lines(["*= stepline timings =*", "test_shop.py::test_checkout  *", "│  ├─ checkout  *"])
    result.assert_outcomes(failed=1)


def test_summary_adds_up_laps_across_subtests(pytester: pytest.Pytester) -> None:
    """
    Laps in subtests book into the one timeline of the test, so they are added up over all subtests.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
    """
    pytester.makepyfile(
        test_shop="""
        import pytest

        from stepline.performance import lap


        def test_checkout(subtests: pytest.Subtests) -> None:
            for number in range(4):
                with subtests.test(number=number):
                    lap("checkout")
                    assert number != 2
        """
    )

    result = pytester.runpytest()

    result.stdout.fnmatch_lines(
        ["*= stepline timings =*", "test_shop.py::test_checkout  *", f"│  ├─ checkout  *  4{TIMES}  *"]
    )


def test_summary_names_the_files_of_laps_in_helpers(pytester: pytest.Pytester) -> None:
    """
    A lap in a helper shows its ranges below it, with the files relative to the root of the project.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
    """
    pytester.makepyfile(
        shop_helpers="""
        from stepline.performance import lap


        def delete_orders() -> None:
            lap("delete")
        """,
        test_shop="""
        from shop_helpers import delete_orders


        def test_checkout() -> None:
            delete_orders()
        """,
    )

    result = pytester.runpytest()

    result.stdout.fnmatch_lines(["│  ├─ delete  *", "│  │    test_shop.py:4 → shop_helpers.py:5"])


def test_summary_works_for_items_without_a_test_function(pytester: pytest.Pytester) -> None:
    """
    Doctests have no test function, so they run without a timeline and without a summary.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
    """
    pytester.makepyfile(
        shop='''
        def total() -> int:
            """
            >>> total()
            3
            """
            return 3
        '''
    )

    result = pytester.runpytest("--doctest-modules")

    result.stdout.no_fnmatch_line("*stepline timings*")
    result.assert_outcomes(passed=1)


def test_junit_xml_report_has_no_laps(pytester: pytest.Pytester) -> None:
    """
    The laps travel in an attribute of the report, not in the user properties, so CI reports stay clean.

    Args:
        pytester: The pytest pytester object to run pytest in isolation/temp directory.
    """
    pytester.makepyfile(test_shop=SLOW_TEST)

    result = pytester.runpytest("--junitxml=report.xml")

    result.assert_outcomes(passed=1)
    report = (pytester.path / "report.xml").read_text()
    assert "<property" not in report
    assert "checkout" not in report.replace("test_checkout", "")


def test_laps_survive_the_way_to_the_main_process() -> None:
    """The data of the laps holds only plain values, so pytest-xdist can send them as JSON to the main process."""
    start = Location(file="/project/test_shop.py", line=4)

    with timing(start) as timeline:
        timeline.lap("seed", Location(file="/project/test_shop.py", line=6))
        timeline.lap("checkout", Location(file="/project/helpers.py", line=9))

    data = json.loads(json.dumps(_laps_to_data(timeline)))

    assert _laps_from_data(data) == (start, timeline.duration, timeline.laps)
