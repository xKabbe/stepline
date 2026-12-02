---
icon: lucide/hash
---

# Number

`assert_that` returns a `NumberAssert` for `int`, `float`, `Decimal` and `Fraction`. Its checks
cover signs, comparisons, ranges, approximate equality, absolute values, whole numbers, decimal
places and special values:

```python
assert_that(order.total, description="order total").is_positive().has_at_most_decimal_places(2)
assert_that(response.status_code).is_between(200, 299)
assert_that(0.1 + 0.2).is_close_to(0.3, tolerance=1e-9)
```

`True` and `False` are not numbers here: they get a [`BooleanAssert`](boolean_assert.md), even
though `bool` is a subclass of `int` in Python.

## Sign

`is_positive` and `is_negative` exclude zero, their negations include it:

| Check             | Passes for | Zero  |
|-------------------|------------|-------|
| `is_positive`     | `> 0`      | fails |
| `is_not_positive` | `<= 0`     | passes|
| `is_negative`     | `< 0`      | fails |
| `is_not_negative` | `>= 0`     | passes|

```python
assert_that(cart.item_count).is_not_negative()
assert_that(price_change).is_not_positive()
```

## Comparisons and ranges

The comparisons have no negations, because `is_not_greater_than` would mean the same as
`is_less_than_or_equal_to`. `is_between` includes both bounds, `is_strictly_between` excludes
them:

```python
assert_that(user.age).is_greater_than_or_equal_to(18)
assert_that(response.status_code).is_between(200, 299)
assert_that(model.confidence).is_strictly_between(0, 1)
```

## Approximate equality

`float` cannot store most decimal fractions exactly, so `0.1 + 0.2` is not equal to `0.3`.
`is_close_to` allows an absolute tolerance, `is_within_percent_of` a tolerance relative to the
expected value. A distance exactly on the tolerance passes:

```python
assert_that(0.1 + 0.2).is_close_to(0.3, tolerance=1e-9)
assert_that(response_time).is_within_percent_of(200, percent=10)
```

## Whole numbers and decimal places

These checks look at the value, not at the type, so `2.0` and `Decimal("4.00")` are whole
numbers. Calculations are exact, which matters for multiples: `Decimal("0.3")` is a multiple of
`Decimal("0.1")`, but the `float` values `0.3` and `0.1` are not.

```python
assert_that(page_size).is_multiple_of(10)
assert_that(cash_price).is_multiple_of(Decimal("0.05"))
assert_that(product.price).has_at_most_decimal_places(2)
```

For `Decimal`, trailing zeros count as decimal places: `Decimal("1.50")` has two.

## NaN and infinity

NaN is not equal to anything, not even to itself. It fails every check except `is_nan` and
`is_not_nan`, including the negated ones, so `is_not_zero` fails for NaN, too. Infinite values
take part in comparisons as usual.

```python
assert_that(model.loss).is_not_nan()
assert_that(sensor.reading).is_finite()
```

!!! note "Invalid arguments"

    Arguments that make a check meaningless, such as a negative tolerance, a divisor of zero or
    a lower bound above the upper bound, raise a `ValueError` instead of failing the check. They
    are a mistake in the test, not in the tested code.

<div class="api-reference" markdown>

::: stepline.assertions.NumberAssert

</div>
