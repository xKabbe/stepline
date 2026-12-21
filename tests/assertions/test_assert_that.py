"""Tests for the entry point that picks the assertion class for a value."""

import re
from collections import OrderedDict
from collections.abc import Collection, Mapping
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any, assert_type

import pytest

from stepline import assert_that
from stepline.assertions import (
    BooleanAssert,
    BytesAssert,
    CallableAssert,
    CollectionAssert,
    DateAssert,
    ExceptionAssert,
    MappingAssert,
    NumberAssert,
    ObjectAssert,
    PathAssert,
    StringAssert,
    check,
    fail_check,
)
from stepline.assertions._assert_that import assertion_class_for
from stepline.errors import AssertionFailedError


@pytest.mark.parametrize(
    ("actual", "expected_type"),
    [
        pytest.param(True, BooleanAssert, id="bool"),
        pytest.param(1, NumberAssert, id="int"),
        pytest.param(1.5, NumberAssert, id="float"),
        pytest.param(Decimal("1.5"), NumberAssert, id="decimal"),
        pytest.param(Fraction(1, 2), NumberAssert, id="fraction"),
        pytest.param("hello world", StringAssert, id="str"),
        pytest.param(b"hello world", BytesAssert, id="bytes"),
        pytest.param(bytearray(b"hello world"), BytesAssert, id="bytearray"),
        pytest.param({"foo": "bar"}, MappingAssert, id="dict"),
        pytest.param([1, 2], CollectionAssert, id="list"),
        pytest.param((1, 2), CollectionAssert, id="tuple"),
        pytest.param({1, 2}, CollectionAssert, id="set"),
        pytest.param(Path("file.txt"), PathAssert, id="path"),
        pytest.param(date(2026, 1, 1), DateAssert, id="date"),
        pytest.param(ValueError("ohhh"), ExceptionAssert, id="exception"),
        pytest.param(len, CallableAssert, id="function"),
        pytest.param(int, CallableAssert, id="class"),
        pytest.param(None, ObjectAssert, id="none"),
        pytest.param(object(), ObjectAssert, id="object"),
    ],
)
def test_returns_the_assertion_for_the_value_type(actual: object, expected_type: type[ObjectAssert[Any]]) -> None:
    """
    Every value gets the assertion class that fits its type, with `ObjectAssert` as fallback.

    Args:
        actual: A value of one of the supported types, or of any other type.
        expected_type: The assertion class that fits the type of the value.
    """
    assert type(assert_that(actual)) is expected_type


@pytest.mark.parametrize(
    ("actual", "expected_type"),
    [
        pytest.param(OrderedDict([("a", 1)]), MappingAssert, id="ordered-dict"),
        pytest.param(datetime(2026, 1, 1, 12, 0), DateAssert, id="datetime"),
        pytest.param(KeyError("key"), ExceptionAssert, id="key-error"),
    ],
)
def test_returns_the_assertion_of_the_base_type_for_subclasses(
    actual: object, expected_type: type[ObjectAssert[Any]]
) -> None:
    """
    Subclasses of a known type get the assertion class of that type.

    Args:
        actual: A value whose type is a subclass of a known type.
        expected_type: The assertion class of the known base type.
    """
    assert type(assert_that(actual)) is expected_type


def test_has_the_matching_static_type() -> None:
    """The type checker sees the same assertion class that `assert_that` returns at runtime."""
    assert_type(assert_that(True), BooleanAssert)
    assert_type(assert_that(4), NumberAssert[int])  # ty: ignore[type-assertion-failure]
    assert_type(assert_that(4.5), NumberAssert[float])  # ty: ignore[type-assertion-failure]
    assert_type(assert_that("lorem ipsum"), StringAssert)
    assert_type(assert_that(b"lorem ipsum"), BytesAssert)
    assert_type(assert_that({str(1): 1}), MappingAssert[str, int])
    assert_type(assert_that([1, "2"]), CollectionAssert[int | str])
    assert_type(assert_that(Path("report.json")), PathAssert)
    assert_type(assert_that(date(2027, 1, 1)), DateAssert)
    assert_type(assert_that(ValueError("nooo")), ExceptionAssert)
    assert_type(assert_that(type), CallableAssert)
    assert_type(assert_that(None), ObjectAssert[None])


def test_passes_the_description_to_the_assertion() -> None:
    """The description given to `assert_that` reaches the assertion."""
    description = "status code"
    assertion = assert_that(4, description=description)

    assert assertion._description == description


def test_accepts_the_description_only_as_keyword_argument() -> None:
    """The description must be given by name, so that it cannot be mistaken for another value."""
    with pytest.raises(TypeError, match="positional argument"):
        assert_that(4, "count")  # ty: ignore[no-matching-overload]


