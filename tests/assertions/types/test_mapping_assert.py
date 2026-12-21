"""Tests for the assertions for mappings."""

from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from typing import assert_type

import pytest

from stepline._core.failure import NotSet
from stepline.assertions import (
    BooleanAssert,
    CollectionAssert,
    MappingAssert,
    NumberAssert,
    ObjectAssert,
    SizedAssert,
    StringAssert,
    check,
    fail_check,
)
from stepline.errors import AssertionFailedError

RESPONSE = {
    "status": 200,
    "name": "Ada",
    "items": ["apple", "pear"],
    "user": {"name": "Ada", "address": {"city": "Berlin"}},
    "active": True,
    "deleted_at": None,
}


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


ORDER = {"total": Money(150, "EUR"), "note": "150 EUR"}


class Headers(Mapping[str, str]):
    """A mapping that finds its keys whatever their case, like the headers of an HTTP response."""

    def __init__(self, **entries: str) -> None:
        """
        Create the headers from the given entries, with underscores in the names turned into dashes.

        Args:
            entries: The headers, by name.
        """
        self._entries = {name.replace("_", "-").title(): value for name, value in entries.items()}

    def __getitem__(self, key: str) -> str:
        """
        Return the value of a header, whatever the case of its name.

        Args:
            key: The name of the header.

        Returns:
            The value of the header.

        Raises:
            KeyError: If there is no header with this name.
        """
        for name, value in self._entries.items():
            if name.lower() == key.lower():
                return value
        raise KeyError(key)

    def __iter__(self) -> Iterator[str]:
        """
        Return the names of the headers, as they were given.

        Returns:
            An iterator over the names.
        """
        return iter(self._entries)

    def __len__(self) -> int:
        """
        Return the number of headers.

        Returns:
            The number of headers.
        """
        return len(self._entries)


# region others


def test_assert_class_is_an_object_assert() -> None:
    """The assertion is an `ObjectAssert`, so all generic checks work on mappings."""
    assert issubclass(MappingAssert, ObjectAssert)


def test_assert_class_is_a_sized_assert() -> None:
    """The assertion is a `SizedAssert`, so all length checks work on collections."""
    assert issubclass(MappingAssert, SizedAssert)


@pytest.mark.parametrize(
    ("actual", "key"),
    [
        pytest.param({"id": 7, "name": "Ada"}, "id", id="string-key"),
        pytest.param({1: "one", 2: "two"}, 1.0, id="equal-key-of-another-type"),
        pytest.param({None: "none"}, None, id="none-as-key"),
        pytest.param(Headers(content_type="application/json"), "content-type", id="mapping-with-its-own-lookup"),
    ],
)
def test_assertion_contains_key_passes_for_a_contained_key(actual: Mapping[object, object], key: object) -> None:
    """
    The check passes if the mapping has the key, looked up with `in`, so a mapping with its own lookup works too.

    Args:
        actual: A mapping with the key.
        key: The key to look for.
    """
    MappingAssert(actual).contains_key(key)


