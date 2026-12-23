"""Tests for the summary of the laps of a test, drawn as a tree with durations, shares and bars."""

from pathlib import Path

import pytest

from stepline._core.timeline import LapSummary, Location
from stepline._render.timings import (
    Line,
    build_timings,
    format_bar,
    format_duration,
    format_ranges,
    format_share,
    plain,
)

ROOT = Path("/project")
TEST_FILE = "/project/tests/test_shop.py"
HELPER_FILE = "/project/tests/helpers/shop.py"

MS = 1_000_000

TIMES = "\N{MULTIPLICATION SIGN}"
"""The sign behind the count of a lap, written as an escape, as it looks like an `x`."""


def _at(line: int, file: str = TEST_FILE) -> Location:
    """
    Create a place in a file, for the ranges of laps.

    Args:
        line: The line of the place.
        file: The file of the place, the test file by default.

    Returns:
        The place.
    """
    return Location(file=file, line=line)


def _summary(name: str, total: int, *, count: int = 1, slowest: int | None = None, ranges: tuple = ()) -> LapSummary:
    """
    Create a summary of laps, with a range in the test file if none is given.

    Args:
        name: The name of the laps.
        total: Their total duration.
        count: How often the lap ran.
        slowest: The longest run, the total divided by the count if not given.
        ranges: The ranges of the lap.

    Returns:
        The summary.
    """
    return LapSummary(
        name=name,
        total=total,
        count=count,
        slowest=slowest if slowest is not None else total // count,
        ranges=ranges or ((_at(10), _at(12)),),
    )


def _lines(lines: list[Line]) -> list[str]:
    """
    Return the text of every line, without colors.

    Args:
        lines: The lines with their pieces.

    Returns:
        The text of each line.
    """
    return [plain(line) for line in lines]


def _markup_of(line: Line, text: str) -> tuple[str, ...]:
    """
    Return the colors of the first piece of a line with the given text.

    Args:
        line: The line with its pieces.
        text: The text of the piece.

    Returns:
        The colors and styles of the piece.
    """
    return next(markup for piece, markup in line if piece == text)


@pytest.mark.parametrize(
    ("nanoseconds", "expected"),
    [
        pytest.param(1_734_000_000, "1.73 s", id="seconds"),
        pytest.param(12_000_000_000, "12.00 s", id="many-seconds"),
        pytest.param(205_400_000, "205 ms", id="milliseconds"),
        pytest.param(157_000, "157 µs", id="microseconds"),
        pytest.param(0, "0 µs", id="zero"),
        pytest.param(999_600_000, "1.00 s", id="milliseconds-rounded-to-a-second"),
        pytest.param(999_600, "1 ms", id="microseconds-rounded-to-a-millisecond"),
        pytest.param(999_400_000, "999 ms", id="just-below-a-second"),
    ],
)
def test_format_duration_picks_the_unit_by_the_rounded_value(nanoseconds: int, expected: str) -> None:
    """
    A duration gets the unit that fits its size, and a value that rounds up to the next unit takes that unit.

    Args:
        nanoseconds: The duration.
        expected: The formatted duration.
    """
    assert format_duration(nanoseconds) == expected


@pytest.mark.parametrize(
    ("part", "whole", "expected"),
    [
        pytest.param(41, 100, "41 %", id="share"),
        pytest.param(100, 100, "100 %", id="whole"),
        pytest.param(1, 1_000, "<1 %", id="small-part"),
        pytest.param(0, 100, "0 %", id="no-part"),
        pytest.param(10, 0, "0 %", id="empty-whole"),
    ],
)
def test_format_share_rounds_and_marks_small_parts(part: int, whole: int, expected: str) -> None:
    """
    A share is rounded to a whole percent, and a part above 0 that rounds to 0 shows as `<1 %`.

    Args:
        part: The duration of the part.
        whole: The duration of the whole.
        expected: The formatted share.
    """
    assert format_share(part, whole) == expected


@pytest.mark.parametrize(
    ("part", "whole", "expected"),
    [
        pytest.param(100, 100, "█" * 16, id="full"),
        pytest.param(50, 100, "█" * 8, id="half"),
        pytest.param(41, 100, "██████▌", id="partial-block"),
        pytest.param(1, 1_000, "", id="below-an-eighth"),
        pytest.param(0, 100, "", id="no-part"),
        pytest.param(10, 0, "", id="empty-whole"),
        pytest.param(150, 100, "█" * 16, id="more-than-the-whole"),
    ],
)
def test_format_bar_draws_the_share_in_eighths_of_a_character(part: int, whole: int, expected: str) -> None:
    """
    A bar is 16 characters for the whole, ends in a partly filled block, and never grows beyond the whole.

    Args:
        part: The duration of the part.
        whole: The duration of the whole.
        expected: The bar.
    """
    assert format_bar(part, whole) == expected


def test_format_bar_takes_another_width() -> None:
    """The length of a full bar can be changed."""
    assert format_bar(1, 1, width=4) == "████"


