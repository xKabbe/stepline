---
icon: lucide/puzzle
---

# Custom assertions

The built-in assertion classes cover the standard types of Python. Your own types, such as a
`Money` class, get the generic checks of [`ObjectAssert`](object_assert.md). For checks in the
words of your domain, such as `is_expensive()` or `has_currency("EUR")`, write an assertion class
of your own:

```python
from stepline import assert_that
from stepline.assertions import ObjectAssert, check, fail_check


class MoneyAssert(ObjectAssert[Money]):
    """Assertions for amounts of money."""

    @check
    def is_expensive(self) -> None:
        """Check that the amount is above the limit for expensive orders."""
        if self.actual.amount <= 100:
            fail_check("to be expensive", details={"limit": 100})

    @check
    def has_currency(self, expected: str) -> None:
        """Check that the amount is in the given currency."""
        if self.actual.currency != expected:
            fail_check("to have the currency", expected=expected, found=self.actual.currency)


def test_order_total() -> None:
    assert_that(order.total, using=MoneyAssert).has_currency("EUR").is_expensive()
```

A custom check fails with the same message as the built-in ones:

```text
total: expected Money(amount=50, currency='EUR') to be expensive
╰─ limit  100
```

The class also has all generic checks, such as `is_equal_to()` and `satisfies()`, works inside
[soft assertions](soft_assertions.md) and keeps the description of the value.

## Writing a class

Inherit `ObjectAssert` with the type of your values as the type argument, as in
`ObjectAssert[Money]`. The type argument binds the class to the type: type checkers know that
`self.actual` is a `Money`, and `assert_that` checks at runtime that the value is one.

To extend a built-in class, inherit it instead. The class is then bound to the same type and
keeps all of its checks:

```python
class EmailAssert(StringAssert):
    """Assertions for email addresses."""

    @check
    def has_domain(self, expected: str) -> None:
        """Check that the address belongs to the given domain."""
        domain = self.actual.rpartition("@")[2]
        if domain != expected:
            fail_check("to have the domain", expected=expected, found=domain)
```

## Writing a check

A check is a method marked with `@check`. It reads the value from `self.actual`, calls
`fail_check` if the value does not pass, and returns nothing. `@check` does the rest: it returns
the assertion, so checks can be chained, turns the call of `fail_check` into a failure and keeps
stepline's own frames out of the traceback.

`fail_check` takes the parts of the failure message:

| Argument   | Shown as                                                              |
|------------|-----------------------------------------------------------------------|
| `check`    | the check in the headline, after "expected <value>", in the infinitive |
| `expected` | the `expected` line of the tree                                       |
| `found`    | the `actual` line, if the check compared a part of the value          |
| `negated`  | whether the check is a negation such as "not to be free"              |
| `details`  | further lines of the tree, by label, in the given order               |

Only `check` is required. Leave out `found` if the check compared the value itself, and
`expected` if it has nothing to compare with:

```python
fail_check("to have the currency", expected="EUR", found=self.actual.currency)
```

```text
expected Money(amount=50, currency='USD') to have the currency 'EUR'
├─ expected  'EUR'
╰─ actual    'USD'
```

A check can call other checks, the built-in ones included. The first one that fails ends the
check with its own message, and inside a block of soft assertions only the outermost check is
counted:

```python
@check
def is_a_valid_price(self) -> None:
    """Check that the amount is positive and in euros."""
    assert_that(self.actual.amount, description="amount").is_positive()
    self.has_currency("EUR")
```

## Using the class

Pass the class to `assert_that` with `using=`. The conversions
[`value_at`](mapping_assert.md#values-under-a-key) and
[`element_at`](collection_assert.md#elements-at-an-index) take it as well, instead of the
expected type:

```python
assert_that(order.total, using=MoneyAssert).is_expensive()
assert_that(response, description="order").value_at("total", using=MoneyAssert).has_currency("EUR")
assert_that(order.prices).element_at(0, using=MoneyAssert).is_expensive()
```

A value of another type fails, as with `is_instance_of`:

```text
order['total']: expected '150 EUR' to be an instance of Money
├─ expected  Money
╰─ actual    str
```

Inside a block of soft assertions, this failure is collected like a failed
[conversion](index.md#converting-to-another-view): the rest of its chain is skipped, and the next
line of the block runs.

The value is not checked if the class leaves its type open, as `class MyAssert[T](ObjectAssert[T])`
does, or is bound to `Any`.

## Editors and type checkers

`using=` tells type checkers which class `assert_that` returns, so your editor offers the custom
checks and marks typos:

```python
assert_that(order.total, using=MoneyAssert).has_currency("EUR")  # error: no attribute `has_currency`
```

Without `using=`, `assert_that(order.total)` returns an `ObjectAssert[Money]` with the generic
checks only. Python has no way to add a type to the overloads of `assert_that` from your project,
so name the class each time, or write a short helper with its own name:

```python
def assert_money(actual: Money, *, description: str | None = None) -> MoneyAssert:
    __tracebackhide__ = True

    return assert_that(actual, using=MoneyAssert, description=description)
```

`__tracebackhide__` keeps the helper out of pytest's traceback, so a failure points at the test.

!!! note "PyCharm"

    PyCharm offers the custom checks after `using=`, but its inspection reports "Function
    doesn't return anything" from the second check of a chain on. It reads the method itself
    and not the type that `@check` gives it. Turn off the inspection for the line with
    `# noinspection PyNoneFunctionAssignment`, or for the project under *Settings → Editor →
    Inspections → Python*.

## Mistakes caught early

A class that cannot work raises a `TypeError` as soon as possible:

- **When the class is defined:** a public method without `@check`. Properties, static methods,
  class methods and private methods with a leading underscore are allowed.
- **When a check returns:** a value other than `None`, such as a leftover `return self`.
- **When `using=` is passed:** a class that does not inherit `ObjectAssert`.

`fail_check` outside a method marked with `@check` raises an error that says so.

The design is recorded in [ADR 0012](../adr/0012-custom-assertion-classes.md).

<div class="api-reference" markdown>

::: stepline.assertions.check

::: stepline.assertions.fail_check

</div>
