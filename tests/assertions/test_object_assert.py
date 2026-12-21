"""Tests for the generic assertions that work for every value."""

import re
import typing
from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass
from datetime import date, datetime
from functools import partial
from types import UnionType
from typing import Any, Self, TypeVar

import pytest

from stepline._core.failure import NotSet
from stepline.assertions import (
    BytesAssert,
    CallableAssert,
    CollectionAssert,
    DateAssert,
    MappingAssert,
    NumberAssert,
    ObjectAssert,
    StringAssert,
    UrlAssert,
    check,
)
from stepline.assertions._object_assert import _instance_type
from stepline.errors import AssertionFailedError

EQUAL_VALUES = [
    pytest.param(3, 3, id="equal-ints"),
    pytest.param(1, 1.0, id="int-and-float"),
    pytest.param("text", "text", id="equal-strings"),
    pytest.param([1, 2], [1, 2], id="equal-lists"),
    pytest.param({"key": "value"}, {"key": "value"}, id="equal-dicts"),
    pytest.param(None, None, id="none"),
]
DIFFERENT_VALUES = [
    pytest.param(1, 2, id="different-ints"),
    pytest.param(6, "6", id="int-and-str"),
    pytest.param("Help", "help", id="different-case"),
    pytest.param([4, 5], [5, 4], id="different-order"),
    pytest.param(None, 0, id="none-and-zero"),
]

SAME_OBJECTS = [
    pytest.param(0, id="int"),
    pytest.param("hurra", id="string"),
    pytest.param(True, id="bool"),
    pytest.param([7, 8, 9], id="list"),
    pytest.param(None, id="none"),
    pytest.param(object(), id="object"),
]
SEPARATE_OBJECTS = [
    pytest.param([5, 2], [5, 2], id="separate-equal-lists"),
    pytest.param({"foo": "bar"}, {"foo": "bar"}, id="separate-equal-dicts"),
    pytest.param(object(), object(), id="separate-objects"),
]

NONE_VALUES = [pytest.param(None, id="none")]
OTHER_VALUES = [
    pytest.param(0, id="zero"),
    pytest.param(5, id="int"),
    pytest.param("", id="empty-string"),
    pytest.param("hello", id="string"),
    pytest.param(False, id="false"),
    pytest.param([], id="empty-list"),
    pytest.param(object(), id="object"),
]

INSTANCES_OF_THE_TYPE = [
    pytest.param({}, dict, id="dict-is-dict"),
    pytest.param({}, Mapping, id="dict-is-mapping"),
    pytest.param([1], list, id="list-is-list"),
    pytest.param([1], Collection, id="list-is-collection"),
    pytest.param(True, bool, id="bool-is-bool"),
    pytest.param(True, int, id="bool-is-int"),
    pytest.param(2.2, float, id="float-is-float"),
    pytest.param(datetime(2026, 1, 1, 1), datetime, id="datetime-is-datetime"),
    pytest.param(datetime(2026, 1, 1, 1), date, id="datetime-is-date"),
    pytest.param(ValueError("ohhh"), BaseException, id="value-error-is-base-exception"),
    pytest.param(len, Callable, id="function-is-callable"),
    pytest.param(None, object, id="none-is-object"),
    pytest.param(7, int | str, id="int-is-int-or-str"),
    pytest.param(None, int | None, id="none-is-optional-int"),
]
INSTANCES_OF_OTHER_TYPES = [
    pytest.param(1, bool, id="int-is-not-bool"),
    pytest.param(1, float, id="int-is-not-float"),
    pytest.param("text", bytes, id="string-is-not-bytes"),
    pytest.param(date(2026, 1, 1), datetime, id="date-is-not-datetime"),
    pytest.param(1.5, int | str, id="float-is-not-int-or-str"),
]


def is_even(number: int) -> bool:
    """Tell whether a number is even, as a named predicate for the tests."""
    return number % 2 == 0


def is_at_least(minimum: int, number: int) -> bool:
    """Tell whether a number is at least the minimum, as a base for a `partial` predicate."""
    return number >= minimum


class IsPositive:
    """A callable object without a `__name__`, as a predicate for the tests."""

    def __call__(self, number: int) -> bool:
        """Tell whether a number is positive."""
        return number > 0


DIGITS = re.compile(r"\d+")


@pytest.mark.parametrize(("actual", "expected"), EQUAL_VALUES)
def test_assertion_is_equal_to_passes_for_equal_values(actual: object, expected: object) -> None:
    """
    The check passes if the value is equal to the expected value, even if it is a different object or type.

    Args:
        actual: The value to check.
        expected: A value that is equal to the checked value.
    """
    ObjectAssert(actual).is_equal_to(expected)