@pytest.mark.parametrize(
    ("ranges", "expected"),
    [
        pytest.param(((_at(87), _at(90)),), "lines 87 → 90", id="test-file"),
        pytest.param(((_at(79), _at(85)), (_at(90), _at(85))), "lines 79 → 85, 90 → 85", id="several-in-test-file"),
        pytest.param(
            ((_at(57, HELPER_FILE), _at(59, HELPER_FILE)),),
            "tests/helpers/shop.py:57 → 59",
            id="other-file",
        ),
        pytest.param(
            ((_at(87), _at(57, HELPER_FILE)),),
            "tests/test_shop.py:87 → tests/helpers/shop.py:57",
            id="across-files",
        ),
        pytest.param(
            ((_at(79), _at(85)), (_at(57, HELPER_FILE), _at(85))),
            "tests/test_shop.py:79 → 85, tests/helpers/shop.py:57 → tests/test_shop.py:85",
            id="mixed-names-every-file",
        ),
        pytest.param(
            ((_at(3, "/elsewhere/conftest.py"), _at(4, "/elsewhere/conftest.py")),),
            "/elsewhere/conftest.py:3 → 4",
            id="outside-the-project",
        ),
    ],
)
def test_format_ranges_names_files_only_when_needed(ranges: tuple, expected: str) -> None:
    """
    Ranges in the test file show only lines, and as soon as one range leaves it, every range names its files.

    Args:
        ranges: The pairs of start and end of a lap.
        expected: The formatted ranges.
    """
    assert format_ranges(ranges, test_file=TEST_FILE, root=ROOT) == expected


def test_plain_joins_the_text_of_all_pieces() -> None:
    """The text of a line is its pieces without colors."""
    assert plain([("├─ ", ("light",)), ("setup", ("cyan",)), ("  ", ())]) == "├─ setup  "


def test_build_timings_draws_the_test_as_a_tree() -> None:
    """The tree shows setup, call and teardown, the laps by duration and the untimed rest, aligned in columns."""
    laps = [
        _summary("seed catalog", 200 * MS, ranges=((_at(70), _at(73)),)),
        _summary("checkout", 400 * MS, count=8, slowest=52 * MS, ranges=((_at(79), _at(85)), (_at(90), _at(85)))),
        _summary("cleanup", 680 * MS, count=8, slowest=120 * MS, ranges=((_at(87), _at(90)),)),
    ]

    lines = build_timings(
        "tests/test_shop.py::test_checkout",
        setup=300 * MS,
        call=1_500 * MS,
        teardown=200 * MS,
        laps=laps,
        test_file=TEST_FILE,
        root=ROOT,
    )

    assert _lines(lines) == [
        "tests/test_shop.py::test_checkout  2.00 s",
        "├─ setup     300 ms  15 %  ██▍",
        "├─ call      1.50 s  75 %  ████████████",
        f"│  ├─ cleanup       680 ms  45 %  ███████▎          8{TIMES}  avg 85 ms  max 120 ms  lines 87 → 90",
        f"│  ├─ checkout      400 ms  27 %  ████▎             8{TIMES}  avg 50 ms  max  52 ms  lines 79 → 85, 90 → 85",
        "│  ├─ seed catalog  200 ms  13 %  ██▏                                          lines 70 → 73",
        "│  ╰─ untimed       220 ms  15 %  ██▍",
        "╰─ teardown  200 ms  10 %  █▋",
    ]


def test_build_timings_puts_ranges_with_other_files_on_lines_of_their_own() -> None:
    """A lap in a helper shows its ranges below it, one per line, so that long paths do not widen the columns."""
    laps = [
        _summary(
            "select orders",
            90 * MS,
            count=3,
            ranges=((_at(9), _at(8, HELPER_FILE)), (_at(12), _at(8, HELPER_FILE))),
        ),
        _summary("prepare", 50 * MS, ranges=((_at(7), _at(9)),)),
    ]

    lines = build_timings(
        "tests/test_shop.py::test_helper",
        setup=0,
        call=200 * MS,
        teardown=0,
        laps=laps,
        test_file=TEST_FILE,
        root=ROOT,
    )

    assert _lines(lines)[3:6] == [
        f"│  ├─ select orders  90 ms  45 %  ███████▎          3{TIMES}  avg 30 ms  max 30 ms",
        "│  │    tests/test_shop.py:9 → tests/helpers/shop.py:8",
        "│  │    tests/test_shop.py:12 → tests/helpers/shop.py:8",
    ]
    assert (
        _lines(lines)[6] == "│  ├─ prepare        50 ms  25 %  ████                                        lines 7 → 9"
    )


def test_build_timings_shows_no_untimed_rest_below_zero() -> None:
    """If the laps add up to more than the call, as with rounding, the untimed rest is 0 and not negative."""
    lines = build_timings(
        "tests/test_shop.py::test_checkout",
        setup=0,
        call=100,
        teardown=0,
        laps=[_summary("checkout", 150)],
        test_file=TEST_FILE,
        root=ROOT,
    )

    assert _lines(lines)[-2] == "│  ╰─ untimed   0 µs    0 %"


