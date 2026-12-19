"""Tests for the plain-text message of a failed check."""

import re
from abc import ABC, abstractmethod
from collections import deque
from enum import Enum

import pytest

from stepline._core.failure import Failure
from stepline._core.failure_collector import CollectedFailure
from stepline._core.failure_message import format_collected_failures, format_failure


class Parser:
    """A class with an exception of its own, to show nested names in the headline."""

    class ParseError(Exception):
        """An error that the parser raises."""


class Shape(ABC):
    """An abstract class, whose metaclass is `ABCMeta` and not `type`."""

    @abstractmethod
    def area(self) -> float:
        """
        Return the area of the shape.

        Returns:
            The area.
        """


class Color(Enum):
    """An enum, whose metaclass is `EnumType` and not `type`."""

    RED = 1


def test_message_shows_headline_and_tree_for_a_check_with_an_expected_value() -> None:
    """A check with an expected value gives a headline and a tree that compares the expected and the actual value."""
    failure = Failure(check="to be equal to", actual=404, expected=200)

    assert format_failure(failure=failure) == "\n".join(
        ["expected 404 to be equal to 200", "├─ expected  200", "╰─ actual    404"]
    )


def test_message_starts_with_the_description() -> None:
    """The description comes first in the headline, followed by a colon."""
    failure = Failure(check="to be equal to", actual=404, expected=200, description="status code")

    assert format_failure(failure=failure) == "\n".join(
        ["status code: expected 404 to be equal to 200", "├─ expected  200", "╰─ actual    404"]
    )


@pytest.mark.parametrize(
    "description",
    [
        pytest.param(None, id="none"),
        pytest.param("", id="empty"),
    ],
)
def test_message_has_no_description_prefix_without_a_description(description: str | None) -> None:
    """
    The headline starts directly with "expected" if there is no description or an empty one.

    Args:
        description: A missing or empty description.
    """
    failure = Failure(check="to be equal to", actual=404, expected=200, description=description)

    assert format_failure(failure=failure) == "\n".join(
        ["expected 404 to be equal to 200", "├─ expected  200", "╰─ actual    404"]
    )


def test_message_is_only_the_headline_without_an_expected_value() -> None:
    """A check without an expected value gives only the headline, without a tree."""
    failure = Failure(check="to be positive", actual=-2)
    message = format_failure(failure=failure)

    assert message == "expected -2 to be positive"


@pytest.mark.parametrize(
    "expected",
    [
        pytest.param(0, id="zero"),
        pytest.param(False, id="false"),
        pytest.param(None, id="none"),
        pytest.param("", id="empty"),
    ],
)
def test_message_keeps_the_tree_for_falsy_expected_values(expected: object) -> None:
    """
    A falsy expected value is a real expected value and still gets the tree.

    Args:
        expected: A falsy expected value like `0` or `None`.
    """
    failure = Failure(check="to be equal to", actual=404, expected=expected)

    assert format_failure(failure=failure) == "\n".join(
        [f"expected 404 to be equal to {expected!r}", f"├─ expected  {expected!r}", "╰─ actual    404"]
    )


def test_message_marks_the_expected_value_of_a_negated_check() -> None:
    """A negated check labels the expected value as "expected not", and the values stay aligned."""
    failure = Failure(check="not to be equal to", actual=1, expected=1, negated=True)

    assert format_failure(failure=failure) == "\n".join(
        ["expected 1 not to be equal to 1", "├─ expected not  1", "╰─ actual        1"]
    )


def test_message_shows_the_actual_value_in_the_headline_and_the_found_value_in_the_tree() -> None:
    """The headline names the whole checked value, the tree shows the part of it that the check compared."""
    failure = Failure(check="to be an instance of", actual="hello", expected=int, found=str)

    assert format_failure(failure=failure) == "\n".join(
        [
            "expected 'hello' to be an instance of int",
            "├─ expected  int",
            "╰─ actual    str",
        ]
    )


def test_message_shortens_long_values_in_the_headline() -> None:
    """Long values are shortened in the headline but shown in full in the tree."""
    failure = Failure(check="to be equal to", actual="x" * 50, expected="y" * 50)

    assert format_failure(failure=failure) == "\n".join(
        [
            f"expected '{'x' * 17}...{'x' * 18}' to be equal to '{'y' * 17}...{'y' * 18}'",
            f"├─ expected  '{'y' * 50}'",
            f"╰─ actual    '{'x' * 50}'",
        ]
    )