@pytest.mark.parametrize(("actual", "expected"), DIFFERENT_VALUES)
def test_assertion_is_equal_to_fails_for_different_values(actual: object, expected: object) -> None:
    """
    The check fails with the expected value if the value is not equal to it.

    Args:
        actual: The value to check.
        expected: A value that is not equal to the checked value.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ObjectAssert(actual).is_equal_to(expected)

    assert error_info.value.failure.check == "to be equal to"
    assert error_info.value.failure.expected == expected
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(("actual", "expected"), DIFFERENT_VALUES)
def test_assertion_is_not_equal_to_passes_for_different_values(actual: object, expected: object) -> None:
    """
    The check passes if the value is not equal to the given value.

    Args:
        actual: The value to check.
        expected: A value that is not equal to the checked value.
    """
    ObjectAssert(actual).is_not_equal_to(expected)


@pytest.mark.parametrize(("actual", "expected"), EQUAL_VALUES)
def test_assertion_is_not_equal_to_fails_for_equal_values(actual: object, expected: object) -> None:
    """
    The check fails with the given value if the value is equal to it, even if it is a different object or type.

    Args:
        actual: The value to check.
        expected: A value that is equal to the checked value.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ObjectAssert(actual).is_not_equal_to(expected)

    assert error_info.value.failure.check == "not to be equal to"
    assert error_info.value.failure.expected == expected
    assert error_info.value.failure.negated


@pytest.mark.parametrize("actual", SAME_OBJECTS)
def test_assertion_is_same_as_passes_for_the_same_object(actual: object) -> None:
    """
    The check passes if the value is the given object itself.

    Args:
        actual: The object to check, also given as the expected object.
    """
    ObjectAssert(actual).is_same_as(actual)


@pytest.mark.parametrize(("actual", "expected"), SEPARATE_OBJECTS)
def test_assertion_is_same_as_fails_for_a_different_object(actual: object, expected: object) -> None:
    """
    The check fails with the expected object if the value is a separate object, even if it is equal.

    Args:
        actual: The object to check.
        expected: A separate object, equal to the checked object or not.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ObjectAssert(actual).is_same_as(expected)

    assert error_info.value.failure.check == "to be the same object as"
    assert error_info.value.failure.expected is expected
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(("actual", "expected"), SEPARATE_OBJECTS)
def test_assertion_is_not_same_as_passes_for_a_different_object(actual: object, expected: object) -> None:
    """
    The check passes if the value is a separate object, even if it is equal.

    Args:
        actual: The object to check.
        expected: A separate object, equal to the checked object or not.
    """
    ObjectAssert(actual).is_not_same_as(expected)


@pytest.mark.parametrize("actual", SAME_OBJECTS)
def test_assertion_is_not_same_as_fails_for_the_same_object(actual: object) -> None:
    """
    The check fails with the given object if the value is that object itself.

    Args:
        actual: The object to check, also given as the object it must not be.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ObjectAssert(actual).is_not_same_as(actual)

    assert error_info.value.failure.check == "not to be the same object as"
    assert error_info.value.failure.expected is actual
    assert error_info.value.failure.negated


@pytest.mark.parametrize("actual", NONE_VALUES)
def test_assertion_is_none_passes_for_none(actual: object) -> None:
    """
    The check passes if the value is `None`.

    Args:
        actual: `None` as the value to check.
    """
    ObjectAssert(actual).is_none()


@pytest.mark.parametrize("actual", OTHER_VALUES)
def test_assertion_is_none_fails_for_any_other_value(actual: object) -> None:
    """
    The check fails with `None` as expected value for any other value, even a falsy one.

    Args:
        actual: A value other than `None`, including falsy values like `0` or `""`.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ObjectAssert(actual).is_none()

    assert error_info.value.failure.check == "to be"
    assert error_info.value.failure.expected is None
    assert not error_info.value.failure.negated


@pytest.mark.parametrize("actual", OTHER_VALUES)
def test_assertion_is_not_none_passes_for_any_other_value(actual: object) -> None:
    """
    The check passes for any value except `None`, even a falsy one.

    Args:
        actual: A value other than `None`, including falsy values like `0` or `""`.
    """
    ObjectAssert(actual).is_not_none()


@pytest.mark.parametrize("actual", NONE_VALUES)
def test_assertion_is_not_none_fails_for_none(actual: object) -> None:
    """
    The check fails with `None` as expected value if the value is `None`.

    Args:
        actual: `None` as the value to check.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ObjectAssert(actual).is_not_none()

    assert error_info.value.failure.check == "not to be"
    assert error_info.value.failure.expected is None
    assert error_info.value.failure.negated


