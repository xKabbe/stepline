---
icon: lucide/plug
---

# Plugin

stepline installs as a regular pytest plugin. It registers itself automatically and works
with your existing setup and fixtures.

## Activation

The plugin is active as soon as `pytest-stepline` is installed. To switch it off for a single
run, use pytest's own option:

```bash
pytest -p no:stepline
```

## Test session header

At the start of a test run, stepline adds a line with the versions in use to the header:

```text
├─ stepline 0.1.0 · Python 3.15.2 · pytest 9.2.0
```

On special days, a greeting follows:

```text
├─ stepline 0.1.0 · Python 3.15.2 · pytest 9.2.0
╰─ 🎄 Merry Christmas! May all your tests be green. ✨
```

Greetings appear during Advent and at Christmas, on New Year's Eve and Day, at Easter, on Pi
Day, at Halloween, on Programmers' Day and on the birthday of stepline. To turn them off, for
example to keep CI logs free of emojis, set `stepline_greetings` to `false`.

## Configuration

stepline reads its options from the pytest configuration, for example from `pyproject.toml`:

```toml
[tool.pytest.ini_options]
stepline_greetings = false
```

In a `pytest.ini`, the section is called `[pytest]` instead. To change an option for a single
run, use pytest's `-o` option:

```bash
pytest -o stepline_greetings=false
```

| Option               | Type | Default | Description                                                  |
|----------------------|------|---------|--------------------------------------------------------------|
| `stepline_greetings` | bool | `true`  | Show a greeting on special days in the test session header. |

`pytest --help` lists all options of stepline as well, under `[pytest] ini-options`.

!!! info "Planned"

    Options for the output and the integration of steps and assertions into the test report
    follow with the next features.