@pytest.mark.parametrize(
    ("actual", "key", "keys"),
    [
        pytest.param({"code": 404, "message": "not found"}, "status", ["code", "message"], id="missing-key"),
        pytest.param({"id": 7}, "ID", ["id"], id="other-case"),
        pytest.param({"admin": "role"}, "role", ["admin"], id="value-is-not-a-key"),
        pytest.param({}, "id", [], id="empty-mapping"),
        pytest.param(Headers(content_type="text/html"), "accept", ["Content-Type"], id="mapping-with-its-own-lookup"),
    ],
)
def test_assertion_contains_key_fails_and_lists_the_keys_of_the_mapping(
    actual: Mapping[object, object], key: object, keys: list[object]
) -> None:
    """
    The check fails if the mapping does not have the key, and lists the keys that it has.

    Args:
        actual: A mapping without the key.
        key: The key to look for.
        keys: The keys of the mapping, as the failure shows them.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        MappingAssert(actual).contains_key(key)

    assert error_info.value.failure.check == "to contain the key"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is key
    assert error_info.value.failure.found == keys
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("actual", "key"),
    [
        pytest.param({"id": 7, "name": "Ada"}, "password", id="missing-key"),
        pytest.param({"id": 7}, "ID", id="other-case"),
        pytest.param({"admin": "password"}, "password", id="value-is-not-a-key"),
        pytest.param({}, "password", id="empty-mapping"),
    ],
)
def test_assertion_does_not_contain_key_passes_for_a_missing_key(actual: Mapping[object, object], key: object) -> None:
    """
    The check passes if the mapping does not have the key.

    Args:
        actual: A mapping without the key.
        key: The key that must not be there.
    """
    MappingAssert(actual).does_not_contain_key(key)


@pytest.mark.parametrize(
    ("actual", "key", "keys"),
    [
        pytest.param({"id": 7, "password": "secret"}, "password", ["id", "password"], id="contained-key"),
        pytest.param({1: "one", 2: "two"}, 1.0, [1, 2], id="equal-key-of-another-type"),
        pytest.param(Headers(set_cookie="id=7"), "SET-COOKIE", ["Set-Cookie"], id="mapping-with-its-own-lookup"),
    ],
)
def test_assertion_does_not_contain_key_fails_and_lists_the_keys_of_the_mapping(
    actual: Mapping[object, object], key: object, keys: list[object]
) -> None:
    """
    The check fails if the mapping has the key, and lists the keys that it has, so that the matching one stands out.

    Args:
        actual: A mapping with the key.
        key: The key that must not be there.
        keys: The keys of the mapping, as the failure shows them.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        MappingAssert(actual).does_not_contain_key(key)

    assert error_info.value.failure.check == "not to contain the key"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is key
    assert error_info.value.failure.found == keys
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("actual", "keys"),
    [
        pytest.param({"id": 7, "name": "Ada", "email": "ada@example.com"}, ("id", "name"), id="some-keys"),
        pytest.param({"id": 7, "name": "Ada"}, ("name", "id"), id="all-keys-in-another-order"),
        pytest.param({"id": 7}, ("id", "id"), id="key-given-twice"),
        pytest.param(Headers(content_type="text/html"), ("content-type",), id="mapping-with-its-own-lookup"),
    ],
)
def test_assertion_contains_keys_passes_if_every_key_is_contained(
    actual: Mapping[object, object], keys: tuple[object, ...]
) -> None:
    """
    The check passes if the mapping has every given key, in any order and with other keys around.

    Args:
        actual: A mapping with all the keys.
        keys: The keys to look for.
    """
    MappingAssert(actual).contains_keys(*keys)