@pytest.mark.parametrize(("actual", "expected_type"), INSTANCES_OF_THE_TYPE)
def test_assertion_is_instance_of_passes_for_instances_of_the_type(
    actual: object, expected_type: type[object] | UnionType
) -> None:
    """
    The check passes for instances of the type, of its subclasses and of registered abstract base classes.

    Args:
        actual: The value to check.
        expected_type: A type that the checked value is an instance of.
    """
    ObjectAssert(actual).is_instance_of(expected_type)


@pytest.mark.parametrize(("actual", "expected_type"), INSTANCES_OF_OTHER_TYPES)
def test_assertion_is_instance_of_fails_for_instances_of_other_types(
    actual: object, expected_type: type[object] | UnionType
) -> None:
    """
    The check fails with the expected type if the value is not an instance of it.

    Args:
        actual: The value to check.
        expected_type: A type that the checked value is not an instance of.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ObjectAssert(actual).is_instance_of(expected_type)

    assert error_info.value.failure.check == "to be an instance of"
    assert error_info.value.failure.expected is expected_type
    assert error_info.value.failure.found is type(actual)
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(("actual", "expected_type"), INSTANCES_OF_OTHER_TYPES)
def test_assertion_is_not_instance_of_passes_for_instances_of_other_types(
    actual: object, expected_type: type[object] | UnionType
) -> None:
    """
    The check passes if the value is not an instance of the given type.

    Args:
        actual: The value to check.
        expected_type: A type that the checked value is not an instance of.
    """
    ObjectAssert(actual).is_not_instance_of(expected_type)


@pytest.mark.parametrize(("actual", "expected_type"), INSTANCES_OF_THE_TYPE)
def test_assertion_is_not_instance_of_fails_for_instances_of_the_type(
    actual: object, expected_type: type[object] | UnionType
) -> None:
    """
    The check fails with the given type if the value is an instance of it or of one of its subclasses.

    Args:
        actual: The value to check.
        expected_type: A type that the checked value is an instance of.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ObjectAssert(actual).is_not_instance_of(expected_type)

    assert error_info.value.failure.check == "not to be an instance of"
    assert error_info.value.failure.expected is expected_type
    assert error_info.value.failure.found is type(actual)
    assert error_info.value.failure.negated


def test_assertion_returns_itself_for_chaining() -> None:
    """Every check returns the assertion itself, so that checks can be chained."""
    status_code = 404
    assertion = ObjectAssert(status_code)
    none_assertion = ObjectAssert(None)

    assert assertion.is_equal_to(status_code) is assertion
    assert assertion.is_not_equal_to(200) is assertion
    assert assertion.is_same_as(status_code) is assertion
    assert assertion.is_not_same_as(object()) is assertion
    assert none_assertion.is_none() is none_assertion
    assert assertion.is_not_none() is assertion
    assert assertion.is_instance_of(int) is assertion
    assert assertion.is_not_instance_of(str) is assertion
    assert assertion.is_not_none().is_equal_to(status_code).is_instance_of(int) is assertion
    assert assertion.satisfies(lambda value: value == 404) is assertion


def test_assertion_failure_holds_the_actual_value_and_description() -> None:
    """A failed check passes the checked value and the description to the failure."""
    status_code = 404
    description = "status code"
    with pytest.raises(AssertionFailedError) as error_info:
        ObjectAssert(status_code, description=description).is_equal_to(200)

    assert error_info.value.failure.actual == status_code
    assert error_info.value.failure.description == description
    assert not error_info.value.failure.negated


def test_assertion_failure_has_no_description_by_default() -> None:
    """A failed check without a description gives `None` as description to the failure."""
    status_code = 404
    with pytest.raises(AssertionFailedError) as error_info:
        ObjectAssert(status_code).is_equal_to(200)

    assert error_info.value.failure.actual == status_code
    assert error_info.value.failure.description is None
    assert not error_info.value.failure.negated


@pytest.mark.parametrize(
    ("actual", "predicate"),
    [
        pytest.param(4, is_even, id="named-function"),
        pytest.param(4, lambda n: n > 3, id="lambda"),
        pytest.param("123", DIGITS.fullmatch, id="match-object"),
        pytest.param([1], len, id="truthy-number"),
        pytest.param(5, partial(is_at_least, 3), id="partial"),
        pytest.param(5, IsPositive(), id="callable-object"),
    ],
)
def test_assertion_satisfies_passes_for_values_that_satisfy_the_condition(
    actual: object, predicate: Callable[[Any], object]
) -> None:
    """
    The check passes if the predicate returns a truthy result, whatever kind of callable it is.

    Args:
        actual: The value to check.
        predicate: A condition that the value satisfies.
    """
    ObjectAssert(actual).satisfies(predicate)