@pytest.mark.parametrize(
    ("actual", "expected", "head_actual", "tree_actual"),
    [
        pytest.param(
            list(range(60)),
            [],
            f"[{', '.join([str(i) for i in range(6)])}, ...]",
            f"[{', '.join([str(i) for i in range(50)])}, ...]",
            id="list",
        ),
        pytest.param("x" * 2000, "", f"'{'x' * 17}...{'x' * 18}'", f"'{'x' * 497}...{'x' * 498}'", id="string"),
    ],
)
def test_message_shortens_very_large_values_in_the_tree(
    actual: object, expected: object, head_actual: str, tree_actual: str
) -> None:
    """
    Very large values are shortened in the tree as well, so that one failure does not flood the output.

    Args:
        actual: A very large value to check.
        expected: A short expected value.
        head_actual: The checked value as shortened in the headline.
        tree_actual: The checked value as shortened in the tree.
    """
    failure = Failure(check="to be equal to", actual=actual, expected=expected)

    assert format_failure(failure=failure) == "\n".join(
        [
            f"expected {head_actual} to be equal to {expected!r}",
            f"├─ expected  {expected!r}",
            f"╰─ actual    {tree_actual}",
        ]
    )


@pytest.mark.parametrize(
    ("actual", "expected", "head_actual", "tree_actual"),
    [
        pytest.param(
            list(range(60)),
            [],
            f"[{', '.join([str(i) for i in range(6)])}, ...]",
            f"[{', '.join([str(i) for i in range(50)])}, ...]",
            id="list",
        ),
        pytest.param(
            tuple(range(60)),
            (),
            f"({', '.join([str(i) for i in range(6)])}, ...)",
            f"({', '.join([str(i) for i in range(50)])}, ...)",
            id="tuple",
        ),
        pytest.param(
            set(range(60)),
            {},
            f"{{{', '.join([str(i) for i in range(6)])}, ...}}",
            f"{{{', '.join([str(i) for i in range(50)])}, ...}}",
            id="set",
        ),
        pytest.param(
            frozenset(range(60)),
            (),
            f"frozenset({{{', '.join([str(i) for i in range(6)])}, ...}})",
            f"frozenset({{{', '.join([str(i) for i in range(50)])}, ...}})",
            id="frozenset",
        ),
        pytest.param(
            deque(range(60)),
            [],
            f"deque([{', '.join([str(i) for i in range(6)])}, ...])",
            f"deque([{', '.join([str(i) for i in range(50)])}, ...])",
            id="deque",
        ),
    ],
)
def test_message_shortens_all_collection_types_alike_in_the_tree(
    actual: object, expected: object, head_actual: str, tree_actual: str
) -> None:
    """
    Large collections of every type are shortened after the same number of items.

    Args:
        actual: A large collection to check.
        expected: An empty expected collection.
        head_actual: The checked collection as shortened in the headline.
        tree_actual: The checked collection as shortened in the tree.
    """
    failure = Failure(check="to be equal to", actual=actual, expected=expected)

    assert format_failure(failure=failure) == "\n".join(
        [
            f"expected {head_actual} to be equal to {expected!r}",
            f"├─ expected  {expected!r}",
            f"╰─ actual    {tree_actual}",
        ]
    )


def test_message_shows_a_placeholder_for_a_value_with_a_broken_repr() -> None:
    """The message can always be built, even if the `repr` of a value raises an error."""

    class BrokenRepr:
        """A class whose `repr` raises an error."""

        def __repr__(self) -> str:
            raise RuntimeError("broken repr")

    failure = Failure(check="to be", actual=BrokenRepr(), expected=None)

    error_message = r"<BrokenRepr instance at 0x[0-9a-fA-F]+>"
    expected = re.compile(
        "\n".join([rf"expected {error_message} to be None", "├─ expected  None", rf"╰─ actual    {error_message}"])
    )

    assert expected.fullmatch(format_failure(failure=failure))


def test_message_adds_details_below_the_comparison() -> None:
    """Details follow the expected and the actual value in the same tree, in the given order and aligned with them."""
    failure = Failure(
        check="to contain only", actual=[1, 2, 4], expected=[1, 2, 3], details={"missing": [3], "unexpected": [4]}
    )

    assert format_failure(failure=failure) == "\n".join(
        [
            "expected [1, 2, 4] to contain only [1, 2, 3]",
            "├─ expected    [1, 2, 3]",
            "├─ actual      [1, 2, 4]",
            "├─ missing     [3]",
            "╰─ unexpected  [4]",
        ]
    )


def test_message_shows_details_as_a_tree_without_an_expected_value() -> None:
    """Without an expected value, details get a tree of their own and the headline ends with the check."""
    failure = Failure(check="to be sorted", actual=[1, 3, 2], details={"first unsorted": [3, 2]})

    assert format_failure(failure=failure) == "\n".join(
        ["expected [1, 3, 2] to be sorted", "╰─ first unsorted  [3, 2]"]
    )


def test_message_shortens_very_large_values_in_the_details() -> None:
    """Details are shortened like the other values in the tree."""
    failure = Failure(
        check="not to have duplicates", actual=["a"], negated=True, details={"duplicates": list(range(60))}
    )

    assert format_failure(failure=failure) == "\n".join(
        ["expected ['a'] not to have duplicates", f"╰─ duplicates  [{', '.join([str(i) for i in range(50)])}, ...]"]
    )


