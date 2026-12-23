<p align="center">
    <picture>
        <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/xKabbe/stepline/main/docs/assets/brand/christmas/stepline-logo-tagline-800.png">
        <img src="https://raw.githubusercontent.com/xKabbe/stepline/main/docs/assets/brand/christmas/stepline-logo-tagline-on-light-800.png" alt="stepline – Step by step. Line by line.">
    </picture>
</p>

<p align="center">
    <a href="https://pypi.org/project/pytest-stepline/"><img alt="PyPI version" src="https://img.shields.io/pypi/v/pytest-stepline?label=PyPI&color=22d3ee&logo=pypi&logoColor=FFD242"></a>
    <a href="https://pypi.org/project/pytest-stepline/"><img alt="Supported Python versions" src="https://img.shields.io/pypi/pyversions/pytest-stepline?label=Python&color=45abf1&logo=python&logoColor=FFD43B"></a>
    <a href="https://docs.pytest.org/en/stable/"><img alt="pytest plugin" src="https://img.shields.io/badge/pytest-plugin-6884f3?logo=pytest&logoColor=0A9EDC"></a>
    <a href="https://github.com/xKabbe/stepline/blob/main/LICENSE"><img alt="License" src="https://img.shields.io/pypi/l/pytest-stepline?label=License&color=8b5cf6&logo=opensourceinitiative&logoColor=3DA639"></a>
</p>

<p align="center">
    <a href="https://github.com/xKabbe/stepline/actions/workflows/ci.yml"><img alt="CI status" src="https://img.shields.io/github/actions/workflow/status/xKabbe/stepline/ci.yml?branch=main&label=GitHub%20Actions&logo=githubactions"></a>
    <a href="https://github.com/xKabbe/stepline/actions/workflows/ci.yml"><img alt="Coverage 100 %" src="https://img.shields.io/badge/Pytest Coverage-100%25-brightgreen?logo=pytest"></a>
    <a href="https://xkabbe.github.io/stepline/"><img alt="Documentation build" src="https://img.shields.io/github/actions/workflow/status/xKabbe/stepline/docs.yml?branch=main&label=Docs&logo=readme"></a>
    <a href="https://github.com/j178/prek"><img alt="pre" src="https://raw.githubusercontent.com/j178/prek/main/docs/assets/badge.svg"></a>
    <a href="https://github.com/astral-sh/uv"><img alt="uv" src="https://img.shields.io/badge/uv-261230.svg?logo=uv&logoColor=#de5fe9"></a>
    <a href="https://github.com/astral-sh/ruff"><img alt="Ruff" src="https://custom-icon-badges.demolab.com/badge/Ruff-261230.svg?logo=ruff-logo"></a>
    <a href="https://github.com/astral-sh/ty"><img alt="ty" src="https://custom-icon-badges.demolab.com/badge/ty-261230.svg?logo=ty-astral-logo"></a>
    <a href="https://zensical.org/"><img alt="Built with Zensical" src="https://img.shields.io/badge/built%20with-Zensical-0f172a?logo=zensical"></a>
    <a href="https://www.conventionalcommits.org"><img alt="Conventional Commits" src="https://img.shields.io/badge/commits-conventional-fe5196?logo=conventionalcommits"></a>
</p>

<p align="center">
    <a href="https://xkabbe.github.io/stepline/">Documentation</a> ·
    <a href="https://pypi.org/project/pytest-stepline/">PyPI</a> ·
    <a href="https://github.com/xKabbe/stepline/blob/main/CHANGELOG.md">Changelog</a> ·
    <a href="https://github.com/xKabbe/stepline/milestones">Roadmap</a> ·
    <a href="https://github.com/xKabbe/stepline/releases">Releases</a>
</p>

---