@pytest.mark.parametrize(
    ("actual", "keys", "missing"),
    [
        pytest.param({"id": 7, "name": "Ada"}, ("id", "role"), ["role"], id="one-missing"),
        pytest.param({"id": 7}, ("role", "email"), ["role", "email"], id="several-missing-in-the-given-order"),
        pytest.param({}, ("id", "name"), ["id", "name"], id="empty-mapping"),
    ],
)
def test_assertion_contains_keys_fails_and_names_the_missing_keys(
    actual: Mapping[object, object], keys: tuple[object, ...], missing: list[object]
) -> None:
    """
    The check fails if a key is missing, names the missing keys in the given order and lists the keys of the mapping.

    Args:
        actual: A mapping without some of the keys.
        keys: The keys to look for.
        missing: The keys that the mapping does not have.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        MappingAssert(actual).contains_keys(*keys)

    assert error_info.value.failure.check == "to contain the keys"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == list(keys)
    assert error_info.value.failure.found == list(actual)
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"missing": missing}


def test_assertion_contains_keys_rejects_no_keys() -> None:
    """Without keys, the check would always pass, so it is a mistake in the test."""
    with pytest.raises(ValueError, match="at least one key must be given"):
        MappingAssert({"id": 7}).contains_keys()


@pytest.mark.parametrize(
    ("actual", "keys"),
    [
        pytest.param({"host": "localhost", "port": 8080}, ("host", "port"), id="same-keys"),
        pytest.param({"host": "localhost", "port": 8080}, ("port", "host"), id="other-order"),
        pytest.param({"host": "localhost"}, ("host", "host"), id="key-given-twice"),
        pytest.param({}, (), id="empty-mapping-without-keys"),
    ],
)
def test_assertion_contains_only_keys_passes_for_exactly_the_given_keys(
    actual: Mapping[object, object], keys: tuple[object, ...]
) -> None:
    """
    The check passes if the mapping has the given keys and no others, in any order, and without keys if it is empty.

    Args:
        actual: A mapping with exactly the keys.
        keys: The keys that the mapping must consist of.
    """
    MappingAssert(actual).contains_only_keys(*keys)


@pytest.mark.parametrize(
    ("actual", "keys", "details"),
    [
        pytest.param({"host": "localhost"}, ("host", "port"), {"missing": ["port"]}, id="missing"),
        pytest.param(
            {"host": "localhost", "port": 8080, "debug": True},
            ("host", "port"),
            {"unexpected": ["debug"]},
            id="unexpected",
        ),
        pytest.param(
            {"host": "localhost", "debug": True},
            ("host", "port"),
            {"missing": ["port"], "unexpected": ["debug"]},
            id="missing-and-unexpected",
        ),
        pytest.param({"host": "localhost"}, (), {"unexpected": ["host"]}, id="no-keys-for-a-mapping-that-is-not-empty"),
    ],
)
def test_assertion_contains_only_keys_fails_and_names_the_missing_and_unexpected_keys(
    actual: Mapping[object, object], keys: tuple[object, ...], details: dict[str, list[object]]
) -> None:
    """
    The check fails if a key is missing or the mapping has another key, and names them, each only if there are any.

    Args:
        actual: A mapping that does not consist of the keys.
        keys: The keys that the mapping must consist of.
        details: The missing and the unexpected keys, each only if there are any.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        MappingAssert(actual).contains_only_keys(*keys)

    assert error_info.value.failure.check == "to contain only the keys"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == list(keys)
    assert error_info.value.failure.found == list(actual)
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == details


@pytest.mark.parametrize(
    ("actual", "value"),
    [
        pytest.param({"backend": "admin", "frontend": "viewer"}, "admin", id="string-value"),
        pytest.param({"count": 1}, 1.0, id="equal-value-of-another-type"),
        pytest.param({"email": None}, None, id="none"),
        pytest.param({"user": {"id": 7}}, {"id": 7}, id="unhashable-value"),
    ],
)
def test_assertion_contains_value_passes_for_a_contained_value(actual: Mapping[object, object], value: object) -> None:
    """
    The check passes if a value of the mapping is equal to the given value, whatever its key.

    Args:
        actual: A mapping with the value.
        value: The value to look for.
    """
    MappingAssert(actual).contains_value(value)


