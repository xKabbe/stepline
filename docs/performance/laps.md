---
icon: lucide/timer
---

# Laps

When a test is slow, laps show where its time goes. `lap("checkout")` books the time since the
previous lap under a name, like the lap button of a stopwatch. A test that calls `lap()` is
measured and shown in a summary at the end of the run, without an option to turn on:

```python
from stepline.performance import lap, skip_lap


def test_checkout_with_all_payment_methods(shop, catalog, customers, subtests):
    products = catalog.seed(count=20)
    lap("seed catalog")

    sessions = {customer: shop.login(customer) for customer in customers}
    lap("login")

    shop.wait_until_indexed(products)
    skip_lap()

    for customer, payment, coupon in product(customers, PaymentMethod, COUPONS):
        with subtests.test(customer=customer.name, payment=payment.value, coupon=coupon):
            try:
                order = sessions[customer].checkout(products[:3], payment=payment, coupon=coupon)
                lap("checkout")
                assert_that(order.status).is_equal_to("paid")
                lap("assertions")
            finally:
                shop.delete_orders(customer)
                lap("cleanup")
```

```text
============================== stepline timings ===============================
tests/test_checkout.py::test_checkout_with_all_payment_methods  2.04 s
├─ setup     301 ms  15 %  ██▍
├─ call      1.64 s  80 %  ████████████▉
│  ├─ cleanup       682 ms  42 %  ██████▋           8×  avg 85 ms  max 120 ms  lines 20 → 23
│  ├─ checkout      407 ms  25 %  ████              8×  avg 51 ms  max  51 ms  lines 12 → 18, 23 → 18
│  ├─ login         200 ms  12 %  ██                                           lines 6 → 9
│  ├─ seed catalog  200 ms  12 %  ██                                           lines 4 → 6
│  ├─ assertions    406 µs  <1 %                    8×  avg 51 µs  max 113 µs  lines 18 → 20
│  ╰─ untimed       151 ms   9 %  █▌
╰─ teardown  101 ms   5 %  ▊
```

The cleanup takes 42 % of the test and grows with every subtest, so that is where to look.

Laps are made for debugging: set them like log statements, run the test, read the summary,
and remove them again. A lap is one line, so it can be moved freely without indenting any
code.

## How laps measure

- **The first lap starts with the test.** Fixtures are not part of any lap. Their time shows
  as setup and teardown.
- **Every lap ends where it is called** and books the time since the previous lap.
- **`skip_lap()` starts a new lap without booking the time before it.** That time shows as
  "untimed", for parts that are not of interest, such as waiting for a search index.
- **The time after the last lap is "untimed" as well,** so the laps and "untimed" add up to
  the call.

Laps with the same name are added up. A lap that ran more than once shows how often it ran,
its average and its slowest run, so a single slow run stands out from a lap that is slow
every time.

!!! tip "Everything between two laps counts"

    A lap books all code since the previous mark, also code that does not belong to it. If
    you forget a lap between two others, the next lap books the time of both. The lines in
    the summary show what each lap measured, so a lap that covers more lines than expected
    stands out.

## Loops and subtests

A test has one timeline, also with subtests. A subtest does not start a new lap, so laps in
a loop are added up over all its runs. The first run of a lap in a loop starts at another
place than the following ones, after the lap before the loop. The summary shows every range
that occurred, such as `lines 12 → 18, 23 → 18` for the checkout above.

## Laps in helpers

`lap()` works anywhere in the code that a test runs, also in page objects, API clients or
other helpers, without passing anything through. To look into a slow helper, set laps there:

```python
class ShopClient:
    def delete_orders(self, customer: Customer) -> None:
        rows = self._select_orders(customer)
        lap("select orders")
        self._delete(rows)
        lap("delete rows")
```

Laps in helpers share the timeline of the test. The first lap in the helper starts at the
previous lap in the test. Ranges that leave the file of the test are shown with their files,
each on a line of its own:

```text
│  ├─ delete rows     550 ms  34 %  █████▍          8×  avg 69 ms  max 98 ms
│  │    tests/helpers/shop.py:57 → 59
│  ├─ select orders   130 ms   8 %  █▎              8×  avg 16 ms  max 18 ms
│  │    tests/test_checkout.py:20 → tests/helpers/shop.py:57
```

Outside a test, such as in a script that uses the same helper, `lap()` and `skip_lap()` do
nothing.

## Reading the summary

The summary appears after the warnings, in the same place as pytest's `--durations`. It shows
every test that called `lap()`, the slowest first, and leaves out tests without laps.

- **Setup, call and teardown** are measured by pytest. Their shares refer to the whole test.
- **The laps and "untimed"** are shown inside the call, sorted by their duration. Their shares
  refer to the call.
- **Colors** point at the laps that matter: red from 50 % of the call, yellow from 25 %, green
  below. A setup or teardown that takes half of the test or more is red as well, as it points
  at a slow fixture. With `--color=no`, the summary is plain text.
- **Durations** take the unit that fits, from `µs` to `s`.

## pytest-xdist

Laps work the same with pytest-xdist. They are measured in the workers and shown together at
the end of the run in the main process.

## Limits

- **Laps in threads** that a test starts do nothing, as threads do not take over the timeline
  of the test.
- **A lap that is left in the code** keeps showing the summary in every run, also in CI. It
  does not fail anything, so remove laps when the debugging is done.

The design and the alternatives that were considered are recorded in
[ADR 0013](../adr/0013-laps.md).

<div class="api-reference" markdown>

::: stepline.performance.lap

::: stepline.performance.skip_lap

</div>
