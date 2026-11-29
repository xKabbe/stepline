"""Tests for the assertions for `bool` values."""

import pytest

from stepline import assert_that
from stepline.assertions import BooleanAssert, ObjectAssert
from stepline.errors import AssertionFailedError

TRUTHY_NON_BOOLS = [
    pytest.param(1, id="one"),
    pytest.param("yes", id="non-empty-string"),
    pytest.param([1], id="non-empty-list"),
]
FALSY_NON_BOOLS = [pytest.param(0, id="zero"), pytest.param("", id="empty-string"), pytest.param([], id="empty-list")]


def test_assert_class_is_an_object_assert() -> None:
    """The assertion is an `ObjectAssert`, so all generic checks work on `bool` values."""
    assert issubclass(BooleanAssert, ObjectAssert)


def test_assertion_is_true_passes_for_true_values() -> None:
    """The check passes if the value is `True`."""
    BooleanAssert(True).is_true()


def test_assertion_is_true_fails_for_false_values() -> None:
    """The check fails if the value is not `True`."""
    with pytest.raises(AssertionFailedError) as error_info:
        BooleanAssert(False).is_true()

    assert error_info.value.failure.check == "to be"
    assert error_info.value.failure.expected is True


@pytest.mark.parametrize("actual", TRUTHY_NON_BOOLS)
def test_assertion_is_true_fails_for_truthy_values_that_are_not_booleans(actual: object) -> None:
    """
    The check fails for truthy values like `1`, because they are not `True`.

    Args:
        actual: A truthy value that is not a boolean.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        BooleanAssert(actual).is_true()  # pyright: ignore[reportArgumentType]

    assert error_info.value.failure.check == "to be"
    assert error_info.value.failure.expected is True
    assert error_info.value.failure.actual is actual


def test_assertion_is_false_passes_for_false_values() -> None:
    """The check passes if the value is `False`."""
    BooleanAssert(False).is_false()


def test_assertion_is_false_fails_for_true_values() -> None:
    """The check fails if the value is not `False`."""
    with pytest.raises(AssertionFailedError) as error_info:
        BooleanAssert(True).is_false()

    assert error_info.value.failure.check == "to be"
    assert error_info.value.failure.expected is False


@pytest.mark.parametrize("actual", FALSY_NON_BOOLS)
def test_assertion_is_false_fails_for_falsy_values_that_are_not_booleans(actual: object) -> None:
    """
    The check fails for falsy values like `0`, because they are not `False`.

    Args:
        actual: A falsy value that is not a boolean.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        BooleanAssert(actual).is_false()  # pyright: ignore[reportArgumentType]

    assert error_info.value.failure.check == "to be"
    assert error_info.value.failure.expected is False
    assert error_info.value.failure.actual is actual


@pytest.mark.parametrize("actual", [*TRUTHY_NON_BOOLS, *FALSY_NON_BOOLS])
def test_assert_that_gives_no_boolean_assertion_for_other_values(actual: object) -> None:
    """
    Values that are only truthy or falsy, such as `1`, `0` or `""`, get the assertion class of their own type.

    Args:
        actual: A truthy or falsy value that is not a boolean.
    """
    assert type(assert_that(actual)) is not BooleanAssert


def test_assertion_failure_message_names_the_description_and_both_values() -> None:
    """A failed check names the description, the expected and the actual value in its message."""
    with pytest.raises(AssertionFailedError) as error_info:
        BooleanAssert(False, description="active flag").is_true()

    assert str(error_info.value) == "\n".join(
        ["active flag: expected False to be True", "├─ expected  True", "╰─ actual    False"]
    )