@pytest.mark.parametrize(
    ("actual", "value", "values"),
    [
        pytest.param({"backend": "viewer", "frontend": "editor"}, "admin", ["viewer", "editor"], id="missing-value"),
        pytest.param({"admin": "viewer"}, "admin", ["viewer"], id="key-is-not-a-value"),
        pytest.param({"user": {"id": 7, "name": "Ada"}}, {"id": 7}, [{"id": 7, "name": "Ada"}], id="nested-value"),
        pytest.param({}, "admin", [], id="empty-mapping"),
    ],
)
def test_assertion_contains_value_fails_and_lists_the_values_of_the_mapping(
    actual: Mapping[object, object], value: object, values: list[object]
) -> None:
    """
    The check fails if no value of the mapping is equal to the given value, and lists the values that it has.

    Args:
        actual: A mapping without the value.
        value: The value to look for.
        values: The values of the mapping, as the failure shows them.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        MappingAssert(actual).contains_value(value)

    assert error_info.value.failure.check == "to contain the value"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == value
    assert error_info.value.failure.found == values
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("actual", "value"),
    [
        pytest.param({"id": 7, "name": "Ada"}, None, id="missing-value"),
        pytest.param({"admin": "viewer"}, "admin", id="key-is-not-a-value"),
        pytest.param({}, None, id="empty-mapping"),
    ],
)
def test_assertion_does_not_contain_value_passes_for_a_missing_value(
    actual: Mapping[object, object], value: object
) -> None:
    """
    The check passes if no value of the mapping is equal to the given value.

    Args:
        actual: A mapping without the value.
        value: The value that must not appear.
    """
    MappingAssert(actual).does_not_contain_value(value)


@pytest.mark.parametrize(
    ("actual", "value", "keys"),
    [
        pytest.param({"id": 7, "email": None}, None, ["email"], id="one-key"),
        pytest.param({"a": None, "b": 1, "c": None}, None, ["a", "c"], id="several-keys"),
        pytest.param({"active": 1}, True, ["active"], id="equal-value-of-another-type"),
    ],
)
def test_assertion_does_not_contain_value_fails_and_names_the_keys_with_the_value(
    actual: Mapping[object, object], value: object, keys: list[object]
) -> None:
    """
    The check fails if a value of the mapping is equal to the given value, and names every key that has it.

    Args:
        actual: A mapping with the value.
        value: The value that must not appear.
        keys: The keys under which the value appears.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        MappingAssert(actual).does_not_contain_value(value)

    assert error_info.value.failure.check == "not to contain the value"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == value
    assert error_info.value.failure.found == list(actual.values())
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {"keys": keys}


@pytest.mark.parametrize(
    ("actual", "key", "value"),
    [
        pytest.param({"status": "ok", "id": 7}, "status", "ok", id="entry"),
        pytest.param({"count": 1}, "count", 1.0, id="equal-value-of-another-type"),
        pytest.param({"email": None}, "email", None, id="none-as-value"),
        pytest.param(Headers(content_type="application/json"), "content-type", "application/json", id="own-lookup"),
    ],
)
def test_assertion_contains_entry_passes_if_the_key_has_the_value(
    actual: Mapping[object, object], key: object, value: object
) -> None:
    """
    The check passes if the mapping has the key and its value is equal to the given value.

    Args:
        actual: A mapping with the entry.
        key: The key to look at.
        value: The value of the key.
    """
    MappingAssert(actual).contains_entry(key, value)


@pytest.mark.parametrize(
    ("actual", "key", "value", "found"),
    [
        pytest.param({"status": "error"}, "status", "ok", {"status": "error"}, id="other-value"),
        pytest.param({"email": None}, "email", "", {"email": None}, id="none-is-not-empty"),
    ],
)
def test_assertion_contains_entry_fails_and_shows_the_value_of_the_key(
    actual: Mapping[object, object], key: object, value: object, found: dict[object, object]
) -> None:
    """
    The check fails if the key has another value, and shows the entry that the mapping has.

    Args:
        actual: A mapping whose key has another value.
        key: The key to look at.
        value: The value that the key should have.
        found: The entry that the mapping has for the key.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        MappingAssert(actual).contains_entry(key, value)

    assert error_info.value.failure.check == "to contain the entry"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == {key: value}
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("actual", "key", "value"),
    [
        pytest.param({"id": 7}, "status", "ok", id="missing-key"),
        pytest.param({"state": "ok"}, "status", "ok", id="value-under-another-key"),
        pytest.param({}, "status", "ok", id="empty-mapping"),
    ],
)
def test_assertion_contains_entry_fails_and_names_a_missing_key(
    actual: Mapping[object, object], key: object, value: object
) -> None:
    """
    The check fails if the key is missing, even if the value is there under another key, and names the key as missing.

    Args:
        actual: A mapping without the key.
        key: The key to look at.
        value: The value that the key should have.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        MappingAssert(actual).contains_entry(key, value)

    assert error_info.value.failure.check == "to contain the entry"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == {key: value}
    assert error_info.value.failure.found == NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"missing": [key]}


