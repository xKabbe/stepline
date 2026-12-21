---
icon: lucide/braces
---

# Mapping

`assert_that` returns a `MappingAssert` for dictionaries and other mappings, for example JSON
responses or configuration. Its checks cover the keys, the values and the entries, and
`value_at` switches to the value under a key to check it further:

```python
assert_that(response.json()).contains_keys("id", "name").does_not_contain_key("password")
assert_that(response.json()).contains_entries({"status": "ok", "count": 3})
assert_that(config).contains_only_keys("host", "port", "timeout")
```

The [length checks](sized_assert.md), such as `is_empty` and `has_length`, work for mappings,
too, and count the keys.

## Keys

`contains_key` and `does_not_contain_key` look for a single key. `contains_keys` checks that
every given key is there and allows others, `contains_only_keys` that the mapping has exactly the
given keys. The keys are passed one by one. To pass a list, unpack it with `*`:

```python
assert_that(user).contains_keys(*required_fields)
```

Keys are looked up with `in`, as Python does. A mapping with its own lookup works as expected,
for example the case-insensitive headers of an HTTP response:

```python
assert_that(response.headers).contains_key("content-type")  # also finds "Content-Type"
```

A failed check lists the keys that the mapping has, so that a typo stands out:

```text
expected {'code': 404, 'message': 'not found'} to contain the key 'status'
├─ expected  'status'
╰─ actual    ['code', 'message']
```

## Values

`contains_value` and `does_not_contain_value` look at the values only, whatever their keys.
A key with the same text does not count:

```python
assert_that(user.roles_by_team).contains_value("admin")
assert_that(response.json()).does_not_contain_value(None)
```

When `does_not_contain_value` fails, the message names the keys under which the value appears.

## Entries

`contains_entry` and `does_not_contain_entry` look at one key and its value.
`contains_entries` checks several entries at once and ignores all other keys. It is the typical
check for API responses, which often have more fields than a test cares about:

```python
assert_that(response.json()).contains_entry("status", "ok")
assert_that(response.json()).contains_entries({"status": "ok", "user": {"id": 7, "name": "Ada"}})
```

The failure message compares the expected entries with the ones that the mapping has under the
same keys, and names the missing keys. Other keys are left out:

```text
expected {'id': 7, 'name': 'Ada', 'status': 500} to contain the entries {'name': 'Ada', 'role': 'admin', 'status': 200}
├─ expected  {'name': 'Ada', 'role': 'admin', 'status': 200}
├─ actual    {'name': 'Ada', 'status': 500}
╰─ missing   ['role']
```

Values are compared with `==`, also nested ones. A nested mapping must be equal as a whole, so
`contains_entries` does not look inside it:

```text
expected {'user': {'id': 7, 'name': 'Ada'}} to contain the entries {'user': {'id': 7}}
├─ expected  {'user': {'id': 7}}
╰─ actual    {'user': {'id': 7, 'name': 'Ada'}}
```

## Values under a key

`value_at` checks that the mapping has a key with a value of the given type, and returns the
assertions for that value. The chain then checks the value with all checks of its type:

```python
assert_that(response.json()).value_at("status", int).is_equal_to(200)
assert_that(response.json()).value_at("items", list).has_length(3).contains("apple")
assert_that(response.json()).value_at("deleted_at", object).is_none()
```

The type tells your editor which checks the value offers, as type checkers only know the value
type of the mapping, which is `Any` for JSON. The value is checked with `isinstance` first, so
the type must be a class such as `int`, `str`, `dict` or `list`. Use `object` for a value of any
type. The assertion class still follows the value itself, so `True` gets the boolean checks even
with `int` as the type.

For a [custom assertion class](custom_assertions.md), pass the class with `using=` instead of
the type. The value is then checked against the type the class is bound to:

```python
assert_that(response, description="order").value_at("total", using=MoneyAssert).has_currency("EUR")
```

The value is named by its path in failure messages, built on the description of the mapping:

```text
response['items']: expected ['apple', 'pear'] to have a length of 3
├─ expected  3
╰─ actual    2
```

A value of another type fails as with `is_instance_of`:

```text
response['status']: expected 200 to be an instance of str
├─ expected  str
╰─ actual    int
```

For a nested mapping, chain the conversions. Unlike `contains_entries`, this checks single
values deep inside the structure, and a missing key is reported by the mapping it is missing
from:

```python
assert_that(response.json(), description="response").value_at("user", dict).value_at("address", dict).value_at(
    "city", str
).is_equal_to("Berlin")
```

```text
response['user']: expected {'id': 7, 'name': 'Ada'} to contain the key 'email'
├─ expected  'email'
╰─ actual    ['id', 'name']
```

After `value_at`, the chain checks the value and not the mapping. Put checks on the mapping
first, or start a separate `assert_that`.

!!! note "Invalid arguments"

    `contains_keys` without any key and `contains_entries` with an empty mapping raise a
    `ValueError` instead of passing. They are a mistake in the test, not in the tested code.

<div class="api-reference" markdown>

::: stepline.assertions.MappingAssert

</div>
