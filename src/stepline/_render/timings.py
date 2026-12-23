"""The summary of the laps of a test, drawn as a tree with durations, shares and bars."""

from collections.abc import Sequence
from pathlib import Path

from stepline._core.timeline import LapSummary, Location

_PARTIAL_BLOCKS = ("", "▏", "▎", "▍", "▌", "▋", "▊", "▉")
"""The blocks for the last, partly filled character of a bar, by eighths."""

_BAR_WIDTH = 16
"""The length of a bar for 100 %, in characters."""

type _Row = tuple[str, ...]
"""The cells of one line of the tree, before they are aligned in columns."""


def format_duration(nanoseconds: int) -> str:
    """
    Format a duration with the unit that fits its size.

    The unit is chosen by the rounded value, so that 999.6 ms become `1.00 s` and not `1000 ms`.

    Examples:
        ```python
        format_duration(1_734_000_000)  # "1.73 s"
        format_duration(205_400_000)  # "205 ms"
        format_duration(157_000)  # "157 µs"
        ```

    Args:
        nanoseconds: The duration in nanoseconds.

    Returns:
        The duration in seconds with two decimals from 1 s on, else in whole milliseconds from 1 ms on, else in whole
        microseconds.
    """
    if round(nanoseconds / 1_000_000) >= 1_000:
        return f"{nanoseconds / 1_000_000_000:.2f} s"

    if round(nanoseconds / 1_000) >= 1_000:
        return f"{round(nanoseconds / 1_000_000)} ms"

    return f"{round(nanoseconds / 1_000)} µs"


def format_share(part: int, whole: int) -> str:
    """
    Format the share of a part in a whole as a percentage.

    A part above 0 that rounds to 0 % is shown as `<1 %`, so that a short lap does not look as if it took no time.

    Args:
        part: The duration of the part.
        whole: The duration of the whole.

    Returns:
        The rounded percentage, such as `41 %`, `<1 %` for a small part, or `0 %` for no part or an empty whole.
    """
    if part <= 0 or whole <= 0:
        return "0 %"

    share = round(part * 100 / whole)
    return "<1 %" if share < 1 else f"{share} %"


def format_bar(part: int, whole: int, *, width: int = _BAR_WIDTH) -> str:
    """
    Draw the share of a part in a whole as a bar of block characters, in steps of an eighth of a character.

    Args:
        part: The duration of the part.
        whole: The duration of the whole.
        width: The length of the bar for 100 %, in characters.

    Returns:
        The bar, without padding. Empty for no part or an empty whole.
    """
    if part <= 0 or whole <= 0:
        return ""

    eighths = round(min(part / whole, 1) * width * 8)
    full, rest = divmod(eighths, 8)
    return "█" * full + _PARTIAL_BLOCKS[rest]


def format_ranges(ranges: Sequence[tuple[Location, Location]], *, test_file: str, root: Path) -> str:
    """
    Format the parts of the code that a lap measured, from its previous mark to the lap.

    If every range lies in the file of the test, only the lines are shown, as `lines 80 → 86, 91 → 86`. Otherwise
    every range names its files, so that no number is left without a file: once for a range within one file, as
    `helpers/shop.py:57 → 59`, and at both ends for a range across files.

    Args:
        ranges: The pairs of start and end of the lap, in the order they first occurred.
        test_file: The file of the test, whose lines need no file name.
        root: The root of the project, which paths are shown relative to.

    Returns:
        The ranges, separated by commas.
    """
    if all(start.file == test_file and end.file == test_file for start, end in ranges):
        return "lines " + ", ".join(f"{start.line} → {end.line}" for start, end in ranges)

    return ", ".join(_format_range(start, end, root=root) for start, end in ranges)


def build_timings(
    nodeid: str,
    *,
    setup: int,
    call: int,
    teardown: int,
    laps: Sequence[LapSummary],
    test_file: str,
    root: Path,
) -> list[str]:
    """
    Build the tree of the timings of a test: its setup, call and teardown, and the laps inside the call.

    Laps are sorted by their total duration, followed by "untimed" for the part of the call that no lap covers.
    Count, average and slowest run are shown for laps that ran more than once. The shares of the laps refer to the
    call, the others to the whole test, so every level adds up to 100 %.

    Args:
        nodeid: The id of the test, shown in the first line.
        setup: The duration of the setup, in nanoseconds.
        call: The duration of the call, in nanoseconds.
        teardown: The duration of the teardown, in nanoseconds.
        laps: The laps of the test, added up by name.
        test_file: The file of the test, whose lines need no file name.
        root: The root of the project, which paths are shown relative to.

    Returns:
        The lines of the tree, without a trailing empty line.
    """
    total = setup + call + teardown
    untimed = max(call - sum(lap.total for lap in laps), 0)

    lap_rows = [_lap_row(lap, call=call, test_file=test_file, root=root) for lap in _by_duration(laps)]
    lap_rows.append(_phase_row("untimed", untimed, whole=call))

    phase_lines = _align([_phase_row(name, duration, whole=total) for name, duration in _phases(setup, call, teardown)])
    lap_lines = _align(lap_rows)

    lines = [f"{nodeid}  {format_duration(total)}"]
    lines.append(f"├─ {phase_lines[0]}")
    lines.append(f"├─ {phase_lines[1]}")
    lines.extend(f"│  {_branch(index, len(lap_lines))} {line}" for index, line in enumerate(lap_lines))
    lines.append(f"╰─ {phase_lines[2]}")
    return lines