@pytest.mark.parametrize(
    ("actual", "key", "value"),
    [
        pytest.param({"role": "viewer"}, "role", "admin", id="other-value"),
        pytest.param({"id": 7}, "role", "admin", id="missing-key"),
        pytest.param({"admin": "role"}, "role", "admin", id="key-and-value-swapped"),
        pytest.param({}, "role", "admin", id="empty-mapping"),
    ],
)
def test_assertion_does_not_contain_entry_passes_if_the_key_is_missing_or_has_another_value(
    actual: Mapping[object, object], key: object, value: object
) -> None:
    """
    The check passes if the key is missing or its value differs from the given value.

    Args:
        actual: A mapping without the entry.
        key: The key to look at.
        value: The value that the key must not have.
    """
    MappingAssert(actual).does_not_contain_entry(key, value)


@pytest.mark.parametrize(
    ("actual", "key", "value", "found"),
    [
        pytest.param({"role": "admin", "id": 7}, "role", "admin", {"role": "admin"}, id="equal-entry"),
        pytest.param({"active": 1}, "active", True, {"active": 1}, id="equal-value-of-another-type"),
    ],
)
def test_assertion_does_not_contain_entry_fails_and_shows_the_entry(
    actual: Mapping[object, object], key: object, value: object, found: dict[object, object]
) -> None:
    """
    The check fails if the key has a value equal to the given value, and shows the entry that the mapping has.

    Args:
        actual: A mapping with the entry.
        key: The key to look at.
        value: The value that the key must not have.
        found: The entry that the mapping has for the key.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        MappingAssert(actual).does_not_contain_entry(key, value)

    assert error_info.value.failure.check == "not to contain the entry"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == {key: value}
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param({"status": "ok", "id": 7, "name": "Ada"}, {"status": "ok", "name": "Ada"}, id="some-entries"),
        pytest.param({"status": "ok"}, {"status": "ok"}, id="all-entries"),
        pytest.param(
            {"status": "ok", "user": {"id": 7, "name": "Ada"}},
            {"user": {"id": 7, "name": "Ada"}},
            id="equal-nested-mapping",
        ),
        pytest.param({"count": 1}, {"count": 1.0}, id="equal-value-of-another-type"),
    ],
)
def test_assertion_contains_entries_passes_if_every_entry_is_contained(
    actual: Mapping[object, object], expected: Mapping[object, object]
) -> None:
    """
    The check passes if the mapping has every given entry, and ignores its other keys.

    Args:
        actual: A mapping with all the entries.
        expected: The entries to look for.
    """
    MappingAssert(actual).contains_entries(expected)


@pytest.mark.parametrize(
    ("actual", "expected", "found", "details"),
    [
        pytest.param(
            {"status": 500, "id": 7, "name": "Ada"},
            {"status": 200, "name": "Ada"},
            {"status": 500, "name": "Ada"},
            {},
            id="other-value",
        ),
        pytest.param(
            {"status": 200, "id": 7},
            {"status": 200, "role": "admin"},
            {"status": 200},
            {"missing": ["role"]},
            id="missing-key",
        ),
        pytest.param(
            {"status": 500, "id": 7, "name": "Ada", "tags": []},
            {"status": 200, "name": "Ada", "role": "admin"},
            {"status": 500, "name": "Ada"},
            {"missing": ["role"]},
            id="other-value-and-missing-key",
        ),
        pytest.param(
            {"user": {"id": 7, "name": "Ada"}},
            {"user": {"id": 7}},
            {"user": {"id": 7, "name": "Ada"}},
            {},
            id="nested-mapping-only-partly-equal",
        ),
        pytest.param({}, {"status": "ok"}, {}, {"missing": ["status"]}, id="empty-mapping"),
    ],
)
def test_assertion_contains_entries_fails_and_compares_the_entries_under_the_same_keys(
    actual: Mapping[object, object],
    expected: Mapping[object, object],
    found: dict[object, object],
    details: dict[str, list[object]],
) -> None:
    """
    The check fails if a key is missing or has another value, shows the entries under those keys and names missing keys.

    Args:
        actual: A mapping without some of the entries.
        expected: The entries to look for.
        found: The entries that the mapping has under the given keys, without its other keys.
        details: The missing keys, only if there are any.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        MappingAssert(actual).contains_entries(expected)

    assert error_info.value.failure.check == "to contain the entries"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == dict(expected)
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == details


