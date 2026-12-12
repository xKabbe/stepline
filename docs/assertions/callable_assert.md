---
icon: lucide/square-function
---

# Callable

`assert_that` returns a `CallableAssert` for functions, lambdas, methods and other callables.
Its checks call the value and look at what happens: whether it raises an exception or returns
normally.

```python
assert_that(lambda: int("not a number")).raises(ValueError)
assert_that(lambda: parse("42")).does_not_raise()
```

The value is called once, without arguments. To call a function with arguments, wrap the call
in a lambda, as in the examples. Classes are callables, too: `assert_that(Config).raises(...)`
calls the constructor without arguments.

## Raising an exception

`raises` passes if the call raises the given type or a subclass of it, as `except` does. It
returns an assertion for the raised exception, so that the chain continues with the
[exception checks](exception_assert.md):

```python
(
    assert_that(lambda: load_config("broken.json"))
    .raises(ConfigError)
    .has_message("invalid config: broken.json")
    .has_cause_instance_of(json.JSONDecodeError)
)
```

This replaces `pytest.raises` with a single chain. The message check works like
`pytest.raises(match=...)` with `has_message_matching`, or more precisely with `has_message`
and `has_message_containing`.

If the call raises another type, the check fails and names the type that was raised. The
original exception stays in the traceback as the context of the failure, so you see where it
came from:

```text
expected <function <lambda> at 0x…> to raise <class 'KeyError'>
├─ expected  <class 'KeyError'>
╰─ actual    <class 'ValueError'>
```

## Returning normally

`does_not_raise` passes if the call returns, whatever it returns. If the call raises, the check
fails and names the exception, with its traceback as context:

```text
expected <function <lambda> at 0x…> not to raise
╰─ raised  ValueError("invalid literal for int() with base 10: 'abc'")
```

`SystemExit` and `KeyboardInterrupt` are not `Exception`s. Both checks let them through, unless
`raises` expects them, so that stopping a test run with ++ctrl+c++ still works.

<div class="api-reference" markdown>

::: stepline.assertions.CallableAssert

</div>
