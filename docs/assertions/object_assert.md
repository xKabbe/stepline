---
icon: lucide/box
---

# Generic

The generic checks work for every value. `assert_that` returns an `ObjectAssert` for values
without a type-specific assertion class, for example `None` or instances of your own classes,
and every type-specific class inherits these checks.

Each check has its negation:

| Check                                  | Passes if                                     |
|----------------------------------------|-----------------------------------------------|
| `is_equal_to`, `is_not_equal_to`       | the value is (not) equal, with `==`           |
| `is_same_as`, `is_not_same_as`         | the value is (not) the same object, with `is` |
| `is_none`, `is_not_none`               | the value is (not) `None`                     |
| `is_instance_of`, `is_not_instance_of` | the value is (not) an instance of a type      |

```python
assert_that(user, description="current user").is_not_none().is_instance_of(User)
assert_that(response.json()).is_equal_to({"id": 1, "name": "Alice"})
```

## Equal or the same?

`is_equal_to` compares the content, `is_same_as` the identity. Two lists with the same items are
equal but separate objects:

```python
items = [1, 2]
copy = list(items)

assert_that(copy).is_equal_to(items)      # passes
assert_that(copy).is_same_as(items)       # fails
assert_that(copy).is_not_same_as(items)   # passes
```

Use `is_same_as` only when the identity matters, for example for a cached or shared instance.
For numbers and strings, use `is_equal_to`: whether two equal numbers are the same object
depends on the Python interpreter.

## `None` and falsy values

`is_none` checks for `None` only. Falsy values such as `0`, `""` or `[]` are not `None`:

```python
assert_that(0).is_not_none()   # passes
```

## Types and subclasses

`is_instance_of` uses `isinstance`, so instances of subclasses pass as well. A `bool` is an
instance of `int`, and a `datetime` is an instance of `date`:

```python
assert_that(True).is_instance_of(int)   # passes
```

<div class="api-reference" markdown>

::: stepline.assertions.ObjectAssert

</div>