def test_assertion_contains_entries_rejects_no_entries() -> None:
    """Without entries, the check would always pass, so it is a mistake in the test."""
    with pytest.raises(ValueError, match="at least one entry must be given"):
        MappingAssert({"id": 7}).contains_entries({})


# endregion


@pytest.mark.parametrize(
    ("key", "assertion_class"),
    [
        pytest.param("status", NumberAssert, id="number"),
        pytest.param("name", StringAssert, id="string"),
        pytest.param("items", CollectionAssert, id="list"),
        pytest.param("user", MappingAssert, id="mapping"),
        pytest.param("active", BooleanAssert, id="boolean"),
        pytest.param("deleted_at", ObjectAssert, id="none"),
    ],
)
def test_conversion_value_at_returns_the_assertion_for_the_type_of_the_value(
    key: str, assertion_class: type[ObjectAssert[object]]
) -> None:
    """
    The conversion returns the assertion class that `assert_that` would choose for the value, also with `object`.

    Args:
        key: A key of the mapping.
        assertion_class: The assertion class for the type of its value.
    """
    assertion = MappingAssert(RESPONSE).value_at(key, object)

    assert type(assertion) is assertion_class


def test_conversion_value_at_runs_the_following_checks_on_the_value() -> None:
    """After the conversion, the chain checks the value and offers the checks of its type."""
    MappingAssert(RESPONSE).value_at("items", list).has_length(2).contains("apple")


@pytest.mark.parametrize(
    ("description", "key", "path"),
    [
        pytest.param("response", "status", "response['status']", id="with-description"),
        pytest.param(None, "status", "['status']", id="without-description"),
        pytest.param("scores", 3, "scores[3]", id="number-as-key"),
    ],
)
def test_conversion_value_at_describes_the_value_by_its_path(description: str | None, key: object, path: str) -> None:
    """
    A failed check on the value names it by its path, built on the description of the mapping if there is one.

    Args:
        description: The description of the mapping, or `None`.
        key: The key of the value, shown with its `repr`.
        path: The description of the value.
    """
    actual = {"status": 200, 3: 0.5}

    with pytest.raises(AssertionFailedError) as error_info:
        MappingAssert(actual, description=description).value_at(key, object).is_none()

    assert error_info.value.failure.actual is actual.get(key)
    assert error_info.value.failure.description == path


def test_conversion_value_at_builds_the_path_through_nested_mappings() -> None:
    """Chained conversions add one key after the other to the path."""
    with pytest.raises(AssertionFailedError) as error_info:
        (
            MappingAssert(RESPONSE, description="response")
            .value_at("user", dict)
            .value_at("address", dict)
            .value_at("city", str)
            .is_equal_to("Paris")
        )

    assert error_info.value.failure.actual == "Berlin"
    assert error_info.value.failure.description == "response['user']['address']['city']"


def test_conversion_value_at_fails_for_a_missing_key_and_shows_the_keys() -> None:
    """A missing key fails as with `contains_key`, with the keys of the mapping and its own description."""
    actual = {"status": 200, "name": "Ada"}

    with pytest.raises(AssertionFailedError) as error_info:
        MappingAssert(actual, description="response").value_at("id", object)

    assert error_info.value.failure.check == "to contain the key"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == "id"
    assert error_info.value.failure.found == ["status", "name"]
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.description == "response"


def test_conversion_value_at_names_the_path_of_a_missing_key_in_a_nested_mapping() -> None:
    """A key missing in a nested mapping is reported by the mapping it is missing from, named by its path."""
    with pytest.raises(AssertionFailedError) as error_info:
        MappingAssert(RESPONSE, description="response").value_at("user", dict).value_at("email", object)

    assert error_info.value.failure.check == "to contain the key"
    assert error_info.value.failure.found == ["name", "address"]
    assert error_info.value.failure.description == "response['user']"


