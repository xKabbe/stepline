---
icon: lucide/list-checks
---

# Soft assertions

Normally, a failed check stops the test at once. When a test checks several fields of a
response, the first failure hides all others, and every fix needs another run to find the next
one. Inside a `with soft_assertions():` block, failed checks are collected instead, and the
block reports all of them together at its end:

```python
from stepline import assert_that, soft_assertions


def test_create_user() -> None:
    response = client.post("/users", json={"name": "Ada"})

    with soft_assertions():
        assert_that(response.status_code, description="status").is_equal_to(201)
        assert_that(response.headers["Content-Type"], description="content type").starts_with("application/json")
        assert_that(response.json(), description="body").contains_keys("id", "name")
```

```text
>       with soft_assertions():
    E       stepline.errors.SoftAssertionsFailedError: 2 of 3 checks failed
E
E       [1] tests/test_users.py:8
E       status: expected 500 to be equal to 201
E       ├─ expected  201
E       ╰─ actual    500
E
E       [2] tests/test_users.py:10
E       body: expected {'name': 'Ada'} to contain the keys ['id', 'name']
E       ├─ expected  ['id', 'name']
E       ├─ actual    ['name']
E       ╰─ missing   ['id']

tests/test_users.py:7: SoftAssertionsFailedError
```

The first line says how many of the checks in the block failed, so pytest's short test summary
already tells you how bad it is. Each failure follows with the line of its check, as pytest
points at the `with` statement, where the failures are raised. Outside the block, every check
fails at once, as before.

## One or several failures

If only one check in the block fails, the block raises the usual `AssertionFailedError` with the
    same message as without the block. The line of the check follows as a note, so you still find
it:

```text
>       with soft_assertions():
    E       stepline.errors.AssertionFailedError: status: expected 500 to be equal to 201
E       ├─ expected  201
E       ╰─ actual    500
E       at tests/test_users.py:8
```

Several failures raise `SoftAssertionsFailedError`. It is a subclass of `AssertionFailedError`,
so pytest treats it as a normal test failure, and `pytest.raises(AssertionFailedError)` catches
it as well. Its `failures` attribute holds every failure with its location, and `checks` says
how many checks ran.

## Chains

A failed check inside the block does not end its chain. The next check runs as well, so one line
can report several failures:

```python
with soft_assertions():
    assert_that(user.roles, description="roles").contains("admin").does_not_contain("guest")
```

Both checks fail for `["guest"]`, and the message lists both, with the same line.

A failed [conversion](index.md#converting-to-another-view) is different. If `value_at`,
`element_at` or `as_url` fails, there is no value left to check. The rest of its chain is
skipped: those checks neither run nor count, and the next line of the block runs as usual:

```python
with soft_assertions():
    checked = assert_that(response.json(), description="response")
    checked.value_at("payment", dict).value_at("method", str).is_equal_to("card")
    checked.value_at("total", float).is_positive()
```

If `payment` has no `method`, the block reports the missing key, skips `is_equal_to` and still
checks the total.

Checks of a [custom assertion class](custom_assertions.md) are collected the same way, without
extra code. A value of the wrong type for `using=` counts as a failed conversion and skips the
rest of its chain.

## Helpers and nested blocks

A block inside another one joins it. It collects into the outer block and reports nothing at
its own end, so all failures are reported once, at the end of the outermost block. This lets a
helper use a block of its own, so it also works on its own, and still join the block of a test
that calls it:

```python
def check_address(address: dict[str, Any]) -> None:
    with soft_assertions():
        checked = assert_that(address, description="address")
        checked.value_at("street", str).is_not_blank()
        checked.value_at("zip", str).is_digits().has_length(5)


def test_invoice() -> None:
    with soft_assertions():
        assert_that(invoice.total).is_positive()
        check_address(invoice.customer.address)
```

The failures of the helper are listed with the lines inside the helper.

## Other exceptions

An exception that is not a failed check, such as a `KeyError` from the tested code, ends the
block at once. It passes through unchanged, so its type and traceback stay as they are, and
`pytest.raises` outside the block still matches it. The failures collected before it are added
as a note:

```text
>           email = customer["email"]
E           KeyError: 'email'
E           1 of 1 check failed before this error
E
E           [1] tests/test_users.py:6
E           expected 'Ada' to be equal to 'Grace'
E           ├─ expected  'Grace'
E           ╰─ actual    'Ada'
```

## As a decorator

`soft_assertions()` also works as a decorator. Each call of the function collects in a block of
its own:

```python
@soft_assertions()
def test_create_user() -> None:
    assert_that(response.status_code).is_equal_to(201)
    assert_that(response.json()).contains_keys("id", "name")
```

!!! note "How it works"

Every check of every assertion class is wrapped when the class is created. Inside a block,
the wrapper catches the failure of its check, records it with the line of the call and
returns the assertion, so the chain goes on. A check that runs another check inside, as
`value_at` runs `contains_key`, is counted and collected once. The design is recorded in
[ADR 0011](../adr/0011-soft-assertions.md).

<div class="api-reference" markdown>

::: stepline.assertions.soft_assertions

::: stepline.errors.SoftAssertionsFailedError

</div>
