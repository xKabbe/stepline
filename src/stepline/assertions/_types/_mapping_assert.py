"""Assertions for mappings."""

from collections.abc import Collection, Mapping
from datetime import date
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING, Any, Self, overload

from stepline.assertions._object_assert import ObjectAssert, _assertion_with, _class_of_expected_type, _conversion
from stepline.assertions._sized_assert import SizedAssert

if TYPE_CHECKING:
    from stepline.assertions._types._boolean_assert import BooleanAssert
    from stepline.assertions._types._bytes_assert import BytesAssert
    from stepline.assertions._types._collection_assert import CollectionAssert
    from stepline.assertions._types._date_assert import DateAssert
    from stepline.assertions._types._exception_assert import ExceptionAssert
    from stepline.assertions._types._number_assert import NumberAssert
    from stepline.assertions._types._path_assert import PathAssert
    from stepline.assertions._types._string_assert import StringAssert


class MappingAssert[K, V](SizedAssert[Mapping[K, V]]):
    """
    Assertions for mappings: dictionaries and other mappings, for example JSON responses or configuration.

    `assert_that` returns this class for every `Mapping`, such as a `dict`, an `OrderedDict` or the headers of an HTTP
    response.

    The mapping checks, grouped by what they look at:

    - Keys: `contains_key`, `does_not_contain_key`, `contains_keys`, `contains_only_keys`
    - Values: `contains_value`, `does_not_contain_value`
    - Entries: `contains_entry`, `does_not_contain_entry`, `contains_entries`
    - Conversion: `value_at`, which returns the assertions for the value under a key

    The length checks of `SizedAssert`, such as `is_empty` or `has_length`, count the keys, and all generic checks of
    `ObjectAssert` are available as well.

    Keys are looked up with `in`, so a mapping with its own lookup, such as case-insensitive headers, works as
    expected. Values are compared with `==`. `contains_entries` checks the given entries and ignores all others, which
    makes it the typical check for API responses. A nested mapping must be equal as a whole. To check single values
    inside it, use `value_at` with the type of the value, which switches the chain to the value under a key. Failure
    messages compare the expected keys or entries with the ones that the mapping has, and name the missing keys.

    Every check returns the assertion itself, so checks can be chained. A failed check raises `AssertionFailedError`.

    Examples:
        ```python
        assert_that(response.json(), description="response").contains_keys("id", "name").does_not_contain_key(
            "password"
        )
        assert_that(response.json()).contains_entries({"status": "ok", "count": 3})
        assert_that(response.headers).contains_entry("content-type", "application/json")
        assert_that(response.json(), description="response").value_at("user", dict).contains_entry("name", "Ada")
        ```
    """

    def contains_key(self, key: object) -> Self:
        """
        Check that the mapping has the given key.

        The failure message lists the keys that the mapping has, shortened if there are many.

        Examples:
            ```python
            assert_that(response.json()).contains_key("id")
            ```

        Args:
            key: The key that the mapping must have.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the mapping does not have the key.
        """
        __tracebackhide__ = True

        if key not in self._actual:
            self._fail(check="to contain the key", expected=key, found=list(self._actual.keys()))
        return self

    def does_not_contain_key(self, key: object) -> Self:
        """
        Check that the mapping does not have the given key.

        Examples:
            ```python
            assert_that(user.to_dict()).does_not_contain_key("password")
            ```

        Args:
            key: The key that the mapping must not have.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the mapping has the key.
        """
        __tracebackhide__ = True

        if key in self._actual:
            self._fail(check="not to contain the key", expected=key, found=list(self._actual.keys()), negated=True)
        return self

    def contains_keys(self, *keys: object) -> Self:
        """
        Check that the mapping has every one of the given keys, and maybe others.

        The failure message names the missing keys and lists the keys that the mapping has.

        Examples:
            ```python
            assert_that(response.json()).contains_keys("id", "name", "email")
            ```

        Args:
            keys: The keys that the mapping must have.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If one of the keys is missing.
            ValueError: If no keys are given.
        """
        __tracebackhide__ = True

        if not keys:
            raise ValueError("at least one key must be given")

        missing = [key for key in keys if key not in self._actual]

        if missing:
            self._fail(
                check="to contain the keys", expected=list(keys), found=list(self._actual), details={"missing": missing}
            )
        return self

    def contains_only_keys(self, *keys: object) -> Self:
        """
        Check that the mapping has exactly the given keys, in any order.

        Without any keys, the check passes only for an empty mapping. The failure message names the missing keys and the
        unexpected ones.

        Examples:
            ```python
            assert_that(config.to_dict()).contains_only_keys("host", "port", "timeout")
            ```

        Args:
            keys: The keys that the mapping must consist of.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If a key is missing or the mapping has other keys.
        """
        __tracebackhide__ = True

        missing = [key for key in keys if key not in self._actual]
        unexpected = [key for key in self._actual if key not in keys]

        details: dict[str, list] = {}

        if missing:
            details["missing"] = missing
        if unexpected:
            details["unexpected"] = unexpected

        if missing or unexpected:
            self._fail(check="to contain only the keys", expected=list(keys), found=list(self._actual), details=details)
        return self

    def contains_value(self, value: object) -> Self:
        """
        Check that one of the values of the mapping is equal to the given value, whatever its key.

        The failure message lists the values that the mapping has, shortened if there are many.

        Examples:
            ```python
            assert_that(user.roles_by_team).contains_value("admin")
            ```

        Args:
            value: The value that the mapping must have under any key.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If no value of the mapping is equal to the given value.
        """
        __tracebackhide__ = True

        actual_values = list(self._actual.values())

        if value not in actual_values:
            self._fail(check="to contain the value", expected=value, found=actual_values)
        return self

    def does_not_contain_value(self, value: object) -> Self:
        """
        Check that no value of the mapping is equal to the given value, whatever its key.

        The failure message names the keys under which the value appears.

        Examples:
            ```python
            assert_that(response.json()).does_not_contain_value(None)
            ```

        Args:
            value: The value that must not appear under any key.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If a value of the mapping is equal to the given value.
        """
        __tracebackhide__ = True

        actual_values = list(self._actual.values())

        if value in actual_values:
            self._fail(
                check="not to contain the value",
                expected=value,
                found=actual_values,
                negated=True,
                details={"keys": [key for key, item in self._actual.items() if item == value]},
            )
        return self

    def contains_entry(self, key: object, value: object) -> Self:
        """
        Check that the mapping has the given key, with a value equal to the given value.

        The failure message shows the value that the key has, or names the key as missing.

        Examples:
            ```python
            assert_that(response.json()).contains_entry("status", "ok")
            ```

        Args:
            key: The key that the mapping must have.
            value: The value that the key must have.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the key is missing or has another value.
        """
        __tracebackhide__ = True

        check = "to contain the entry"

        if key not in self._actual:
            self._fail(check=check, expected={key: value}, details={"missing": [key]})

        if self._actual.get(key) != value:
            self._fail(check=check, expected={key: value}, found={key: self._actual.get(key)})
        return self

    def does_not_contain_entry(self, key: object, value: object) -> Self:
        """
        Check that the mapping does not have the given key with a value equal to the given value.

        The check passes if the key is missing or has another value.

        Examples:
            ```python
            assert_that(user.to_dict()).does_not_contain_entry("role", "admin")
            ```

        Args:
            key: The key to look at.
            value: The value that the key must not have.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the key has a value equal to the given value.
        """
        __tracebackhide__ = True

        if key in self._actual and self._actual.get(key) == value:
            self._fail(
                check="not to contain the entry",
                expected={key: value},
                found={key: self._actual.get(key)},
                negated=True,
            )
        return self

    def contains_entries(self, expected: Mapping[object, object]) -> Self:
        """
        Check that the mapping has every one of the given entries, and maybe others.

        This is the typical check for API responses: it checks the fields that matter and ignores the rest. Values are
        compared with `==`, so a nested mapping must be equal as a whole, not only contain the given entries. The
        failure message compares the given entries with the ones that the mapping has under the same keys, and names
        the missing keys.

        Examples:
            ```python
            assert_that(response.json()).contains_entries({"status": "ok", "user": {"id": 7, "name": "Ada"}})
            ```

        Args:
            expected: The entries that the mapping must have.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If a key is missing or has another value.
            ValueError: If no entries are given.
        """
        __tracebackhide__ = True

        if len(expected) == 0:
            raise ValueError("at least one entry must be given")

        missing = [key for key in expected if key not in self._actual]
        found = {key: self._actual.get(key) for key in expected if key in self._actual}

        if missing or any(found[key] != value for key, value in expected.items() if key in found):
            self._fail(
                check="to contain the entries",
                expected=dict(expected),
                found=found,
                details={"missing": missing} if missing else None,
            )
        return self

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def value_at[A: ObjectAssert[Any]](self, key: object, *, using: type[A]) -> A: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def value_at(self, key: object, expected_type: type[bool]) -> BooleanAssert: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def value_at[N: int | float | Decimal | Fraction](self, key: object, expected_type: type[N]) -> NumberAssert[N]: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def value_at(self, key: object, expected_type: type[str]) -> StringAssert: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def value_at(self, key: object, expected_type: type[bytes | bytearray]) -> BytesAssert: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def value_at(self, key: object, expected_type: type[Mapping[Any, Any]]) -> MappingAssert[Any, Any]: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def value_at(self, key: object, expected_type: type[Collection[Any]]) -> CollectionAssert[Any]: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def value_at(self, key: object, expected_type: type[Path]) -> PathAssert: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def value_at(self, key: object, expected_type: type[date]) -> DateAssert: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def value_at(self, key: object, expected_type: type[BaseException]) -> ExceptionAssert: ...

    # noinspection PyOverloads
    # noinspection PyMissingOrEmptyDocstring
    @overload
    def value_at[T](self, key: object, expected_type: type[T]) -> ObjectAssert[T]: ...

    @_conversion(_class_of_expected_type)
    def value_at(
        self, key: object, expected_type: type = object, *, using: type[ObjectAssert[Any]] | None = None
    ) -> ObjectAssert[Any]:
        """
        Check that the mapping has the key with a value of the given type, and return the assertions for the value.

        The value gets the assertion class that `assert_that` would choose for it, so all checks of its type are
        available: `NumberAssert` for a number, `StringAssert` for a string, `MappingAssert` for a nested mapping and so
        on. After the conversion, the chain checks the value and not the mapping, so checks on the mapping come first.

        The expected type tells type checkers which checks the value offers, as they only know the value type of the
        mapping, which is often `Any` for JSON. The value is checked with `isinstance` first, so the type must be a
        class such as `int`, `str`, `dict` or `list`, not a generic alias such as `list[str]`. Use `object` for a value
        of any type, for example one that must be `None`. The assertion class still follows the value itself, so `True`
        gets a `BooleanAssert` even if `int` was given.

        For a custom assertion class, pass it with `using=` instead of the expected type. The value is then checked
        against the type the class is bound to, such as `Money` for `ObjectAssert[Money]`, and gets an assertion of that
        class.

        The value is named by its path in failure messages, built on the description of the mapping, for example
        `response['user']` for the key "user" of a mapping described as "response". Without a description, the path is
        `['user']`. Conversions can be chained into nested mappings, and a missing key in the middle is reported by the
        mapping it is missing from, named by its path.

        Examples:
            ```python
            assert_that(response.json()).value_at("status", int).is_equal_to(200)
            assert_that(response.json()).value_at("items", list).has_length(3).contains("apple")
            assert_that(response.json(), description="response").value_at("user", dict).contains_entry("name", "Ada")
            assert_that(response.json()).value_at("deleted_at", object).is_none()
            assert_that(order).value_at("price", using=MoneyAssert).has_currency("EUR").is_expensive()
            ```

        Args:
            key: The key whose value is checked.
            expected_type: The type that the value must have, or `object` for a value of any type.
            using: A custom assertion class for the value, instead of the class that fits its type.

        Returns:
            The assertions for the value, of the class given by `using`, or else of the class that fits its type.

        Raises:
            AssertionFailedError: If the mapping does not have the key, or the value is not of the expected type or of
                the type that `using` is bound to.
            TypeError: If `using` is not a subclass of `ObjectAssert`.
        """
        __tracebackhide__ = True

        self.contains_key(key)

        value = self._actual.get(key)
        path = f"{self._description or ''}[{key!r}]"

        ObjectAssert(value, description=path).is_instance_of(expected_type)

        if using is not None:
            return _assertion_with(value, using=using, description=path)

        from stepline.assertions._assert_that import assert_that

        return assert_that(value, description=path)