@pytest.mark.parametrize(
    ("expected_type", "assertion_class"),
    [
        pytest.param(bool, BooleanAssert, id="bool"),
        pytest.param(int, NumberAssert, id="int"),
        pytest.param(str, StringAssert, id="str"),
        pytest.param(list, CollectionAssert, id="list"),
        pytest.param(dict, MappingAssert, id="dict"),
        pytest.param(Mapping, MappingAssert, id="abstract-type"),
        pytest.param(OrderedDict, MappingAssert, id="subclass"),
        pytest.param(object, ObjectAssert, id="object"),
        pytest.param(complex, ObjectAssert, id="type-without-own-assertion"),
    ],
)
def test_assertion_class_for_a_type_is_the_one_for_its_values(
    expected_type: type[object], assertion_class: type[ObjectAssert[Any]]
) -> None:
    """
    The class for a type is the one that `assert_that` chooses for its values, or `ObjectAssert` for other types.

    Args:
        expected_type: A type of values.
        assertion_class: The assertion class for values of that type.
    """
    assert assertion_class_for(expected_type) is assertion_class


@dataclass(frozen=True)
class Money:
    """An amount of money, as a type of the tested project."""

    amount: int
    currency: str


class MoneyAssert(ObjectAssert[Money]):
    """Assertions for amounts of money, as a custom assertion class."""

    @check
    def is_expensive(self) -> None:
        """Check that the amount is above 100."""
        if self.actual.amount <= 100:
            fail_check("to be expensive", details={"limit": 100})


class AnyAssert(ObjectAssert[Any]):
    """Assertions for values of any type, bound to `Any`."""


class GenericAssert[V](ObjectAssert[V]):
    """Assertions for values of any type, as the type stays open."""


def test_using_returns_the_given_assertion_class() -> None:
    """With `using=`, the value gets the given class with the value and the description."""
    value = Money(150, "EUR")
    assertion = assert_that(value, using=MoneyAssert, description="price")

    assert type(assertion) is MoneyAssert
    assert assertion.actual is value
    assert assertion._description == "price"


def test_using_has_the_given_class_as_static_type() -> None:
    """The type checker sees the class given with `using=`, so that editors offer its checks."""
    assert_type(assert_that(Money(150, "EUR"), using=MoneyAssert), MoneyAssert)
    assert_type(assert_that("text", using=StringAssert), StringAssert)
    assert_type(assert_that(Money(150, "EUR"), using=MoneyAssert).is_expensive(), MoneyAssert)


@pytest.mark.parametrize(
    ("actual", "assertion_class"),
    [
        pytest.param(Money(150, "EUR"), MoneyAssert, id="custom-class"),
        pytest.param("text", StringAssert, id="built-in-class"),
        pytest.param(b"text", BytesAssert, id="union-first-member"),
        pytest.param(bytearray(b"text"), BytesAssert, id="union-second-member"),
        pytest.param("text", CollectionAssert, id="origin-of-a-generic-type"),
        pytest.param("text", AnyAssert, id="bound-to-any"),
        pytest.param("text", GenericAssert, id="open-type"),
        pytest.param(None, ObjectAssert, id="object-assert"),
    ],
)
def test_using_passes_for_a_value_of_the_bound_type(actual: object, assertion_class: type[ObjectAssert[Any]]) -> None:
    """
    A value of the type that the class is bound to gets the class, and classes with an open type take any value.

    Args:
        actual: The value to check.
        assertion_class: The class given with `using=`.
    """
    assert type(assert_that(actual, using=assertion_class)) is assertion_class


@pytest.mark.parametrize(
    ("actual", "assertion_class", "expected_type"),
    [
        pytest.param("150 EUR", MoneyAssert, Money, id="custom-class"),
        pytest.param(150, StringAssert, str, id="built-in-class"),
        pytest.param("text", BytesAssert, bytes | bytearray, id="union"),
        pytest.param(150, CollectionAssert, Collection, id="origin-of-a-generic-type"),
    ],
)
def test_using_fails_for_a_value_of_another_type(
    actual: object, assertion_class: type[ObjectAssert[Any]], expected_type: object
) -> None:
    """
    A value of another type than the class is bound to fails as with `is_instance_of`.

    Args:
        actual: The value to check.
        assertion_class: The class given with `using=`.
        expected_type: The type that the value is checked against.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        assert_that(actual, using=assertion_class, description="price")

    assert error_info.value.failure.check == "to be an instance of"
    assert error_info.value.failure.actual == actual
    assert error_info.value.failure.expected == expected_type
    assert error_info.value.failure.found is type(actual)
    assert error_info.value.failure.description == "price"


@pytest.mark.parametrize(
    "using",
    [
        pytest.param(int, id="other-class"),
        pytest.param(MoneyAssert(Money(150, "EUR")), id="instance"),
        pytest.param("MoneyAssert", id="name"),
    ],
)
def test_using_rejects_what_is_not_an_assertion_class(using: object) -> None:
    """
    `using=` raises a `TypeError` for anything that is not a subclass of `ObjectAssert`.

    Args:
        using: What is given instead of an assertion class.
    """
    with pytest.raises(TypeError, match=f"^using must be a subclass of ObjectAssert, not {re.escape(repr(using))}$"):
        assert_that(Money(150, "EUR"), using=using)  # ty: ignore[invalid-argument-type]
