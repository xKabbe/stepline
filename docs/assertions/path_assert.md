---
icon: lucide/folder-tree
---

# Path

`assert_that` returns a `PathAssert` for `pathlib.Path` values. Its checks cover the path
itself, such as its name and suffix, and the file or directory it points to:

```python
assert_that(tmp_path / "report.csv", description="report").is_file().has_suffix(".csv")
assert_that(output_dir).is_directory().contains_file("summary.json")
assert_that(log_file).has_text_containing("finished without errors")
```

Only `Path` values get these checks. A path given as a `str` is a string and gets a
[`StringAssert`](string_assert.md). Wrap it in `Path(...)` to check it as a path:

```python
assert_that(Path(settings.export_dir)).is_directory()
```

## With or without the file system

Some checks only look at the path, others read the file system:

| Checks                                                                 | File system |
|------------------------------------------------------------------------|-------------|
| `is_absolute`, `is_relative`                                           | no          |
| `has_name`, `has_suffix`, `has_suffixes`, `has_stem`, `has_parent`     | no          |
| `exists`, `does_not_exist`, `is_file`, `is_directory`, `is_symlink`    | yes         |
| `is_empty`, `has_text`, `has_text_containing`, `has_size`              | yes         |
| `contains_file`, `contains_entry`                                      | yes         |

The checks without the file system also work for paths that do not exist, for example to check
the name a function builds before it writes the file.

## Existence and kind

`exists` and `does_not_exist` follow `Path.exists`, so a symbolic link whose target is missing
does not exist. `is_file` and `is_directory` follow symbolic links, `is_symlink` does not.

When a check expects a certain kind of path, the failure message names what the path is
instead:

```text
expected PosixPath('/tmp/exports/report.csv') to be a file
╰─ is  'missing'
```

## Name parts

`has_name` compares the whole last part of the path, `has_stem` the name without its last
suffix. `has_suffix` checks the last suffix with its dot, and `has_suffixes` the last few:

```python
assert_that(Path("backup.tar.gz")).has_suffix(".gz")
assert_that(Path("report-1.2.tar.gz")).has_suffixes(".tar", ".gz")
```

Dots earlier in the name do not matter for `has_suffixes`, so a version number such as `1.2`
does not get in the way. The failure message shows all suffixes of the name:

```text
expected PosixPath('backup.zip') to have the suffixes ['.tar', '.gz']
├─ expected  ['.tar', '.gz']
╰─ actual    ['.zip']
```

## Content

`is_empty` passes for a file without bytes and a directory without entries. `has_size` counts
bytes, not characters. `has_text` and `has_text_containing` read the file as UTF-8, or with the
given encoding:

```python
assert_that(tmp_path / "errors.log").is_empty()
assert_that(tmp_path / "greeting.txt").has_text("Hello, Ada!\n")
assert_that(legacy_export).has_text_containing("Grüße", encoding="latin-1")
```

Line endings are read as `\n` on every system, so a test that compares text passes on Windows as
well. A trailing line break is part of the text, so `has_text` needs it if the file ends with
one.

If the path is missing or not a file, the content checks fail and name what the path is, instead
of raising an `OSError`. If the file cannot be decoded, the message names the position, the
bytes and the reason, as for [`decodes_to`](bytes_assert.md#encoding).

## Directories

`contains_file` looks for a file in a directory, `contains_entry` for any entry, also a
subdirectory or a symbolic link. The name may contain subdirectories, such as
`"2026/summary.txt"`. The failure message lists the entries in sorted order, so it is the same
on every system:

```text
expected PosixPath('/tmp/exports') to contain the file 'summary.json'
├─ expected  'summary.json'
╰─ actual    ['report.csv', 'summary.csv']
```

## Testing across systems

Paths behave differently on Linux, macOS and Windows. A few things help to keep tests portable:

- Use pytest's `tmp_path` fixture for paths on the file system. It is absolute on every system
  and removed after a while.
- On Windows, a path needs a drive to be absolute, so `Path("/reports")` is relative there. Build
  absolute paths from `tmp_path` instead of writing them by hand.
- Symbolic links need extra rights on Windows. Skip tests that create them when the system does
  not allow it.

!!! note "Invalid arguments"

    A suffix without a dot, no suffixes for `has_suffixes`, an empty text for
    `has_text_containing`, a negative size, an empty or absolute name for `contains_file` and
    `contains_entry`, and an unknown encoding raise a `ValueError` instead of failing the check.
    They are a mistake in the test, not in the tested code.

<div class="api-reference" markdown>

::: stepline.assertions.PathAssert

</div>