@pytest.mark.parametrize(
    ("actual", "headline"),
    [
        pytest.param(ValueError("invalid config: broken.json"), "expected ValueError to be none", id="exception"),
        pytest.param(
            ExceptionGroup("errors", [ValueError("a"), KeyError("b")]),
            "expected ExceptionGroup to be none",
            id="exception-group",
        ),
        pytest.param(KeyboardInterrupt(), "expected KeyboardInterrupt to be none", id="base-exception"),
    ],
)
def test_message_shows_an_exception_by_its_type_in_the_headline(actual: BaseException, headline: str) -> None:
    """
    The headline names an exception by its type instead of a shortened `repr` that cuts it in the middle.

    Args:
        actual: An exception as the checked value.
        headline: The expected headline.
    """
    failure = Failure(check="to be none", actual=actual)

    assert format_failure(failure=failure) == headline


def test_message_shows_a_nested_class_by_its_qualified_name_in_the_headline() -> None:
    """An exception defined inside a class appears with the name of the class, as `__qualname__` gives it."""
    failure = Failure(check="to be none", actual=Parser.ParseError("unexpected end of input"))

    assert format_failure(failure=failure) == "expected Parser.ParseError to be none"


def test_message_shows_an_exception_by_its_repr_in_the_tree() -> None:
    """Only the headline names the exception by its type, the tree keeps its full `repr` as `expected` or `found`."""
    error = ValueError("invalid config: broken.json")
    failure = Failure(check="to have the message", actual=error, expected="invalid config", found=error)

    assert format_failure(failure=failure) == "\n".join(
        [
            "expected ValueError to have the message 'invalid config'",
            "├─ expected  'invalid config'",
            "╰─ actual    ValueError('invalid config: broken.json')",
        ]
    )


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param("ValueError", id="string-with-the-name-of-an-exception"),
        pytest.param([ValueError("a")], id="list-of-exceptions"),
    ],
)
def test_message_keeps_the_repr_of_a_value_that_is_not_an_exception(actual: object) -> None:
    """
    A value that is not an exception keeps its shortened `repr`, also a string with the name of one or a list of them.

    Args:
        actual: A value that is not an exception itself.
    """
    failure = Failure(check="to be none", actual=actual)

    assert format_failure(failure=failure) == f"expected {actual!r} to be none"


@pytest.mark.parametrize(
    ("value", "shown"),
    [
        pytest.param(int, "int", id="built-in-class"),
        pytest.param(Parser.ParseError, "Parser.ParseError", id="nested-class"),
        pytest.param(Shape, "Shape", id="abstract-class"),
        pytest.param(Color, "Color", id="enum"),
        pytest.param([ValueError, KeyError], "[ValueError, KeyError]", id="classes-in-a-list"),
        pytest.param({"id": int}, "{'id': int}", id="class-in-a-dict"),
    ],
)
def test_message_shows_a_class_by_its_name(value: object, shown: str) -> None:
    """
    A class appears by its name as written in code, in the headline and the tree, also inside collections.

    Args:
        value: A class, or a collection that contains classes.
        shown: How the value appears in the message.
    """
    failure = Failure(check="to be equal to", actual=value, expected=value)

    assert format_failure(failure=failure) == "\n".join(
        [f"expected {shown} to be equal to {shown}", f"├─ expected  {shown}", f"╰─ actual    {shown}"]
    )


COLLECTED = [
    CollectedFailure(failure=Failure(check="to be equal to", actual=4, expected=5), location="tests/test_orders.py:15"),
    CollectedFailure(failure=Failure(check="to be positive", actual=-2), location="tests/test_orders.py:17"),
]


def test_collected_message_starts_with_a_summary_and_numbers_each_failure() -> None:
    """The first line says how many checks failed, then each failure follows with its number and location."""
    message = format_collected_failures(COLLECTED, checks=3)

    assert message == "\n".join(
        [
            "2 of 3 checks failed",
            "",
            "[1] tests/test_orders.py:15",
            "expected 4 to be equal to 5",
            "├─ expected  5",
            "╰─ actual    4",
            "",
            "[2] tests/test_orders.py:17",
            "expected -2 to be positive",
        ]
    )


def test_collected_message_says_that_the_failures_came_before_an_error() -> None:
    """Added to another exception as a note, the summary says that the failures came before that error."""
    message = format_collected_failures(COLLECTED, checks=5, before_error=True)

    assert message.splitlines()[0] == "2 of 5 checks failed before this error"


def test_collected_message_uses_the_singular_for_a_single_check() -> None:
    """If only one check ran before an error, the summary says "check" and not "checks"."""
    message = format_collected_failures(COLLECTED[:1], checks=1, before_error=True)

    assert message.splitlines()[0] == "1 of 1 check failed before this error"