def test_build_timings_keeps_the_order_of_laps_with_the_same_duration() -> None:
    """Laps with the same duration stay in the order in which they first occurred."""
    lines = build_timings(
        "tests/test_shop.py::test_checkout",
        setup=0,
        call=300 * MS,
        teardown=0,
        laps=[_summary("login", 100 * MS), _summary("seed", 100 * MS)],
        test_file=TEST_FILE,
        root=ROOT,
    )

    assert [line.split()[2] for line in _lines(lines)[3:5]] == ["login", "seed"]


@pytest.mark.parametrize(
    ("total", "color"),
    [
        pytest.param(60 * MS, "red", id="from-half-of-the-call"),
        pytest.param(30 * MS, "yellow", id="from-a-quarter-of-the-call"),
        pytest.param(10 * MS, "green", id="below-a-quarter"),
    ],
)
def test_build_timings_colors_laps_by_their_share(total: int, color: str) -> None:
    """
    The duration, the share and the bar of a lap take the color of its share of the call.

    Args:
        total: The duration of the lap, of a call of 100 ms.
        color: The color of the lap.
    """
    lines = build_timings(
        "tests/test_shop.py::test_checkout",
        setup=0,
        call=100 * MS,
        teardown=0,
        laps=[_summary("checkout", total)],
        test_file=TEST_FILE,
        root=ROOT,
    )

    assert _markup_of(lines[3], format_duration(total)) == (color,)
    assert _markup_of(lines[3], format_share(total, 100 * MS)) == (color,)
    assert _markup_of(lines[3], format_bar(total, 100 * MS)) == (color,)


@pytest.mark.parametrize(
    ("setup", "teardown", "setup_color", "teardown_color"),
    [
        pytest.param(60 * MS, 10 * MS, ("red",), (), id="slow-setup"),
        pytest.param(10 * MS, 60 * MS, (), ("red",), id="slow-teardown"),
        pytest.param(10 * MS, 10 * MS, (), (), id="fast-fixtures"),
    ],
)
def test_build_timings_shows_a_slow_setup_or_teardown_in_red(
    setup: int, teardown: int, setup_color: tuple[str, ...], teardown_color: tuple[str, ...]
) -> None:
    """
    A setup or teardown that takes at least half of the test is red, as a slow fixture, and stays calm otherwise.

    Args:
        setup: The duration of the setup.
        teardown: The duration of the teardown.
        setup_color: The color of the duration of the setup.
        teardown_color: The color of the duration of the teardown.
    """
    lines = build_timings(
        "tests/test_shop.py::test_checkout",
        setup=setup,
        call=30 * MS,
        teardown=teardown,
        laps=[_summary("checkout", 30 * MS)],
        test_file=TEST_FILE,
        root=ROOT,
    )

    assert _markup_of(lines[1], format_duration(setup)) == setup_color
    assert _markup_of(lines[-1], format_duration(teardown)) == teardown_color


def test_build_timings_never_shows_the_call_in_red() -> None:
    """The call usually takes most of a test, so it is never red."""
    lines = build_timings(
        "tests/test_shop.py::test_checkout",
        setup=0,
        call=100 * MS,
        teardown=0,
        laps=[_summary("checkout", 100 * MS)],
        test_file=TEST_FILE,
        root=ROOT,
    )

    assert _markup_of(lines[2], "100 ms") == ()


def test_build_timings_dims_the_untimed_rest_and_the_branches() -> None:
    """The untimed rest is not a lap, and the branches only give the shape, so both are dimmed."""
    lines = build_timings(
        "tests/test_shop.py::test_checkout",
        setup=0,
        call=100 * MS,
        teardown=0,
        laps=[_summary("checkout", 60 * MS)],
        test_file=TEST_FILE,
        root=ROOT,
    )

    assert {markup for text, markup in lines[4] if text.strip()} == {("light",)}
    assert _markup_of(lines[1], "├─ ") == ("light",)


def test_build_timings_shows_the_count_of_repeated_laps_in_purple() -> None:
    """The count of a lap that ran more than once stands out, so that repeated laps are found quickly."""
    lines = build_timings(
        "tests/test_shop.py::test_checkout",
        setup=0,
        call=100 * MS,
        teardown=0,
        laps=[_summary("checkout", 60 * MS, count=3)],
        test_file=TEST_FILE,
        root=ROOT,
    )

    assert _markup_of(lines[3], f"3{TIMES}") == ("purple",)


def test_build_timings_shows_the_header_in_bold() -> None:
    """The first line of a test is bold, so that the start of each test stands out."""
    lines = build_timings(
        "tests/test_shop.py::test_checkout",
        setup=0,
        call=100 * MS,
        teardown=0,
        laps=[_summary("checkout", 60 * MS)],
        test_file=TEST_FILE,
        root=ROOT,
    )

    assert _markup_of(lines[0], "tests/test_shop.py::test_checkout") == ("bold",)
