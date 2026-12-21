---
icon: lucide/list-checks
---

# Assertions

stepline's assertions read like a sentence and tell you exactly what went wrong. You start
every check with `assert_that`, pass the value you want to check, and chain the checks that
must hold for it:

```python
from stepline import assert_that


def test_create_user() -> None:
    user = create_user(name="Alice")

    assert_that(user.id, description="user id").is_not_none().is_instance_of(int)
    assert_that(user.name).is_equal_to("Alice")
```

The assertions are plain Python and do not need pytest. In a pytest run, a failed check is a
normal test failure.

## The entry point

`assert_that(actual, description=None)` takes the value to check and returns an assertion
object for it. Which object you get depends on the type of the value, so your editor only
offers checks that make sense for it:

| Value                                     | Assertion class                            |
|-------------------------------------------|--------------------------------------------|
| `bool`                                    | [`BooleanAssert`](boolean_assert.md)       |
| `int`, `float`, `Decimal`, `Fraction`     | [`NumberAssert`](number_assert.md)         |
| `str`                                     | [`StringAssert`](string_assert.md)         |
| `bytes`, `bytearray`                      | [`BytesAssert`](bytes_assert.md)           |
| `Mapping`, for example `dict`             | [`MappingAssert`](mapping_assert.md)       |
| `Collection`, for example `list` or `set` | [`CollectionAssert`](collection_assert.md) |
| `Path`                                    | [`PathAssert`](path_assert.md)             |
| `date` and `datetime`                     | [`DateAssert`](date_assert.md)             |
| `BaseException`                           | [`ExceptionAssert`](exception_assert.md)   |
| functions, classes and other callables    | [`CallableAssert`](callable_assert.md)     |
| everything else, for example `None`       | [`ObjectAssert`](object_assert.md)         |

Subclasses get the class of their base type: an `OrderedDict` gets `MappingAssert`. A `bool`
gets `BooleanAssert` and not `NumberAssert`, and a `str` gets `StringAssert` and not
`CollectionAssert`, even though Python treats them as a number and a collection.

Every assertion class also has the [generic checks](object_assert.md), such as
`is_equal_to()` and `is_none()`, which work for any value. Strings, bytes, collections and
mappings also share the [length checks](sized_assert.md), such as `is_empty()` and
`has_length()`.

For your own types, write an assertion class with checks of your own and pass it with
`using=`, as in `assert_that(order.total, using=MoneyAssert)`. See
[custom assertions](custom_assertions.md).

## Converting to another view

Some values are better checked in another form than their type suggests. A URL, for example,
reaches a test as a plain `str`, so `assert_that` returns a `StringAssert` for it. Conversion
methods such as `as_url()` or `value_at()` switch the chain to another view of the value and
return the assertion class for it:

```python
assert_that(response.headers["Location"]).as_url().is_relative().has_path("/login")
```

| Method                         | Returns                                         |
|--------------------------------|-------------------------------------------------|
| `StringAssert.as_url()`        | [`UrlAssert`](url_assert.md)                    |
| `MappingAssert.value_at()`     | the assertion class for the type of the value   |
| `CollectionAssert.element_at()` | the assertion class for the type of the element |

The conversion is a check of its own: it fails if the value cannot be converted, for example a
string with a space for `as_url()` or a missing key for `value_at()`. The description is kept
and extended where it helps, and failure messages still show the original value. After the
conversion, only the checks of the new view can be chained, so put the checks of the original
type first.

A conversion whose result depends on the value, such as `value_at()` or `element_at()`, takes
the expected type as an argument. It is checked at runtime and tells your editor which checks
are available. For a [custom assertion class](custom_assertions.md), pass the class with
`using=` instead of the type.

## Describing the value

The optional keyword argument `description` names the value. It appears at the start of the failure message,
so you can tell at a glance which of several checks failed:

```python
assert_that(response.status_code, description="status code").is_equal_to(200)
```

## Writing styles

Every check returns the assertion itself. You can chain checks, write one check per line or
keep the assertion in a variable. All styles are equally valid, and all of them stop at the
first failed check:

=== "Chain"

    ```python
    assert_that(user.id, description="user id").is_not_none().is_instance_of(int)
    ```

=== "One check per line"

    ```python
    assert_that(user.id).is_not_none()
    assert_that(user.id).is_instance_of(int)
    ```

=== "Variable"

    ```python
    user_id = assert_that(user.id, description="user id")
    user_id.is_not_none()
    user_id.is_instance_of(int)
    ```

For common combinations, the type-specific assertion classes will offer dedicated methods,
such as a range check for numbers instead of two comparisons.

## Soft assertions

Inside a `with soft_assertions():` block, a failed check does not stop the test. stepline
collects the failures and reports them together at the end of the block, each with the line of
its check:

```python
with soft_assertions():
    assert_that(response.status_code, description="status").is_equal_to(201)
    assert_that(response.json(), description="body").contains_keys("id", "name")
```

See [Soft assertions](soft_assertions.md) for chains, nested blocks and other exceptions.

## When a check fails

A failed check raises `AssertionFailedError`, a subclass of `AssertionError`. Its message
starts with a headline that describes the failed check. If the check has an expected value, a
tree below the headline compares it with the value that was found:

```text
status code: expected 404 to be equal to 200
├─ expected  200
╰─ actual    404
```

Values are shown with `repr`, so `'1'`, `1` and `None` stay distinguishable. Long values are
shortened: strongly in the headline, which pytest also shows in its short test summary, and in
the tree only if they are very large.

In a pytest run, stepline hides its own frames from the traceback. The failure points directly
at the line of your test:

```text
    def test_status() -> None:
>       assert_that(404, description="status code").is_equal_to(200)
E       stepline.errors.AssertionFailedError: status code: expected 404 to be equal to 200
E       ├─ expected  200
E       ╰─ actual    404
```

If you need to catch the error yourself, import it from `stepline.errors`:

```python
import pytest

from stepline import assert_that
from stepline.errors import AssertionFailedError


def test_rejects_wrong_status() -> None:
    with pytest.raises(AssertionFailedError):
        assert_that(404).is_equal_to(200)
```