@pytest.mark.parametrize(
    ("key", "expected_type", "assertion_class"),
    [
        pytest.param("status", int, NumberAssert, id="number"),
        pytest.param("name", str, StringAssert, id="string"),
        pytest.param("items", list, CollectionAssert, id="list"),
        pytest.param("user", dict, MappingAssert, id="dict"),
        pytest.param("user", Mapping, MappingAssert, id="abstract-type"),
        pytest.param("active", int, BooleanAssert, id="subclass-gets-its-own-assertion"),
    ],
)
def test_conversion_value_at_passes_for_a_value_of_the_expected_type(
    key: str, expected_type: type[object], assertion_class: type[ObjectAssert[object]]
) -> None:
    """
    With an expected type, a value of that type or a subclass passes, and the assertion still follows the value.

    Args:
        key: A key of the mapping.
        expected_type: The type of its value, or a base class of it.
        assertion_class: The assertion class for the type of the value itself.
    """
    assertion = MappingAssert(RESPONSE).value_at(key, expected_type)

    assert type(assertion) is assertion_class


@pytest.mark.parametrize(
    ("key", "expected_type", "found"),
    [
        pytest.param("status", str, int, id="number-instead-of-string"),
        pytest.param("items", dict, list, id="list-instead-of-mapping"),
        pytest.param("deleted_at", str, type(None), id="none"),
    ],
)
def test_conversion_value_at_fails_for_a_value_of_another_type(
    key: str, expected_type: type[object], found: type
) -> None:
    """
    With an expected type, a value of another type fails as with `is_instance_of`, named by its path.

    Args:
        key: A key of the mapping.
        expected_type: A type that the value does not have.
        found: The type of the value.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        MappingAssert(RESPONSE, description="response").value_at(key, expected_type)

    assert error_info.value.failure.check == "to be an instance of"
    assert error_info.value.failure.actual is RESPONSE[key]
    assert error_info.value.failure.expected is expected_type
    assert error_info.value.failure.found is found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.description == f"response[{key!r}]"


def test_conversion_value_at_returns_the_class_given_with_using() -> None:
    """With `using=`, the value gets the given class with the value, and the type checker knows the class."""
    assertion = MappingAssert(ORDER).value_at("total", using=MoneyAssert)

    assert_type(assertion, MoneyAssert)
    assert type(assertion) is MoneyAssert
    assert assertion.actual is ORDER["total"]
    assertion.is_expensive()


def test_conversion_value_at_with_using_describes_the_value_by_its_path() -> None:
    """A failed custom check on the value names it by its path."""
    with pytest.raises(AssertionFailedError) as error_info:
        MappingAssert({"total": Money(50, "EUR")}, description="order").value_at(
            "total", using=MoneyAssert
        ).is_expensive()

    assert error_info.value.failure.check == "to be expensive"
    assert error_info.value.failure.description == "order['total']"


def test_conversion_value_at_with_using_fails_for_a_value_of_another_type() -> None:
    """A value of another type than the class is bound to fails as with `is_instance_of`, named by its path."""
    with pytest.raises(AssertionFailedError) as error_info:
        MappingAssert(ORDER, description="order").value_at("note", using=MoneyAssert)

    assert error_info.value.failure.check == "to be an instance of"
    assert error_info.value.failure.actual == "150 EUR"
    assert error_info.value.failure.expected is Money
    assert error_info.value.failure.found is str
    assert error_info.value.failure.description == "order['note']"


def test_conversion_value_at_with_using_fails_for_a_missing_key() -> None:
    """A missing key fails before the class is created, as without `using=`."""
    with pytest.raises(AssertionFailedError) as error_info:
        MappingAssert(ORDER).value_at("discount", using=MoneyAssert)

    assert error_info.value.failure.check == "to contain the key"
    assert error_info.value.failure.expected == "discount"


def test_conversion_value_at_with_using_rejects_what_is_not_an_assertion_class() -> None:
    """`using=` raises a `TypeError` for a class that does not inherit `ObjectAssert`."""
    with pytest.raises(TypeError, match="using must be a subclass of ObjectAssert"):
        MappingAssert(ORDER).value_at("total", using=Money)  # ty: ignore[invalid-argument-type]
