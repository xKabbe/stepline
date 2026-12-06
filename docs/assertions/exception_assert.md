---
icon: lucide/triangle-alert
---

# Exception

`assert_that` returns an `ExceptionAssert` for exceptions, for example the one that
`pytest.raises` caught. Its checks cover the message, the cause, the notes and, for exception
groups, the exceptions they contain:

```python
assert_that(error_info.value).has_message("invalid config: broken.json")
assert_that(error_info.value).has_cause_instance_of(json.JSONDecodeError)
assert_that(error_info.value).has_note_containing("line 3")
```

[`CallableAssert.raises`](callable_assert.md) also returns an `ExceptionAssert`, for the
exception that the call raised, so that you can check it in the same chain:

```python
assert_that(lambda: load_config("broken.json")).raises(ConfigError).has_cause()
```

## Message

The message is `str(exception)`, the text that a traceback shows after the exception type.
`has_message` compares it exactly, `has_message_containing` looks for a part of it and
`has_message_matching` searches it with a regular expression, like `pytest.raises(match=...)`:

```python
assert_that(error_info.value).has_message("invalid literal for int() with base 10: 'abc'")
assert_that(error_info.value).has_message_containing("invalid literal")
assert_that(error_info.value).has_message_matching(r"invalid literal .* base \d+")
```

Some exceptions do not show their message as given: `str(KeyError("id"))` is `'id'` with quotes,
and an exception raised with several arguments shows them as a tuple.

## Cause

The cause is the exception given with `raise ... from error`, which the traceback introduces
with "The above exception was the direct cause of the following exception".

| Raised with                        | `has_cause` | `has_no_cause` |
|------------------------------------|-------------|----------------|
| `raise ConfigError() from error`   | passes      | fails          |
| `raise ConfigError()` in `except`  | fails       | passes         |
| `raise ConfigError() from None`    | fails       | passes         |

Only this explicit cause counts. When an exception is raised in an `except` block without
`from`, Python keeps the handled exception as its context, but that is no cause: it shows that
something went wrong while handling an error, not that one error led to another.

```python
assert_that(error_info.value).has_cause_instance_of(json.JSONDecodeError)
assert_that(error_info.value).has_no_cause()
```

## Notes

Notes are texts added to an exception with `add_note`, which the traceback shows below the
message. `has_note` looks for a note that is exactly the given text, `has_note_containing` for
one that contains it. Each note is checked on its own, and the message is not a note:

```python
assert_that(error_info.value).has_note("while parsing line 3 of data.csv")
assert_that(error_info.value).has_note_containing("line 3")
```

## Groups

An exception group bundles several exceptions that happened together, for example in an
`asyncio.TaskGroup`. `contains_exception_instance_of` searches it for an exception of the given
type, including nested groups:

```python
assert_that(error_info.value).contains_exception_instance_of(KeyError)
```

The group itself does not count, so an exception that is not a group contains nothing and fails
the check, even if it has the given type itself.

!!! note "Invalid arguments"

    A pattern that is not a valid regular expression raises a `ValueError` instead of failing
    `has_message_matching`. It is a mistake in the test, not in the tested code.

<div class="api-reference" markdown>

::: stepline.assertions.ExceptionAssert

</div>