@pytest.mark.parametrize(
    ("actual", "predicate", "label", "check"),
    [
        pytest.param(5, is_even, None, "to satisfy is_even", id="named-function"),
        pytest.param(5, lambda n: n % 2 == 0, None, "to satisfy the given condition", id="lambda-without-label"),
        pytest.param(5, lambda n: n % 2 == 0, "an even number", "to satisfy an even number", id="lambda-with-label"),
        pytest.param(5, is_even, "an even number", "to satisfy an even number", id="label-over-name"),
        pytest.param(5, lambda n: n % 2 == 0, "", "to satisfy the given condition", id="empty-label"),
        pytest.param("abc", DIGITS.fullmatch, None, "to satisfy fullmatch", id="none-result"),
        pytest.param([], len, None, "to satisfy len", id="zero-result"),
        pytest.param(1, partial(is_at_least, 3), None, "to satisfy the given condition", id="partial-without-name"),
        pytest.param(-1, IsPositive(), None, "to satisfy the given condition", id="callable-object-without-name"),
    ],
)
def test_assertion_satisfies_fails_for_values_that_do_not_satisfy_the_condition(
    actual: object, predicate: Callable[[Any], object], label: str | None, check: str
) -> None:
    """
    The check fails if the predicate returns a falsy result, and names the condition by its label or name.

    Args:
        actual: The value to check.
        predicate: A condition that the value does not satisfy.
        label: The label for the condition, or `None`.
        check: The check text that the failure must have.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        ObjectAssert(actual).satisfies(predicate, label=label)

    assert error_info.value.failure.check == check
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert not error_info.value.failure.negated


def test_assertion_satisfies_passes_on_errors_of_the_predicate() -> None:
    """An error raised by the predicate is passed on, as it is a mistake in the test and not a failed check."""

    def broken_predicate(value: int) -> bool:
        """
        Fail for every value, as a predicate that raises an error.

        Args:
            value: The value to check, shown in the error message.

        Raises:
            RuntimeError: Always.
        """
        raise RuntimeError(f"predicate failed for {value}")

    with pytest.raises(RuntimeError, match="predicate failed for 5"):
        ObjectAssert(5).satisfies(broken_predicate)


@dataclass(frozen=True)
class Money:
    """An amount of money, as a type of the tested project."""

    amount: int
    currency: str


class MoneyAssert(ObjectAssert[Money]):
    """Assertions for amounts of money, bound to `Money` by its type argument."""


class EmailAssert(StringAssert):
    """Assertions for email addresses, which inherit the type of `StringAssert`."""


class GenericAssert[V](ObjectAssert[V]):
    """Assertions for values of any type, as the type stays open."""


class Mixin:
    """A base class that is not an assertion class."""


class MixedAssert(Mixin, ObjectAssert[int]):
    """Assertions with a base class in front of `ObjectAssert`."""


def test_actual_is_the_checked_value() -> None:
    """`actual` returns the value that the assertion checks."""
    value = Money(150, "EUR")

    assert ObjectAssert(value).actual is value


@pytest.mark.parametrize(
    ("assertion_class", "bound_type"),
    [
        pytest.param(MoneyAssert, Money, id="type-argument"),
        pytest.param(EmailAssert, str, id="inherited-from-a-non-generic-class"),
        pytest.param(MixedAssert, int, id="after-a-mixin"),
        pytest.param(StringAssert, str, id="through-a-generic-class"),
        pytest.param(UrlAssert, str, id="built-in-class"),
        pytest.param(DateAssert, date, id="date"),
        pytest.param(BytesAssert, bytes | bytearray, id="union"),
        pytest.param(CallableAssert, Callable[..., object], id="callable"),
    ],
)
def test_assertion_class_is_bound_to_the_type_of_its_base(
    assertion_class: type[ObjectAssert[Any]], bound_type: object
) -> None:
    """
    Every assertion class knows the type that its base class binds it to, also through classes in between.

    Args:
        assertion_class: An assertion class.
        bound_type: The type that its base class binds it to.
    """
    assert assertion_class._bound_type == bound_type


@pytest.mark.parametrize(
    ("assertion_class", "origin"),
    [
        pytest.param(CollectionAssert, Collection, id="collection"),
        pytest.param(MappingAssert, Mapping, id="mapping"),
    ],
)
def test_assertion_class_keeps_the_generic_type_it_is_bound_to(
    assertion_class: type[ObjectAssert[Any]], origin: type
) -> None:
    """
    A class bound to a generic type keeps it with its type parameters, such as `Collection[E]`.

    Args:
        assertion_class: An assertion class bound to a generic type.
        origin: The origin of that generic type.
    """
    assert typing.get_origin(assertion_class._bound_type) is origin


@pytest.mark.parametrize(
    "assertion_class",
    [
        pytest.param(ObjectAssert, id="object-assert"),
        pytest.param(GenericAssert, id="custom-generic-class"),
        pytest.param(NumberAssert, id="built-in-generic-class"),
    ],
)
def test_assertion_class_with_an_open_type_is_bound_to_its_type_parameter(
    assertion_class: type[ObjectAssert[Any]],
) -> None:
    """
    A class that leaves its type open is bound to a type parameter, which no value is checked against.

    Args:
        assertion_class: An assertion class whose type stays open.
    """
    assert isinstance(assertion_class._bound_type, TypeVar)


def test_custom_assertion_class_rejects_public_methods_without_check() -> None:
    """A custom class whose public methods are not all marked with `@check` raises a `TypeError` with their names."""
    with pytest.raises(TypeError) as error_info:

        class BrokenAssert(ObjectAssert[Money]):
            """An assertion class with methods that are not marked with `@check`."""

            @check
            def is_expensive(self) -> None:
                """Check nothing, as a method marked with `@check`."""

            def has_currency(self, expected: str) -> None:
                """
                Check nothing, as a public method without `@check`.

                Args:
                    expected: Not used.
                """

            def is_cheap(self) -> None:
                """Check nothing, as a second public method without `@check`."""

    assert str(error_info.value) == (
        "test_custom_assertion_class_rejects_public_methods_without_check.<locals>.BrokenAssert "
        "must mark every public method with @check, missing on has_currency, is_cheap"
    )


def test_custom_assertion_class_allows_other_members_without_check() -> None:
    """Properties, static methods, class methods and private methods do not need `@check`."""

    class HelpfulAssert(ObjectAssert[Money]):
        """An assertion class with members that are not checks."""

        @property
        def amount(self) -> int:
            """The amount of the checked money."""
            return self.actual.amount

        @staticmethod
        def limit() -> int:
            """
            Return the limit for expensive amounts.

            Returns:
                The limit.
            """
            return 100

        @classmethod
        def currency(cls) -> str:
            """
            Return the default currency.

            Returns:
                The currency.
            """
            return "EUR"

        def _helper(self) -> None:
            """Do nothing, as a private method."""

    assertion = HelpfulAssert(Money(150, "EUR"))

    assert assertion.amount == 150
    assert HelpfulAssert.limit() == 100
    assert HelpfulAssert.currency() == "EUR"


def test_assertion_classes_of_stepline_do_not_need_check() -> None:
    """Classes of stepline itself are exempt, as they do not use `@check` yet."""

    class BuiltInAssert(ObjectAssert[Money]):
        """An assertion class that pretends to belong to stepline."""

        __module__ = "stepline.assertions._types._built_in_assert"

        def is_expensive(self) -> Self:
            """
            Check nothing, as a public method without `@check`.

            Returns:
                This assertion.
            """
            return self

    assertion = BuiltInAssert(Money(150, "EUR"))

    assert assertion.is_expensive() is assertion


@pytest.mark.parametrize(
    ("bound_type", "instance_type"),
    [
        pytest.param(Money, Money, id="class"),
        pytest.param(Collection[int], Collection, id="generic-type"),
        pytest.param(Callable[..., object], Callable, id="callable"),
        pytest.param(bytes | bytearray, bytes | bytearray, id="union-of-classes"),
    ],
)
def test_instance_type_is_a_type_that_isinstance_can_check(bound_type: object, instance_type: object) -> None:
    """
    The bound type becomes a class or a union of classes that values can be checked against.

    Args:
        bound_type: The type that an assertion class is bound to.
        instance_type: The type that values of the class are checked against.
    """
    assert _instance_type(bound_type) == instance_type


@pytest.mark.parametrize(
    "bound_type",
    [
        pytest.param(GenericAssert._bound_type, id="type-parameter"),
        pytest.param(Any, id="any"),
        pytest.param(Collection[int] | None, id="union-with-a-generic-member"),
        pytest.param(typing.Literal["EUR"], id="literal"),
    ],
)
def test_instance_type_is_none_if_there_is_nothing_to_check(bound_type: object) -> None:
    """
    A bound type that `isinstance` cannot check against gives `None`, so values of the class are not checked.

    Args:
        bound_type: The type that an assertion class is bound to.
    """
    assert _instance_type(bound_type) is None
