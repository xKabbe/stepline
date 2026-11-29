---
icon: lucide/toggle-left
---

# Boolean

`assert_that` returns a `BooleanAssert` for `True` and `False`. It adds two checks that read
better than comparing with `is_equal_to(True)`:

```python
assert_that(user.is_active, description="active flag").is_true()
assert_that(order.is_canceled).is_false()
```

There are no negations: `is_not_true()` would mean the same as `is_false()`.

!!! note "Only real booleans"

    Values that are only truthy or falsy, such as `1`, `0` or `""`, are not booleans and get the
    assertion class of their own type. `assert_that(1)` returns a `NumberAssert`, which has no
    `is_true()`. To check a truthy value, convert it first: `assert_that(bool(value)).is_true()`.

<div class="api-reference" markdown>

::: stepline.assertions.BooleanAssert

</div>
