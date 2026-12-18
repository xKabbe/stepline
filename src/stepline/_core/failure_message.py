"""Turns a failure into a plain-text message of a failed check."""

import reprlib

from stepline._core.failure import Failure, NotSet


class _Repr(reprlib.Repr):
    """A shortened `repr` that shows classes by their name, as they are written in code."""

    def repr1(self, x: object, level: int) -> str:
        """
        Return the shortened `repr` of a value, or the qualified name of a class.

        Args:
            x: The value to show.
            level: How many more levels of nested values are shown.

        Returns:
            The text for the value.
        """
        if isinstance(x, type):
            return x.__qualname__
        return super().repr1(x, level)


_LABEL_GAP = 2

_HEADLINE_REPR = _Repr(
    maxlevel=2,
    maxstring=40,
    maxother=40,
    maxlist=6,
    maxtuple=6,
    maxset=6,
    maxfrozenset=6,
    maxdeque=6,
    maxdict=6,
)
_TREE_REPR = _Repr(
    maxlevel=6,
    maxstring=1000,
    maxother=1000,
    maxlist=50,
    maxtuple=50,
    maxset=50,
    maxfrozenset=50,
    maxdeque=50,
    maxdict=50,
)


def _headline_value(value: object) -> str:
    """
    Return how a value appears in the headline: an exception by its type, anything else by its shortened `repr`.

    Args:
        value: The value to show.

    Returns:
        The text for the headline.
    """
    return type(value).__qualname__ if isinstance(value, BaseException) else _HEADLINE_REPR.repr(value)


def format_failure(failure: Failure) -> str:
    """
    Build the message for a failed check.

    The first line describes the check and stands on its own, as pytest shows only this line in its short test summary.
    If the check has an expected value, a tree below it compares the expected value with the found one. Details follow
    in the same tree, also for a check without an expected value.

    Values are shown with `repr`, so strings, `None` and numbers stay distinguishable. Long values are shortened: in the
    first line strongly, so that it stays short, and in the tree only if they are very large.

    Examples:
        ```text
        status code: expected 404 to be equal to 200
        ├─ expected  200
        ╰─ actual    404
        ```

        ```text
        expected [1, 2, 4] to contain only [1, 2, 3]
        ├─ expected    [1, 2, 3]
        ├─ actual      [1, 2, 4]
        ├─ missing     [3]
        ╰─ unexpected  [4]
        ```

        ```text
        expected ['a', 'b', 'a'] not to have duplicates
        ╰─ duplicates  ['a']
        ```

        ```text
        expected [1, 3, 2] to be sorted
        ╰─ first unsorted  [3, 2]
        ```

    Args:
        failure: The failure that describes the failed check.

    Returns:
        The message, with the tree only if the check has an expected value or details.
    """
    prefix = f"{failure.description}: " if failure.description else ""
    headline = f"{prefix}expected {_headline_value(failure.actual)} {failure.check}"

    rows = []
    if failure.expected is not NotSet.NOT_SET:
        headline = f"{headline} {_HEADLINE_REPR.repr(failure.expected)}"
        actual_or_found = failure.actual if failure.found is NotSet.NOT_SET else failure.found

        rows.append(("expected not" if failure.negated else "expected", failure.expected))
        rows.append(("actual", actual_or_found))
    rows.extend(failure.details.items())

    if not rows:
        return headline

    width = max(len(label) for label, _ in rows)
    gap = " " * _LABEL_GAP
    lines = [headline]
    for i, (label, value) in enumerate(rows):
        branch = "╰─" if i == len(rows) - 1 else "├─"
        line = f"{branch} {label:<{width}}{gap}{_TREE_REPR.repr(value)}"
        lines.append(line)

    return "\n".join(lines)
