---
icon: lucide/braces
---

# Mapping

`assert_that` returns a `MappingAssert` for dictionaries and other mappings, for example JSON
responses or configuration. Its checks cover the keys, the values and the entries:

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

!!! note "Invalid arguments"

    `contains_keys` without any key and `contains_entries` with an empty mapping raise a
    `ValueError` instead of passing. They are a mistake in the test, not in the tested code.

<div class="api-reference" markdown>

::: stepline.assertions.MappingAssert

</div>
