"""The summary of the laps of a test, drawn as a tree with durations, shares and bars."""

from collections.abc import Sequence
from pathlib import Path

from stepline._core.timeline import LapSummary, Location

_PARTIAL_BLOCKS = ("", "▏", "▎", "▍", "▌", "▋", "▊", "▉")
"""The blocks for the last, partly filled character of a bar, by eighths."""

_BAR_WIDTH = 16
"""The length of a bar for 100 %, in characters."""

type Markup = tuple[str, ...]
"""The names of the colors and styles of a piece of text, as pytest's terminal writer knows them, such as `red`."""

type Segment = tuple[str, Markup]
"""A piece of text with its colors and styles."""

type Line = list[Segment]
"""One line of the output, made of pieces with their own colors and styles."""

type _Cell = list[Segment]
"""The text of one column of a line, in pieces with their own colors and styles."""

type _Row = list[_Cell]
"""The cells of one line of the tree, before they are aligned in columns."""

_PLAIN: Markup = ()
_DIM: Markup = ("light",)

_HIGH_SHARE = 50
"""The share in percent from which a lap, a setup or a teardown is shown in red."""

_MEDIUM_SHARE = 25
"""The share in percent from which a lap is shown in yellow."""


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

    If every range lies in the file of the test, only the lines are shown, as `lines 80 → 86, 91 → 86`. Otherwise,
    every range names its files, so that no number is left without a file: once for a range within one file, as
    `helpers/shop.py:57 → 59`, and at both ends for a range across files.

    Args:
        ranges: The pairs of start and end of the lap, in the order they first occurred.
        test_file: The file of the test, whose lines need no file name.
        root: The root of the project, which paths are shown relative to.

    Returns:
        The ranges, separated by commas.
    """
    return plain(_range_segments(ranges, test_file=test_file, root=root))


def plain(line: Line) -> str:
    """
    Return the text of a line without its colors and styles.

    Args:
        line: The pieces of the line.

    Returns:
        The text of all pieces together.
    """
    return "".join(text for text, _markup in line)


def build_timings(
    nodeid: str,
    *,
    setup: int,
    call: int,
    teardown: int,
    laps: Sequence[LapSummary],
    test_file: str,
    root: Path,
) -> list[Line]:
    """
    Build the tree of the timings of a test: its setup, call and teardown, and the laps inside the call.

    Laps are sorted by their total duration, followed by "untimed" for the part of the call that no lap covers.
    Count, average and slowest run are shown for laps that ran more than once. The shares of the laps refer to the
    call, the others to the whole test, so every level adds up to 100 %.

    Ranges that lie in the file of the test follow the lap in its line. Ranges with other files get a line of their
    own below the lap, one per range, so that long paths do not widen the columns.

    The pieces carry colors: laps by their share, red from 50 % and yellow from 25 %, else green. Setup and teardown
    are red from 50 % of the test, as a slow fixture, and stay calm otherwise. "untimed", the branches and labels are
    dimmed, so that the durations stand out.

    Args:
        nodeid: The id of the test, shown in the first line.
        setup: The duration of the setup, in nanoseconds.
        call: The duration of the call, in nanoseconds.
        teardown: The duration of the teardown, in nanoseconds.
        laps: The laps of the test, added up by name.
        test_file: The file of the test, whose lines need no file name.
        root: The root of the project, which paths are shown relative to.

    Returns:
        The lines of the tree, each in pieces with their colors and styles.
    """
    total = setup + call + teardown
    untimed = max(call - sum(lap.total for lap in laps), 0)

    sorted_laps = _by_duration(laps)
    lap_rows = [_lap_row(lap, call=call, test_file=test_file, root=root) for lap in sorted_laps]
    lap_rows.append(_untimed_row(untimed, call=call))

    phase_rows = [
        _phase_row("setup", setup, whole=total, warn=True),
        _phase_row("call", call, whole=total, warn=False),
        _phase_row("teardown", teardown, whole=total, warn=True),
    ]
    phase_lines = _align(phase_rows)
    lap_lines = _align(lap_rows)

    lines: list[Line] = [
        [(nodeid, ("bold",)), ("  ", _PLAIN), (format_duration(total), ("bold",))],
        [("├─ ", _DIM), *phase_lines[0]],
        [("├─ ", _DIM), *phase_lines[1]],
    ]
    for index, line in enumerate(lap_lines):
        lines.append([("│  ", _DIM), (f"{_branch(index, len(lap_lines))} ", _DIM), *line])
        if index < len(sorted_laps):
            lines.extend(_range_lines(sorted_laps[index], test_file=test_file, root=root))
    lines.append([("╰─ ", _DIM), *phase_lines[2]])
    return lines


def _by_duration(laps: Sequence[LapSummary]) -> list[LapSummary]:
    """
    Sort laps by their total duration, the longest first, and keep the order of laps with the same duration.

    Args:
        laps: The laps to sort.

    Returns:
        The sorted laps.
    """
    return sorted(laps, key=lambda lap: lap.total, reverse=True)


def _share_markup(part: int, whole: int) -> Markup:
    """
    Return the color of a lap by its share: red from 50 %, yellow from 25 %, else green.

    Args:
        part: The duration of the lap.
        whole: The duration of the call.

    Returns:
        The color for the duration, the share and the bar of the lap.
    """
    share = part * 100 / whole if whole > 0 else 0
    if share >= _HIGH_SHARE:
        return ("red",)
    if share >= _MEDIUM_SHARE:
        return ("yellow",)
    return ("green",)


def _phase_row(name: str, duration: int, *, whole: int, warn: bool) -> _Row:
    """
    Build the cells of the line of setup, call or teardown.

    Args:
        name: The name of the phase.
        duration: The duration of the phase.
        whole: The duration of the test, which the share refers to.
        warn: Whether a share from 50 % is shown in red, as for a slow setup or teardown.

    Returns:
        The cells of the line.
    """
    slow = warn and whole > 0 and duration * 100 / whole >= _HIGH_SHARE
    markup: Markup = ("red",) if slow else _PLAIN

    return [
        [(name, ("cyan",))],
        [(format_duration(duration), markup)],
        [(format_share(duration, whole), markup if slow else _DIM)],
        [(format_bar(duration, whole), markup if slow else ("blue",))],
    ]


def _untimed_row(untimed: int, *, call: int) -> _Row:
    """
    Build the cells of the line for the part of the call that no lap covers, dimmed, as it is not a lap.

    Args:
        untimed: The duration that no lap covers.
        call: The duration of the call, which the share refers to.

    Returns:
        The cells of the line.
    """
    return [
        [("untimed", _DIM)],
        [(format_duration(untimed), _DIM)],
        [(format_share(untimed, call), _DIM)],
        [(format_bar(untimed, call), _DIM)],
    ]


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
    markup = _share_markup(lap.total, call)
    repeated = lap.count > 1

    return [
        [(lap.name, _PLAIN)],
        [(format_duration(lap.total), markup)],
        [(format_share(lap.total, call), markup)],
        [(format_bar(lap.total, call), markup)],
        [(f"{lap.count}\N{MULTIPLICATION SIGN}", ("purple",))] if repeated else [],
        _labeled("avg", format_duration(lap.average)) if repeated else [],
        _labeled("max", format_duration(lap.slowest)) if repeated else [],
        _range_segments(lap.ranges, test_file=test_file, root=root) if _in_file(lap, test_file) else [],
    ]


def _in_file(lap: LapSummary, test_file: str) -> bool:
    """
    Return whether every range of a lap lies in the file of the test, so that its lines are enough.

    Args:
        lap: The lap, added up by name.
        test_file: The file of the test.

    Returns:
        Whether both ends of every range are in the file of the test.
    """
    return all(start.file == test_file and end.file == test_file for start, end in lap.ranges)


def _range_lines(lap: LapSummary, *, test_file: str, root: Path) -> list[Line]:
    """
    Build the lines below a lap for its ranges with other files, one per range.

    Args:
        lap: The lap, added up by name.
        test_file: The file of the test.
        root: The root of the project, which paths are shown relative to.

    Returns:
        One line per range, indented below the name of the lap, or no lines if every range lies in the file of the
        test, as those follow the lap in its own line.
    """
    if _in_file(lap, test_file):
        return []

    return [
        [("│  │    ", _DIM), *_range_segments([lap_range], test_file=test_file, root=root)] for lap_range in lap.ranges
    ]


def _labeled(label: str, value: str) -> _Cell:
    """
    Build a cell with a dimmed label in front of its value, such as "avg 89 ms".

    Args:
        label: The label, such as "avg".
        value: The value after the label.

    Returns:
        The pieces of the cell.
    """
    return [(f"{label} ", _DIM), (value, _PLAIN)]


def _range_segments(ranges: Sequence[tuple[Location, Location]], *, test_file: str, root: Path) -> _Cell:
    """
    Build the pieces of the ranges of a lap, with the line numbers in cyan and the rest dimmed.

    Args:
        ranges: The pairs of start and end of the lap, in the order they first occurred.
        test_file: The file of the test, whose lines need no file name.
        root: The root of the project, which paths are shown relative to.

    Returns:
        The pieces of the ranges, separated by commas.
    """
    short = all(start.file == test_file and end.file == test_file for start, end in ranges)

    segments: _Cell = [("lines ", _DIM)] if short else []
    for index, (start, end) in enumerate(ranges):
        if index > 0:
            segments.append((", ", _DIM))
        if short:
            segments.extend([(str(start.line), ("cyan",)), (" → ", _DIM), (str(end.line), ("cyan",))])
        elif start.file == end.file:
            segments.extend(_place(start, root=root))
            segments.extend([(" → ", _DIM), (str(end.line), ("cyan",))])
        else:
            segments.extend(_place(start, root=root))
            segments.append((" → ", _DIM))
            segments.extend(_place(end, root=root))
    return segments


def _place(location: Location, *, root: Path) -> _Cell:
    """
    Build the pieces of a place in a file, such as `helpers/shop.py:57`.

    Args:
        location: The place.
        root: The root of the project, which the path is shown relative to.

    Returns:
        The dimmed path with its colon, and the line in cyan.
    """
    return [(f"{_relative(location.file, root)}:", _DIM), (str(location.line), ("cyan",))]


def _align(rows: Sequence[_Row]) -> list[Line]:
    """
    Align the cells of lines in columns: names, bars and ranges to the left, numbers to the right.

    A label in front of a number, such as "avg", stays at the left of its cell, so that the labels form a column as
    well. Missing cells at the end of a row are left out, so that no line ends with spaces.

    Args:
        rows: The cells of each line.

    Returns:
        The aligned lines.
    """
    columns = max(len(row) for row in rows)
    widths = [max((_width(row[column]) for row in rows if column < len(row)), default=0) for column in range(columns)]
    widths[_BAR_COLUMN] = max(widths[_BAR_COLUMN], _BAR_WIDTH) if columns > _BAR_COLUMN else 0

    lines: list[Line] = []
    for row in rows:
        last = max((column for column, cell in enumerate(row) if _width(cell) > 0), default=0)
        line: Line = []
        for column, cell in enumerate(row[: last + 1]):
            if column > 0:
                line.append(("  ", _PLAIN))
            line.extend(_pad(cell, width=widths[column], column=column, last=column == last))
        lines.append(line)
    return lines


_BAR_COLUMN = 3
"""The position of the bar in a row, which is padded to the full width of a bar."""

_LEFT_COLUMNS = frozenset({0, _BAR_COLUMN, 7})
"""The positions of the cells that are aligned to the left: the name, the bar and the ranges."""


def _width(cell: _Cell) -> int:
    """
    Return the length of the text of a cell.

    Args:
        cell: The pieces of the cell.

    Returns:
        The number of characters.
    """
    return sum(len(text) for text, _markup in cell)


def _pad(cell: _Cell, *, width: int, column: int, last: bool) -> _Cell:
    """
    Pad a cell to the width of its column.

    Args:
        cell: The pieces of the cell.
        width: The width of the column.
        column: The position of the column.
        last: Whether the cell is the last of its line, which needs no padding on the right.

    Returns:
        The pieces of the cell with spaces before or after them.
    """
    padding = (" " * (width - _width(cell)), _PLAIN)

    if column in _LEFT_COLUMNS:
        return cell if last else [*cell, padding]
    if len(cell) == 2 and cell[0][1] == _DIM:
        return [cell[0], padding, cell[1]]
    return [padding, *cell]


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
