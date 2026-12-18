# 0010: Conversions Between Assertion Classes

!!! success "Status: Accepted · 2026-12-18"

## Context

[ADR 0008](0008-assertion-api-design.md) lets assertion classes offer `as_…()` methods that
convert the value and return another assertion class, for example `as_url()` on strings.
Two conversions exist now, and they raised questions that ADR 0008 does not answer:

- `StringAssert.as_url()` (#51) always returns a `UrlAssert`. Its result does not depend on
  the value.
- `MappingAssert.value_at(key, expected_type)` (#84) returns the assertion for the value under a
  key. At runtime, the class follows the type of the value, as with `assert_that`. A type
  checker only knows the value type of the mapping, which is `Any` for JSON. Without more
  information, the editor offers only the generic checks, and ty reports type-specific checks
  such as `has_length` as errors, although they work at runtime.
- `value_at` does not start with `as_`, as it does not show the same value in another form but
  switches to a part of it.

More conversions are planned, starting with `element_at(index, expected_type)` for sequences.
They should follow the same rules.

## Decision

!!! abstract "In short"

    A conversion is a method that switches the chain to another value or another view of it and
    returns the assertion class for it. If that class depends on the value, the conversion
    requires the expected type as an argument, checks it with `isinstance` at runtime and uses it
    to tell type checkers which class it returns.

- **Fixed result:** A conversion that always returns the same class, such as `as_url()`, takes
  no type. Its return type is that class.
- **Result depends on the value:** A conversion such as `value_at()` requires the expected type.
  Overloads map the type to the assertion class, in the same order as the overloads of
  `assert_that`. `object` stands for a value of any type and gives `ObjectAssert`.
- **The runtime class follows the value**, not the given type. `True` gets a `BooleanAssert`,
  also if `int` was given, as `bool` is a subclass of `int`.
- **The type check is part of the conversion.** A value of another type fails as with
  `is_instance_of`. The type must be a class, not a generic alias such as `list[str]`.
- **A conversion is a check of its own.** It fails if the value cannot be converted, for
  example a string with a space for `as_url()` or a missing key for `value_at()`.
- **Descriptions:** A conversion to another view of the same value, such as `as_url()`, keeps
  the description. A conversion to a part of the value, such as `value_at()`, extends it with
  the path, for example `response['user']`. Failure messages show the original value.
- **Naming:** `as_…()` is used for another view of the same value. A conversion to a part of the
  value is named after what it selects, such as `value_at()` or `element_at()`.
- **Nested values** are reached by chaining conversions, each step with its own type. A path
  notation such as `value_at("user", "address", "city")` is not planned.

## Alternatives

??? info "Return `ObjectAssert` without a type"

    Honest about what the type checker knows, but the editor offers only the generic checks, and
    every type-specific check after the conversion is reported as an error, although it works at
    runtime.

??? info "An optional type"

    Without a type, the conversion returns `ObjectAssert`, with a type the matching class. This
    keeps simple checks short, such as `value_at("status").is_equal_to(200)`, but the editor
    reports an error as soon as a type-specific check follows a conversion without a type. Two
    ways to call the same method make the rule harder to remember.

??? info "Return `Any`"

    The type checker reports nothing after the conversion. It also checks nothing, so a typo
    such as `has_length` only shows up when the test runs.

??? info "Use `as_…()` for every conversion"

    One prefix for all conversions, as ADR 0008 suggests. `as_value_at()` or `as_element()`
    read less naturally than `value_at()` and `element_at()`, and `as_` would no longer say that
    the value stays the same.

## Consequences

<div class="grid" markdown>

!!! success "Positive"

    - The editor always offers the checks that fit the converted value, and ty reports no false
      errors.
    - The type check doubles as a check of the structure, which API tests need anyway.
    - Every new conversion follows the same rules, so the API stays predictable.

!!! warning "Negative"

    - Simple checks need a type, too: `value_at("status", int).is_equal_to(200)`.
    - A value that may have any type, or must be `None`, needs `object` as its type.
    - The overloads of a conversion repeat those of `assert_that` and must be kept in step with
      them when a new assertion class is added.

</div>

*[ADR]: Architecture Decision Record
