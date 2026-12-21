---
icon: lucide/brackets
---

# Collection

`assert_that` returns a `CollectionAssert` for lists, tuples, sets, deques and other collections.
Its checks cover membership, the exact content, the order, conditions on the elements and
subsets, and `element_at` switches to the element at an index to check it further:

```python
assert_that(user.roles, description="roles").contains("admin").does_not_contain("guest")
assert_that(steps.names).contains_exactly("login", "search", "checkout")
assert_that(order.prices).all_satisfy(lambda price: price > 0, label="a positive price")
```

Strings, bytes and mappings are collections in Python as well, but they get a
[`StringAssert`](string_assert.md), a [`BytesAssert`](bytes_assert.md) or a
[`MappingAssert`](mapping_assert.md). The [length checks](sized_assert.md), such as `is_empty`
and `has_length`, work for collections, too.

Elements are compared with `==`, so they do not need to be hashable: a list of dictionaries
works like a list of numbers.

## Membership

`contains` and `does_not_contain` look for a single value. `contains_all_of`, `contains_any_of`
and `contains_none_of` take several values, one by one. To pass a list, unpack it with `*`:

```python
assert_that(user.roles).contains_all_of("admin", "editor")
assert_that(user.roles).contains_any_of(*privileged_roles)
assert_that(user.roles).contains_none_of("guest", "banned")
```

Without the `*`, the whole list counts as a single value, and the check looks for the list
itself as an element.

## Exact content

Three checks compare the collection with the given values as a whole. They differ in whether
duplicates and the order count:

| Check                           | Duplicates | Order  |
|---------------------------------|------------|--------|
| `contains_only`                 | ignored    | ignored|
| `contains_exactly_in_any_order` | count      | ignored|
| `contains_exactly`              | count      | counts |

```python
assert_that([1, 1, 2]).contains_only(1, 2)  # passes
assert_that([1, 1, 2]).contains_exactly_in_any_order(1, 2)  # fails: one 1 too many
assert_that([2, 1]).contains_exactly(1, 2)  # fails: another order
```

## Order

`is_sorted` and `is_sorted_descending` compare each element with the next one. Equal neighbours
are allowed, so `[1, 1, 2]` is sorted. With `key`, the elements are compared by its result, as
with `sorted(key=...)`:

```python
assert_that(invoice.dates).is_sorted()
assert_that(posts).is_sorted_descending(key=lambda post: post.created_at)
```

A set has no order that a test could rely on. `contains_exactly` and the order checks reject
sets with a `ValueError`. For a set, use `contains_exactly_in_any_order` or `contains_only`
instead.

## Conditions on the elements

`all_satisfy`, `any_satisfy` and `none_satisfy` work like
[`satisfies`](object_assert.md#custom-conditions), but for every element: truthy results pass,
errors of the condition are passed on, and `label` names a lambda in the failure message. For
an empty collection, `all_satisfy` and `none_satisfy` pass, because no element fails, while
`any_satisfy` fails, because no element satisfies the condition.

```python
assert_that(users).any_satisfy(lambda user: user.is_admin, label="an admin")
assert_that(log.lines).none_satisfy(lambda line: "ERROR" in line, label="an error line")
assert_that(users.emails).has_no_duplicates()
```

## Subsets

`is_subset_of` and `is_superset_of` compare the elements with another collection. Duplicates
and the order do not matter:

```python
assert_that(user.permissions).is_subset_of(role.permissions)
assert_that(role.permissions).is_superset_of(required_permissions)
```

## Elements at an index

`element_at` checks that a sequence has an element of the given type at an index, and returns
the assertions for that element. The chain then checks the element with all checks of its type:

```python
assert_that(response.json()["items"]).element_at(0, dict).contains_entry("name", "apple")
assert_that(order.lines).element_at(-1, OrderLine).satisfies(lambda line: line.quantity > 0)
```

Indexes count from zero, and negative indexes count from the end as in Python, so `-1` is the
last element. The type works as for [`value_at`](mapping_assert.md#values-under-a-key): it tells
your editor which checks the element offers and is checked with `isinstance`. Use `object` for
an element of any type.

A [custom assertion class](custom_assertions.md) works as for `value_at`, with `using=`
instead of the type:

```python
assert_that(order.prices).element_at(0, using=MoneyAssert).is_expensive()
```

The element is named by its path, also after `value_at`. An index outside the sequence fails and
names the length, without repeating the elements:

```python
assert_that(response.json(), description="response").value_at("items", list).element_at(5, str)
```

```text
response['items']: expected ['apple', 'pear'] to have an element at index 5
╰─ length  2
```

Only sequences have indexes. Sets and other collections without an order, such as the keys of a
dictionary, raise a `ValueError`.

## Failure messages

A failed check names the elements that caused it, below the comparison of the whole collection:

```text
expected [1, 2, 4] to contain only [1, 2, 3]
├─ expected    [1, 2, 3]
├─ actual      [1, 2, 4]
├─ missing     [3]
╰─ unexpected  [4]
```

Checks that ignore duplicates name each element once. Checks that count them name each surplus
occurrence.

!!! note "Invalid arguments"

    `contains_all_of`, `contains_any_of` and `contains_none_of` without any value, the order
    checks on a set and `element_at` on a collection that is not a sequence raise a `ValueError`
    instead of failing the check. They are a mistake in the test, not in the tested code.

<div class="api-reference" markdown>

::: stepline.assertions.CollectionAssert

</div>