def _phases(setup: int, call: int, teardown: int) -> list[tuple[str, int]]:
    """
    Return the phases of a test with their durations, in the order they run.

    Args:
        setup: The duration of the setup.
        call: The duration of the call.
        teardown: The duration of the teardown.

    Returns:
        The name and the duration of each phase.
    """
    return [("setup", setup), ("call", call), ("teardown", teardown)]


def _by_duration(laps: Sequence[LapSummary]) -> list[LapSummary]:
    """
    Sort laps by their total duration, the longest first, and keep the order of laps with the same duration.

    Args:
        laps: The laps to sort.

    Returns:
        The sorted laps.
    """
    return sorted(laps, key=lambda lap: lap.total, reverse=True)


def _phase_row(name: str, duration: int, *, whole: int) -> _Row:
    """
    Build the cells of a line without count, average, slowest run and ranges.

    Args:
        name: The name of the line, such as "setup" or "untimed".
        duration: The duration of the line.
        whole: The duration that the share refers to.

    Returns:
        The cells of the line.
    """
    return (name, format_duration(duration), format_share(duration, whole), format_bar(duration, whole))


def _lap_row(lap: LapSummary, *, call: int, test_file: str, root: Path) -> _Row:
    """
    Build the cells of the line of a lap.

    Args:
        lap: The lap, added up by name.
        call: The duration of the call, which the share refers to.
        test_file: The file of the test, whose lines need no file name.
        root: The root of the project, which paths are shown relative to.

    Returns:
        The cells of the line, with empty cells for count, average and slowest run if the lap ran once.
    """
    repeated = lap.count > 1

    return (
        *_phase_row(lap.name, lap.total, whole=call),
        f"{lap.count}\N{MULTIPLICATION SIGN}" if repeated else "",
        f"avg {format_duration(lap.average)}" if repeated else "",
        f"max {format_duration(lap.slowest)}" if repeated else "",
        format_ranges(lap.ranges, test_file=test_file, root=root),
    )


def _align(rows: Sequence[_Row]) -> list[str]:
    """
    Align the cells of lines in columns, the names and bars to the left and the numbers to the right.

    Rows may have fewer cells than others, such as "untimed" without ranges. Their missing cells are left out at the
    end of the line, so that no line ends with spaces.

    Args:
        rows: The cells of each line.

    Returns:
        The aligned lines.
    """
    columns = max(len(row) for row in rows)
    widths = [max((len(row[column]) for row in rows if column < len(row)), default=0) for column in range(columns)]

    lines = []
    for row in rows:
        cells = [_pad(cell, width=widths[column], column=column) for column, cell in enumerate(row)]
        lines.append("  ".join(cells).rstrip())
    return lines


def _pad(cell: str, *, width: int, column: int) -> str:
    """
    Pad a cell to the width of its column.

    Args:
        cell: The text of the cell.
        width: The width of the column.
        column: The position of the column. The name, the bar and the ranges are aligned to the left, everything else
            to the right.

    Returns:
        The padded cell.
    """
    bar_width = max(width, _BAR_WIDTH)
    if column == 3:
        return cell.ljust(bar_width)
    if column in {0, 7}:
        return cell.ljust(width)
    return _pad_number(cell, width=width)


def _pad_number(cell: str, *, width: int) -> str:
    """
    Pad a cell with a number to the right, with its label such as "avg" kept at the left.

    Args:
        cell: The text of the cell, such as `205 ms` or `avg 89 ms`.
        width: The width of the column.

    Returns:
        The padded cell, such as `avg  9 ms` for a column whose widest cell is `avg 89 ms`.
    """
    label, separator, number = cell.partition(" ")
    if label in {"avg", "max"}:
        return f"{label}{separator}{number.rjust(width - len(label) - 1)}"
    return cell.rjust(width)


def _branch(index: int, count: int) -> str:
    """
    Return the branch of a line in the tree.

    Args:
        index: The position of the line on its level.
        count: The number of lines on its level.

    Returns:
        `╰─` for the last line, else `├─`.
    """
    return "╰─" if index == count - 1 else "├─"


def _format_range(start: Location, end: Location, *, root: Path) -> str:
    """
    Format one range with its files, once for a range within one file and at both ends otherwise.

    Args:
        start: The previous mark of the lap.
        end: The place of the lap.
        root: The root of the project, which paths are shown relative to.

    Returns:
        The range, such as `helpers/shop.py:57 → 59` or `test_checkout.py:88 → helpers/shop.py:57`.
    """
    if start.file == end.file:
        return f"{_relative(start.file, root)}:{start.line} → {end.line}"

    return f"{_relative(start.file, root)}:{start.line} → {_relative(end.file, root)}:{end.line}"


def _relative(file: str, root: Path) -> str:
    """
    Return the path of a file relative to the root of the project, with forward slashes as in pytest's output.

    Args:
        file: The full path of the file.
        root: The root of the project.

    Returns:
        The relative path, or the full path for a file outside the project.
    """
    try:
        return Path(file).relative_to(root).as_posix()
    except ValueError:
        return Path(file).as_posix()
