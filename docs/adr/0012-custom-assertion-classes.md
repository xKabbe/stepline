# 0012: Custom Assertion Classes

!!! success "Status: Accepted · 2026-12-20"

## Context

`assert_that` picks an assertion class by the type of the value, such as `StringAssert` for a
`str` or `DateAssert` for a `date`. For any other type it falls back to `ObjectAssert`, which
only offers generic checks. A project with its own types, such as a `Money` class, wants checks
in the words of its domain, such as `is_expensive()` or `has_currency("EUR")`, with the same
failure messages, chaining and soft assertions as the checks of stepline.

Some facts shape the design:

- The overloads of `assert_that` are fixed in the source of stepline. Type checkers read them
  from there, and Python has no way to add an overload to a function of another package.
  A registry that maps `Money` to `MoneyAssert` at runtime would return the right class, but the
  editor would still offer only the checks of `ObjectAssert[Money]`, and ty would report the
  custom checks as missing attributes.
- A type checker can bind a type variable to the class passed in an argument. It cannot make the
  bound of one type variable depend on another, so it cannot check that the value fits the class.
- A check of stepline repeats the same frame around its logic: `__tracebackhide__ = True`, a call
  to `self._fail(...)` and `return self`. `_fail` is private, and a public name on the class would
  be treated as a check by the wrapper of [ADR 0011](0011-soft-assertions.md).

## Decision

!!! abstract "In short"

    A custom assertion class inherits `ObjectAssert[Money]`, marks each check with `@check` and
    reports a failure with `fail_check(...)`. Tests choose the class with
    `assert_that(price, using=MoneyAssert)`, which a type checker understands. There is no
    registry.

### Target picture

```python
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


assert_that(price, using=MoneyAssert).has_currency("EUR").is_expensive()
```

### Writing a check

- **`@check` turns a method into a check.** The method returns `None`, and the decorator returns
  the assertion itself, typed as the class, so the chain goes on. A method that returns anything
  else raises a `TypeError` at the call, so a leftover `return self` or a `return False` does not
  go unnoticed.
- **`fail_check(...)` reports a failure.** It takes `check`, `expected`, `found`, `negated` and
  `details` like `_fail`, and it is typed as `NoReturn`. It does not know the assertion, so it raises an
  internal exception. `@check` catches it and calls `_fail` with it, so the failure gets the
  description, the path of conversions and the usual message. The name avoids confusion with
  `pytest.fail`, which ends the test at once.
- **No `__tracebackhide__` is needed in the check.** The `AssertionFailedError` is raised by the
  decorator, not by the method, so the frame of the method does not show up in pytest's output.
- **`actual` is a public, read-only property** for the checked value, so a subclass does not need
  the private `_actual`. A property is not callable, so the wrapper of soft assertions skips it.
- **`@check` and `fail_check` are the extension API.** `_fail` stays private. Both are exported
  from `stepline.assertions`, next to `ObjectAssert`, and not from `stepline`, which only exports
  what every test needs.

### Binding the class to a type

- **The type argument binds the class.** `__init_subclass__` reads `Money` from the base
  `ObjectAssert[Money]`, also through generic classes in between, such as `SizedAssert[str]`.
  A class that leaves its type open, such as `class MyAssert[T](ObjectAssert[T])`, binds no type.
- **A class decorator does not replace the base class.** A decorator cannot change the static
  type of a class, so a type checker would not know `actual`, `is_equal_to` or the type of the
  value without the inheritance.

### Choosing the class

- **`assert_that(value, using=MoneyAssert)` returns a `MoneyAssert`.** It is an extra overload in
  front of the existing ones, bound to `type[A]` with `A: ObjectAssert[Any]`. A type checker knows
  the class from the argument, so the editor offers its checks and rejects typos. All other calls
  of `assert_that` stay unchanged.
- **`value_at` and `element_at` accept `using=`, too,** as in
  `value_at("price", using=MoneyAssert)`, so a custom class is available inside a chain. The
  expected type is left out, as the class already knows its type.
- **`using=` checks its argument at runtime,** for projects without a type checker. A class that
  does not inherit `ObjectAssert` raises a `TypeError`.
- **A value of the wrong type is a failed check,** as with `value_at`. If the bound type of the
  class does not match the value, the check `to be an instance of` fails with the usual message.
  Inside a soft assertions block, the failure is collected and the rest of the chain is skipped,
  as for a failed conversion. Types that `isinstance` cannot handle directly are checked by their
  origin, such as `Callable` for `Callable[..., object]`, and a union of classes is checked as a
  whole. A type parameter, `Any` or a union with a generic member is not checked.
- **`is_instance_of` and `is_not_instance_of` accept a union,** such as `int | str`. The check of
  the value type uses `is_instance_of`, and a bound type such as `bytes | bytearray` is a union.
  `isinstance` handles unions already, so only the annotation changes.

### Checking the class

- **Every public method of a custom class must be a check.** `__init_subclass__` raises a
  `TypeError` when the class is defined, so a mistake shows up at import, even if no test uses
  the class. Properties, static methods, class methods and private methods are allowed. `@check`
  records the methods it marks, so the check can tell them apart from other functions.
- **The classes of stepline are exempt for now.** They do not use `@check` yet. Moving them to
  `@check` is a separate refactoring, which must also allow conversions such as `as_url`.

## Alternatives

??? info "Register a class for a type with `@assertion_for(Money)`"

    `assert_that(price)` would return a `MoneyAssert` at runtime. But the overloads of
    `assert_that` cannot learn about `Money`, so the editor would offer only generic checks and
    ty would reject the custom ones. It also needs global state, rules for types that are
    registered twice and a way to reset it in tests. `using=` reaches the same result and is
    understood by type checkers. A registry can still be added later.

??? info "A typed helper in each project"

    A function such as `def assert_money(value: Money) -> MoneyAssert` is type-safe and needs no
    change in stepline. It stays a valid choice for projects that want their own name, but every
    project would have to write it, and tests would no longer read like `assert_that`.

??? info "Create the class directly"

    `MoneyAssert(price)` works without any change, too. But it reads differently from the rest of
    the tests and has no place for a check of the value type.

??? info "Let the type itself name its assertion class"

    An attribute on `Money` could point to `MoneyAssert`, and an overload could resolve it. But
    the production class would have to know about the test library.

??? info "Keep `__tracebackhide__`, `_fail` and `return self` in custom checks"

    No new API is needed. But every custom check would repeat stepline's frame and use a private
    method, and a forgotten `return self` would break the chain without an error.

## Consequences

<div class="grid" markdown>

!!! success "Positive"

    - Custom checks read like the target picture, without stepline's frame around the logic.
    - The editor offers custom checks after `using=`, and typos are found by the type checker.
    - Custom checks get failure messages, descriptions, conversion paths and soft assertions
      without extra code.
    - No global state, so tests stay independent of each other.

!!! warning "Negative"

    - Tests must name the class with `using=`. `assert_that(price)` alone still returns an
      `ObjectAssert[Money]`.
    - A type checker cannot check that the value fits the class. Only the runtime check finds it.
    - Until the refactoring, custom classes and the classes of stepline are written in two
      different ways.
    - PyCharm reads the method and not the type that `@check` gives it. It offers the custom
      checks, but reports "Function doesn't return anything" from the second check of a chain
      on, until the inspection is turned off.

</div>

*[ADR]: Architecture Decision Record