`stepline` is a [pytest](https://docs.pytest.org) companion library for structured, readable tests:
steps that show what a test does, typed assertions that say what went wrong, and test documentation that lives right next to the code.

> [!NOTE]
> **Early development:** stepline is in alpha.
> Most features are still being built, and APIs may change between releases.

## Features

|    | Feature                                                                                   | Status       |
|----|-------------------------------------------------------------------------------------------|--------------|
| 🎯 | **Typed assertions**: fluent `assert_that(...)` with clear failure messages               | ✅ available |
| 🧱 | **Custom assertions**: write checks for your own types, with the same failure messages    | ✅ available |
| 🧩 | **pytest plugin**: works out of the box with your existing pytest setup                   | ✅ available |
| 💻 | **Command-line tool**: inspect your setup and export test documentation from the terminal | 🚧 partly    |
| 👣 | **Steps**: structure tests into named steps, as a context manager or decorator            | 🚧 planned   |
| 🏷️ | **Test metadata**: decorators for descriptions and issue links, plus a spec export        | 🚧 planned   |
| 📜 | **Console output**: modern, rich-based logging of steps and results                       | 🚧 planned   |
| ⏱️  | **Performance**: laps show where a slow test spends its time, more is planned            | 🚧 partly    |

## At a glance

<details open>
<summary><b>🎯 Typed assertions</b>: the checks fit the type of the value</summary>
<br>

`assert_that` picks the assertion class for the type of the value, so your editor only offers checks that make sense:

```python
from stepline import assert_that

assert_that(order.total).is_close_to(Decimal("19.99"), tolerance=Decimal("0.005"))
assert_that(user.name).is_not_blank().is_alphanumeric()
assert_that(response.json()).contains_entries({"status": 200, "name": "Ada"})
assert_that(invoice.due_date).is_weekday()
assert_that(response.headers["Location"]).as_url().is_relative().has_path("/login")
assert_that(lambda: parse("x")).raises(ValueError)
```

There are assertions for numbers, strings, bytes, collections, mappings, paths, dates, exceptions, callables and URLs.

</details>

<details>
<summary><b>💬 Readable failure messages</b>: what was expected, what was found, and why it differs</summary>
<br>

A failed check names the value, says what was expected and shows the difference as a tree:

```text
expected {'id': 7, 'name': 'Ada', 'status': 500} to contain the entries {'name': 'Ada', 'role': 'admin', 'status': 200}
├─ expected  {'name': 'Ada', 'role': 'admin', 'status': 200}
├─ actual    {'name': 'Ada', 'status': 500}
╰─ missing   ['role']
```

```text
expected [1, 2, 4] to contain only [1, 2, 3]
├─ expected    [1, 2, 3]
├─ actual      [1, 2, 4]
├─ missing     [3]
╰─ unexpected  [4]
```

The first line stands on its own, so pytest's short test summary already tells you what failed.

</details>

<details>
<summary><b>🔎 Into nested data</b>: check single values deep inside JSON</summary>
<br>

`value_at` switches the chain to the value under a key, with all checks of its type. Failure messages name the value by its path:

```python
assert_that(response.json(), description="response").value_at("items", list).has_length(3)
```

```text
response['items']: expected ['apple', 'pear'] to have a length of 3
├─ expected  3
╰─ actual    2
```

`element_at` does the same for the position in a list, also from the end with negative indexes:

```python
assert_that(response.json(), description="response").value_at("items", list).element_at(-1, str).is_equal_to("pear")
```

</details>

<details>
<summary><b>📋 Soft assertions</b>: see every failed check of a block at once</summary>
<br>

Inside a `with soft_assertions():` block, failed checks are collected and reported together at the end of the block, each with its line:

```python
with soft_assertions():
    assert_that(response.status_code, description="status").is_equal_to(201)
    assert_that(response.headers["Content-Type"], description="content type").starts_with("application/json")
    assert_that(response.json(), description="body").contains_keys("id", "name")
```

```text
2 of 3 checks failed

[1] tests/test_users.py:8
status: expected 500 to be equal to 201
├─ expected  201
╰─ actual    500

[2] tests/test_users.py:10
body: expected {'name': 'Ada'} to contain the keys ['id', 'name']
├─ expected  ['id', 'name']
├─ actual    ['name']
╰─ missing   ['id']
```

</details>

<details>
<summary><b>🧱 Custom assertions</b>: checks in the words of your domain</summary>
<br>

Write an assertion class for your own types. A check only holds its logic, `@check` does the rest:

```python
from stepline.assertions import ObjectAssert, check, fail_check


class MoneyAssert(ObjectAssert[Money]):
    @check
    def is_expensive(self) -> None:
        if self.actual.amount <= 100:
            fail_check("to be expensive", details={"limit": 100})


assert_that(order.total, description="total", using=MoneyAssert).is_expensive()
```

```text
total: expected Money(amount=50, currency='EUR') to be expensive
╰─ limit  100
```

Your editor offers the custom checks after `using=`, and they work inside soft assertions, too.

</details>

<details>
<summary><b>⏱️ Laps</b>: see where a slow test spends its time</summary>
<br>

Set `lap()` like a log statement, run the test, and read the summary at the end of the run:

```python
from stepline.performance import lap


def test_checkout(shop, customers):
    for customer in customers:
        order = shop.checkout(customer)
        lap("checkout")
        shop.delete_orders(customer)
        lap("cleanup")
```

```text
============================== stepline timings ===============================
tests/test_shop.py::test_checkout  1.21 s
├─ setup     301 ms  25 %  ███▉
├─ call      810 ms  67 %  ██████████▋
│  ├─ cleanup   682 ms  84 %  █████████████▍    8×  avg 85 ms  max 120 ms  lines 7 → 9
│  ├─ checkout  127 ms  16 %  ██▌               8×  avg 16 ms  max  18 ms  lines 4 → 7, 9 → 7
│  ╰─ untimed     1 ms  <1 %
╰─ teardown  101 ms   8 %  █▎
```

No option to turn on, and nothing is measured in tests without laps.

</details>

<details>
<summary><b>🧩 pytest plugin and command-line tool</b>: no setup needed</summary>
<br>

After installation, pytest picks up the plugin automatically and shows it in the session header. `stepline --version` shows the installed version and your environment. See [Quick check](#quick-check) below.

</details>

More in the [assertions guide](https://xkabbe.github.io/stepline/assertions/).

## Installation

stepline requires **Python 3.15** or newer.
It is a test tool, so add it as a development dependency:

```bash
# with uv
uv add --dev pytest-stepline

# with pip
pip install pytest-stepline
```

The package is called `pytest-stepline` on PyPI.
In your code, on the command line and in pytest, it is simply `stepline`.

## Quick check

After installation, pytest picks up the plugin automatically:

```console
$ pytest
=========================== test session starts ===========================
platform linux -- Python 3.15.2, pytest-9.2.0, pluggy-1.7.0
├─ stepline 0.0.1 · Python 3.15.2 · pytest 9.2.0
...
```

The command-line tool shows the installed version and your environment:

```bash
stepline --version
```

<p align="center">
    <img src="https://raw.githubusercontent.com/xKabbe/stepline/main/docs/assets/version-command.png" alt="stepline --version" width="640">
</p>

To switch the plugin off for a single run, use `pytest -p no:stepline`.

## Contributing

stepline is currently a personal project in early development and does not accept contributions yet.
This may change once the foundation is in place.
The [contributing guide](https://github.com/xKabbe/stepline/blob/main/.github/CONTRIBUTING.md) describes the development setup.

## License

stepline is released under the [MIT License](https://github.com/xKabbe/stepline/blob/main/LICENSE).
