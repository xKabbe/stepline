"""The `assert_that` entry point, which picks the assertion class for the type of a value."""

from collections.abc import Callable, Collection, Mapping
from datetime import date
from decimal import Decimal
from fractions import Fraction
from functools import singledispatch
from pathlib import Path
from typing import Any, overload

from stepline.assertions._object_assert import ObjectAssert, _assertion_with
from stepline.assertions._types._boolean_assert import BooleanAssert
from stepline.assertions._types._bytes_assert import BytesAssert
from stepline.assertions._types._callable_assert import CallableAssert
from stepline.assertions._types._collection_assert import CollectionAssert
from stepline.assertions._types._date_assert import DateAssert
from stepline.assertions._types._exception_assert import ExceptionAssert
from stepline.assertions._types._mapping_assert import MappingAssert
from stepline.assertions._types._number_assert import NumberAssert
from stepline.assertions._types._path_assert import PathAssert
from stepline.assertions._types._string_assert import StringAssert


# noinspection PyOverloads
# noinspection PyMissingOrEmptyDocstring
@overload
def assert_that[A: ObjectAssert[Any]](actual: object, *, using: type[A], description: str | None = None) -> A: ...


# noinspection PyOverloads
# noinspection PyMissingOrEmptyDocstring
@overload
def assert_that(actual: bool, *, description: str | None = None) -> BooleanAssert: ...


# noinspection PyOverloads
# noinspection PyMissingOrEmptyDocstring
@overload
def assert_that[N: int | float | Decimal | Fraction](
    actual: N, *, description: str | None = None
) -> NumberAssert[N]: ...


# noinspection PyOverloads
# noinspection PyMissingOrEmptyDocstring
@overload
def assert_that(actual: str, *, description: str | None = None) -> StringAssert: ...


# noinspection PyOverloads
# noinspection PyMissingOrEmptyDocstring
@overload
def assert_that(actual: bytes | bytearray, *, description: str | None = None) -> BytesAssert: ...


# noinspection PyOverloads
# noinspection PyMissingOrEmptyDocstring
@overload
def assert_that[K, V](actual: Mapping[K, V], *, description: str | None = None) -> MappingAssert[K, V]: ...


# noinspection PyOverloads
# noinspection PyMissingOrEmptyDocstring
@overload
def assert_that[E](actual: Collection[E], *, description: str | None = None) -> CollectionAssert[E]: ...


# noinspection PyOverloads
# noinspection PyMissingOrEmptyDocstring
@overload
def assert_that(actual: Path, *, description: str | None = None) -> PathAssert: ...


# noinspection PyOverloads
# noinspection PyMissingOrEmptyDocstring
@overload
def assert_that(actual: date, *, description: str | None = None) -> DateAssert: ...


# noinspection PyOverloads
# noinspection PyMissingOrEmptyDocstring
@overload
def assert_that(actual: BaseException, *, description: str | None = None) -> ExceptionAssert: ...


# noinspection PyOverloads
# noinspection PyMissingOrEmptyDocstring
@overload
def assert_that(actual: Callable[..., object], *, description: str | None = None) -> CallableAssert: ...


# noinspection PyOverloads
# noinspection PyMissingOrEmptyDocstring
@overload
def assert_that[T](actual: T, *, description: str | None = None) -> ObjectAssert[T]: ...


def assert_that(
    actual: object, *, using: type[ObjectAssert[Any]] | None = None, description: str | None = None
) -> ObjectAssert[Any]:
    """
    Start an assertion on a value.

    The returned assertion class depends on the type of the value, so only checks that fit the value are available, e.g.
    number checks for numbers and string checks for strings. Values without a type-specific class get the generic
    assertions of `ObjectAssert`.

    For a custom assertion class, pass it with `using=`. The value is checked against the type the class is bound to,
    such as `Money` for `ObjectAssert[Money]`, and type checkers know the class, so editors offer its checks.

    Examples:
        ```python
        assert_that(response.status, description="status code").is_equal_to(200)
        assert_that(order.total, using=MoneyAssert).has_currency("EUR").is_expensive()
        ```

    Args:
        actual: The value to check.
        using: A custom assertion class for the value, instead of the class that fits its type.
        description: A name for the value, shown in failure messages, e.g. "status code".

    Returns:
        The assertion of the class given by `using`, or else of the class that matches the type of `actual`.

    Raises:
        AssertionFailedError: If `using` is given and the value is not of the type that the class is bound to.
        TypeError: If `using` is not a subclass of `ObjectAssert`.
    """
    __tracebackhide__ = True

    if using is not None:
        return _assertion_with(actual, using=using, description=description)

    return _assertion_for(actual, description=description)


@singledispatch
def _assertion_for(actual: object, /, *, description: str | None) -> ObjectAssert[Any]:
    """
    Create the assertion class for the type of `actual`.

    The type-specific classes are registered below. This function is the fallback for every other type and returns
    the generic `ObjectAssert`.

    Args:
        actual: The value to check.
        description: A name for the value, shown in failure messages, e.g. "status code".

    Returns:
        The assertion class that matches the type of `actual`.
    """
    return ObjectAssert(actual=actual, description=description)


_assertion_for.register(bool, BooleanAssert)
for _number_type in [int, float, Decimal, Fraction]:
    _assertion_for.register(_number_type, NumberAssert)
_assertion_for.register(str, StringAssert)
for _bytes_type in [bytes, bytearray]:
    _assertion_for.register(_bytes_type, BytesAssert)
_assertion_for.register(Mapping, MappingAssert)
_assertion_for.register(Collection, CollectionAssert)
_assertion_for.register(Path, PathAssert)
_assertion_for.register(date, DateAssert)
_assertion_for.register(BaseException, ExceptionAssert)
_assertion_for.register(Callable, CallableAssert)


def assertion_class_for(expected_type: type) -> type[ObjectAssert[Any]]:
    """
    Return the assertion class that `assert_that` would choose for a value of the given type.

    Args:
        expected_type: The type of a value.

    Returns:
        The registered assertion class for the type, or `ObjectAssert` if there is none.
    """
    implementation = _assertion_for.dispatch(expected_type)
    if isinstance(implementation, type) and issubclass(implementation, ObjectAssert):
        return implementation
    return ObjectAssert
