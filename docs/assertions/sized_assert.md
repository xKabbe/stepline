---
icon: lucide/ruler
---

# Length (Sized)

The length checks work for every value that `len()` can measure. `assert_that` never returns a
`SizedAssert` itself, but [`StringAssert`](string_assert.md), [`BytesAssert`](bytes_assert.md),
[`CollectionAssert`](collection_assert.md) and [`MappingAssert`](mapping_assert.md) inherit
these checks, so they work the same for all of them:

| Check                                                                  | Passes if the length is |
|------------------------------------------------------------------------|-------------------------|
| `is_empty`, `is_not_empty`                                             | (not) zero              |
| `has_length`                                                           | equal to the given one  |
| `has_length_greater_than`, `has_length_greater_than_or_equal_to`       | `>`, `>=` the limit     |
| `has_length_less_than`, `has_length_less_than_or_equal_to`             | `<`, `<=` the limit     |

```python
assert_that(order.items, description="order items").is_not_empty().has_length_less_than_or_equal_to(100)
assert_that(user.password).has_length_greater_than_or_equal_to(12)
assert_that(response.headers).has_length(3)
```

The comparisons have no negations, because `has_length_not_greater_than` would mean the same as
`has_length_less_than_or_equal_to`.

## What the length counts

The length is always `len(value)`, so what it counts depends on the type:

| Value                       | Length                     |
|-----------------------------|----------------------------|
| `str`                       | characters (code points)   |
| `bytes`, `bytearray`        | bytes                      |
| `list`, `tuple` and similar | elements                   |
| `set`, `frozenset`          | distinct elements          |
| `dict` and other mappings   | keys                       |

A character is not always a byte: `"ä"` has a length of 1, but `"ä".encode()` has a length
of 2. Check the type that matters for your limit, for example the encoded bytes for a database
column that counts bytes.

```python
assert_that(username).has_length_less_than_or_equal_to(32)
assert_that(username.encode()).has_length_less_than_or_equal_to(64)
```

## Empty or falsy?

`is_empty` checks the length, not whether the value is falsy. For strings, bytes, collections
and mappings that is the same, but `None` is not empty: it has no length, so `assert_that(None)`
returns an [`ObjectAssert`](object_assert.md) without `is_empty`. To check for `None` or
emptiness, check both:

```python
assert_that(user.nickname).is_not_none()
assert_that(user.nickname).is_not_empty()
```

!!! note "Invalid arguments"

    A negative length or limit raises a `ValueError` instead of failing the check, and so does
    `has_length_less_than(0)`, because no length is less than zero. They are a mistake in the
    test, not in the tested code.

<div class="api-reference" markdown>

::: stepline.assertions.SizedAssert

</div>
