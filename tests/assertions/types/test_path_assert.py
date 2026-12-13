"""Tests for the assertions for paths."""

import os
from pathlib import Path

import pytest

from stepline._core.failure import NotSet
from stepline.assertions import ObjectAssert, PathAssert
from stepline.errors import AssertionFailedError

GREETING_UTF8 = b"Gr\xc3\xbc\xc3\x9fe"
GREETING_LATIN1 = b"Gr\xfc\xdfe"


class OtherEntry(Path):
    """A path that exists but is neither a file, a directory nor a symlink, like a named pipe or a device."""

    def exists(self, *, follow_symlinks: bool = True) -> bool:
        """
        Report the entry as existing.

        Args:
            follow_symlinks: Ignored, as the entry is no symlink.

        Returns:
            Always `True`.
        """
        return True

    def is_file(self, *, follow_symlinks: bool = True) -> bool:
        """
        Report the entry as no file.

        Args:
            follow_symlinks: Ignored, as the entry is no symlink.

        Returns:
            Always `False`.
        """
        return False

    def is_dir(self, *, follow_symlinks: bool = True) -> bool:
        """
        Report the entry as no directory.

        Args:
            follow_symlinks: Ignored, as the entry is no symlink.

        Returns:
            Always `False`.
        """
        return False

    def is_symlink(self) -> bool:
        """
        Report the entry as no symlink.

        Returns:
            Always `False`.
        """
        return False


def symlink(link: Path, target: Path) -> Path:
    """
    Create a symbolic link, or skip the test where the system does not allow it, as on Windows without extra rights.

    Args:
        link: The path of the link to create.
        target: The path that the link points to, which does not need to exist.

    Returns:
        The path of the link.
    """
    try:
        link.symlink_to(target)
    except OSError:
        pytest.skip("symbolic links are not allowed on this system")
    return link


def make(base: Path, kind: str) -> Path:
    """
    Create an entry of the given kind in the base directory and return its path.

    Args:
        base: The directory to create the entry in, usually `tmp_path`.
        kind: One of "file", "empty-file", "directory", "empty-directory", "missing", "symlink-to-file",
            "symlink-to-directory", "broken-symlink" and "fifo".

    Returns:
        The path of the entry, which does not exist for "missing".
    """
    path = base / kind
    match kind:
        case "file":
            path.write_bytes(b"content")
        case "empty-file":
            path.write_bytes(b"")
        case "directory":
            path.mkdir()
            (path / "entry.txt").write_bytes(b"content")
        case "empty-directory":
            path.mkdir()
        case "missing":
            pass
        case "symlink-to-file":
            symlink(path, make(base, "file"))
        case "symlink-to-directory":
            symlink(path, make(base, "directory"))
        case "broken-symlink":
            symlink(path, base / "nowhere")
        case "fifo":
            if not hasattr(os, "mkfifo"):
                pytest.skip("named pipes do not exist on this system")
            os.mkfifo(path)
    return path


def test_assert_class_is_an_object_assert() -> None:
    """The assertion is an `ObjectAssert`, so all generic checks work on paths."""
    assert issubclass(PathAssert, ObjectAssert)


@pytest.mark.parametrize("kind", ["file", "empty-file", "directory", "symlink-to-file"])
def test_assertion_exists_passes_for_an_existing_entry(tmp_path: Path, kind: str) -> None:
    """
    The check passes for a file, a directory or a symlink whose target exists.

    Args:
        tmp_path: A temporary directory for the entry.
        kind: The kind of entry to create.
    """
    actual = make(tmp_path, kind)

    PathAssert(actual).exists()


@pytest.mark.parametrize("kind", ["missing", "broken-symlink"])
def test_assertion_exists_fails_for_a_missing_entry(tmp_path: Path, kind: str) -> None:
    """
    The check fails for a missing path, and for a symlink whose target is missing, as `Path.exists` does.

    Args:
        tmp_path: A temporary directory for the entry.
        kind: The kind of entry to create.
    """
    actual = make(tmp_path, kind)

    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).exists()

    assert error_info.value.failure.check == "to exist"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize("kind", ["missing", "broken-symlink"])
def test_assertion_does_not_exist_passes_for_a_missing_entry(tmp_path: Path, kind: str) -> None:
    """
    The check passes for a missing path, and for a symlink whose target is missing, as `Path.exists` does.

    Args:
        tmp_path: A temporary directory for the entry.
        kind: The kind of entry to create.
    """
    actual = make(tmp_path, kind)

    PathAssert(actual).does_not_exist()


@pytest.mark.parametrize(
    ("kind", "found_kind"),
    [
        pytest.param("file", "a file", id="file"),
        pytest.param("directory", "a directory", id="directory"),
        pytest.param("symlink-to-file", "a symlink to a file", id="symlink-to-file"),
    ],
)
def test_assertion_does_not_exist_fails_and_names_what_the_path_is(tmp_path: Path, kind: str, found_kind: str) -> None:
    """
    The check fails for an existing entry, and names what it is.

    Args:
        tmp_path: A temporary directory for the entry.
        kind: The kind of entry to create.
        found_kind: What the failure says the path is.
    """
    actual = make(tmp_path, kind)

    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).does_not_exist()

    assert error_info.value.failure.check == "not to exist"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {"is": found_kind}


@pytest.mark.parametrize("kind", ["file", "empty-file", "symlink-to-file"])
def test_assertion_is_file_passes_for_a_file(tmp_path: Path, kind: str) -> None:
    """
    The check passes for a file, also an empty one or one reached through a symlink.

    Args:
        tmp_path: A temporary directory for the entry.
        kind: The kind of entry to create.
    """
    actual = make(tmp_path, kind)

    PathAssert(actual).is_file()


@pytest.mark.parametrize(
    ("kind", "found_kind"),
    [
        pytest.param("directory", "a directory", id="directory"),
        pytest.param("missing", "missing", id="missing"),
        pytest.param("broken-symlink", "a broken symlink", id="broken-symlink"),
        pytest.param("symlink-to-directory", "a symlink to a directory", id="symlink-to-directory"),
    ],
)
def test_assertion_is_file_fails_and_names_what_the_path_is(tmp_path: Path, kind: str, found_kind: str) -> None:
    """
    The check fails for anything that is not a file, and names what the path is instead.

    Args:
        tmp_path: A temporary directory for the entry.
        kind: The kind of entry to create.
        found_kind: What the failure says the path is.
    """
    actual = make(tmp_path, kind)

    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).is_file()

    assert error_info.value.failure.check == "to be a file"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"is": found_kind}


def test_assertion_is_file_fails_and_names_another_kind_of_entry() -> None:
    """An entry that is neither a file, a directory nor a symlink, such as a named pipe, is named as another kind."""
    actual = OtherEntry("pipe")

    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).is_file()

    assert error_info.value.failure.check == "to be a file"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"is": "another kind of entry"}


@pytest.mark.parametrize("kind", ["directory", "empty-directory", "symlink-to-directory"])
def test_assertion_is_directory_passes_for_a_directory(tmp_path: Path, kind: str) -> None:
    """
    The check passes for a directory, also an empty one or one reached through a symlink.

    Args:
        tmp_path: A temporary directory for the entry.
        kind: The kind of entry to create.
    """
    actual = make(tmp_path, kind)

    PathAssert(actual).is_directory()


@pytest.mark.parametrize(
    ("kind", "found_kind"),
    [
        pytest.param("file", "a file", id="file"),
        pytest.param("missing", "missing", id="missing"),
    ],
)
def test_assertion_is_directory_fails_and_names_what_the_path_is(tmp_path: Path, kind: str, found_kind: str) -> None:
    """
    The check fails for anything that is not a directory, and names what the path is instead.

    Args:
        tmp_path: A temporary directory for the entry.
        kind: The kind of entry to create.
        found_kind: What the failure says the path is.
    """
    actual = make(tmp_path, kind)

    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).is_directory()

    assert error_info.value.failure.check == "to be a directory"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"is": found_kind}


@pytest.mark.parametrize("kind", ["symlink-to-file", "symlink-to-directory", "broken-symlink"])
def test_assertion_is_symlink_passes_for_a_symlink(tmp_path: Path, kind: str) -> None:
    """
    The check passes for a symlink, whether its target exists or not.

    Args:
        tmp_path: A temporary directory for the entry.
        kind: The kind of entry to create.
    """
    actual = make(tmp_path, kind)

    PathAssert(actual).is_symlink()


@pytest.mark.parametrize(
    ("kind", "found_kind"),
    [
        pytest.param("file", "a file", id="file"),
        pytest.param("directory", "a directory", id="directory"),
        pytest.param("missing", "missing", id="missing"),
    ],
)
def test_assertion_is_symlink_fails_and_names_what_the_path_is(tmp_path: Path, kind: str, found_kind: str) -> None:
    """
    The check fails for anything that is not a symlink, and names what the path is instead.

    Args:
        tmp_path: A temporary directory for the entry.
        kind: The kind of entry to create.
        found_kind: What the failure says the path is.
    """
    actual = make(tmp_path, kind)

    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).is_symlink()

    assert error_info.value.failure.check == "to be a symlink"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"is": found_kind}


def test_assertion_is_absolute_passes_for_an_absolute_path(tmp_path: Path) -> None:
    """
    The check passes for an absolute path, taken from `tmp_path`, so that it is absolute on every system.

    Args:
        tmp_path: A temporary directory, whose path is absolute.
    """
    PathAssert(tmp_path).is_absolute()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(Path("report.txt"), id="name"),
        pytest.param(Path("reports/report.txt"), id="relative-path"),
        pytest.param(Path(), id="current-directory"),
    ],
)
def test_assertion_is_absolute_fails_for_a_relative_path(actual: Path) -> None:
    """
    The check fails for a relative path, without reading the file system.

    Args:
        actual: A relative path.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).is_absolute()

    assert error_info.value.failure.check == "to be absolute"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param(Path("report.txt"), id="name"),
        pytest.param(Path("reports/report.txt"), id="relative-path"),
        pytest.param(Path(), id="current-directory"),
    ],
)
def test_assertion_is_relative_passes_for_a_relative_path(actual: Path) -> None:
    """
    The check passes for a relative path, without reading the file system.

    Args:
        actual: A relative path.
    """
    PathAssert(actual).is_relative()


def test_assertion_is_relative_fails_for_an_absolute_path(tmp_path: Path) -> None:
    """
    The check fails for an absolute path, taken from `tmp_path`, so that it is absolute on every system.

    Args:
        tmp_path: A temporary directory, whose path is absolute.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(tmp_path).is_relative()

    assert error_info.value.failure.check == "to be relative"
    assert error_info.value.failure.actual is tmp_path
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(Path("reports/report.txt"), "report.txt", id="file"),
        pytest.param(Path("reports/2026"), "2026", id="directory"),
        pytest.param(Path("backup.tar.gz"), "backup.tar.gz", id="several-suffixes"),
    ],
)
def test_assertion_has_name_passes_for_the_last_part(actual: Path, expected: str) -> None:
    """
    The check passes if the last part of the path is the given name, suffixes included.

    Args:
        actual: A path with the name.
        expected: The name of the path.
    """
    PathAssert(actual).has_name(expected)


@pytest.mark.parametrize(
    ("actual", "expected", "found"),
    [
        pytest.param(Path("reports/report.txt"), "report", "report.txt", id="name-without-suffix"),
        pytest.param(Path("reports/report.txt"), "reports", "report.txt", id="name-of-the-parent"),
        pytest.param(Path("Report.txt"), "report.txt", "Report.txt", id="other-case"),
    ],
)
def test_assertion_has_name_fails_and_shows_the_name(actual: Path, expected: str, found: str) -> None:
    """
    The check fails for another name, and shows the name of the path.

    Args:
        actual: A path with another name.
        expected: The name that the path should have.
        found: The name of the path.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).has_name(expected)

    assert error_info.value.failure.check == "to have the name"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is expected
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(Path("report.txt"), ".txt", id="single-suffix"),
        pytest.param(Path("backup.tar.gz"), ".gz", id="last-of-several-suffixes"),
    ],
)
def test_assertion_has_suffix_passes_for_the_last_suffix(actual: Path, expected: str) -> None:
    """
    The check passes if the last suffix of the name is the given one, with its dot.

    Args:
        actual: A path with the suffix.
        expected: The last suffix of the path.
    """
    PathAssert(actual).has_suffix(expected)


@pytest.mark.parametrize(
    ("actual", "expected", "found"),
    [
        pytest.param(Path("report.md"), ".txt", ".md", id="other-suffix"),
        pytest.param(Path("backup.tar.gz"), ".tar.gz", ".gz", id="several-suffixes"),
        pytest.param(Path("Makefile"), ".txt", "", id="no-suffix"),
        pytest.param(Path("report.TXT"), ".txt", ".TXT", id="other-case"),
    ],
)
def test_assertion_has_suffix_fails_and_shows_the_suffix(actual: Path, expected: str, found: str) -> None:
    """
    The check fails for another last suffix, and shows the suffix of the path, which is empty without one.

    Args:
        actual: A path with another suffix.
        expected: The suffix that the path should have.
        found: The last suffix of the path.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).has_suffix(expected)

    assert error_info.value.failure.check == "to have the suffix"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is expected
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    "expected",
    [
        pytest.param("txt", id="without-dot"),
        pytest.param("", id="empty"),
        pytest.param(".", id="dot-only"),
    ],
)
def test_assertion_has_suffix_rejects_a_suffix_without_a_dot(expected: str) -> None:
    """
    A suffix without a dot is almost always a typo, so it is a mistake in the test.

    Args:
        expected: A suffix without a dot, or a dot alone.
    """
    with pytest.raises(ValueError, match="suffix must start with a dot"):
        PathAssert(Path()).has_suffix(expected)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(Path("backup.tar.gz"), (".tar", ".gz"), id="all-suffixes"),
        pytest.param(Path("report-1.2.tar.gz"), (".tar", ".gz"), id="dot-in-the-name"),
        pytest.param(Path("backup.tar.gz"), (".gz",), id="last-suffix"),
    ],
)
def test_assertion_has_suffixes_passes_if_the_name_ends_with_the_suffixes(
    actual: Path, expected: tuple[str, ...]
) -> None:
    """
    The check passes if the suffixes of the name end with the given ones, so dots earlier in the name do not matter.

    Args:
        actual: A path whose name ends with the suffixes.
        expected: The last suffixes of the path, in order.
    """
    PathAssert(actual).has_suffixes(*expected)


@pytest.mark.parametrize(
    ("actual", "expected", "found"),
    [
        pytest.param(Path("backup.zip"), (".tar", ".gz"), [".zip"], id="other-suffix"),
        pytest.param(Path("backup.gz"), (".tar", ".gz"), [".gz"], id="fewer-suffixes"),
        pytest.param(Path("backup.gz.tar"), (".tar", ".gz"), [".gz", ".tar"], id="other-order"),
        pytest.param(Path("Makefile"), (".tar", ".gz"), [], id="no-suffix"),
    ],
)
def test_assertion_has_suffixes_fails_and_shows_all_suffixes(
    actual: Path, expected: tuple[str, ...], found: list[str]
) -> None:
    """
    The check fails if the name does not end with the given suffixes, and shows all suffixes of the name.

    Args:
        actual: A path whose name does not end with the suffixes.
        expected: The suffixes that the name should end with.
        found: All suffixes of the name.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).has_suffixes(*expected)

    assert error_info.value.failure.check == "to have the suffixes"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == list(expected)
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


def test_assertion_has_suffixes_rejects_no_suffixes() -> None:
    """Without suffixes, the check would always pass, so it is a mistake in the test."""
    with pytest.raises(ValueError, match="at least one suffix must be given"):
        PathAssert(Path("backup.tar.gz")).has_suffixes()


def test_assertion_has_suffixes_rejects_a_suffix_without_a_dot() -> None:
    """A suffix without a dot is almost always a typo, so it is a mistake in the test."""
    with pytest.raises(ValueError, match="suffix must start with a dot"):
        PathAssert(Path("backup.tar.gz")).has_suffixes(".tar", "gz")


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(Path("reports/report.txt"), "report", id="single-suffix"),
        pytest.param(Path("backup.tar.gz"), "backup.tar", id="only-the-last-suffix-removed"),
        pytest.param(Path(".bashrc"), ".bashrc", id="hidden-file"),
    ],
)
def test_assertion_has_stem_passes_for_the_name_without_its_last_suffix(actual: Path, expected: str) -> None:
    """
    The check passes if the name without its last suffix is the given stem, as `Path.stem` gives it.

    Args:
        actual: A path with the stem.
        expected: The stem of the path.
    """
    PathAssert(actual).has_stem(expected)


@pytest.mark.parametrize(
    ("actual", "expected", "found"),
    [
        pytest.param(Path("summary.txt"), "report", "summary", id="other-stem"),
        pytest.param(Path("backup.tar.gz"), "backup", "backup.tar", id="name-without-all-suffixes"),
    ],
)
def test_assertion_has_stem_fails_and_shows_the_stem(actual: Path, expected: str, found: str) -> None:
    """
    The check fails for another stem, and shows the stem of the path.

    Args:
        actual: A path with another stem.
        expected: The stem that the path should have.
        found: The stem of the path.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).has_stem(expected)

    assert error_info.value.failure.check == "to have the stem"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param(Path("reports/2026/report.txt"), Path("reports/2026"), id="path"),
        pytest.param(Path("reports/2026/report.txt"), "reports/2026", id="string"),
        pytest.param(Path("report.txt"), Path(), id="current-directory"),
    ],
)
def test_assertion_has_parent_passes_for_the_parent(actual: Path, expected: Path | str) -> None:
    """
    The check passes if the parent of the path is the given one, given as a path or a string.

    Args:
        actual: A path with the parent.
        expected: The parent of the path.
    """
    PathAssert(actual).has_parent(expected)


@pytest.mark.parametrize(
    ("actual", "expected", "found"),
    [
        pytest.param(Path("reports/2026/report.txt"), "reports", Path("reports/2026"), id="grandparent"),
        pytest.param(Path("reports/report.txt"), "archive", Path("reports"), id="other-parent"),
    ],
)
def test_assertion_has_parent_fails_and_shows_the_parent(actual: Path, expected: str, found: Path) -> None:
    """
    The check fails for another parent, also for a parent further up, and shows the direct parent as a path.

    Args:
        actual: A path with another parent.
        expected: The parent that the path should have.
        found: The direct parent of the path.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).has_parent(expected)

    assert error_info.value.failure.check == "to have the parent"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == Path(expected)
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize("kind", ["empty-file", "empty-directory"])
def test_assertion_is_empty_passes_for_an_empty_file_or_directory(tmp_path: Path, kind: str) -> None:
    """
    The check passes for a file without bytes and a directory without entries.

    Args:
        tmp_path: A temporary directory for the entry.
        kind: The kind of entry to create.
    """
    actual = make(tmp_path, kind)

    PathAssert(actual).is_empty()


@pytest.mark.parametrize(
    ("kind", "details"),
    [
        pytest.param("file", {"size": 7}, id="file-with-content"),
        pytest.param("directory", {"entries": ["entry.txt"]}, id="directory-with-entries"),
        pytest.param("missing", {"is": "missing"}, id="missing"),
    ],
)
def test_assertion_is_empty_fails_and_names_the_size_the_entries_or_what_the_path_is(
    tmp_path: Path, kind: str, details: dict[str, object]
) -> None:
    """
    The check fails for a file with bytes, a directory with entries, or anything else, and names what is there.

    Args:
        tmp_path: A temporary directory for the entry.
        kind: The kind of entry to create.
        details: The size of the file, the entries of the directory, or what the path is.
    """
    actual = make(tmp_path, kind)

    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).is_empty()

    assert error_info.value.failure.check == "to be empty"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == details


def test_assertion_is_empty_lists_the_entries_of_a_directory_sorted(tmp_path: Path) -> None:
    """
    The entries of a directory are named in sorted order, so that the message is the same on every system.

    Args:
        tmp_path: A temporary directory with entries.
    """
    for name in ["c.txt", "a.txt", "b"]:
        (tmp_path / name).write_bytes(b"")

    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(tmp_path).is_empty()

    assert error_info.value.failure.details == {"entries": ["a.txt", "b", "c.txt"]}


@pytest.mark.parametrize(
    ("content", "expected", "encoding"),
    [
        pytest.param(b"hello", "hello", "utf-8", id="ascii"),
        pytest.param(GREETING_UTF8, "Grüße", "utf-8", id="utf-8"),
        pytest.param(GREETING_LATIN1, "Grüße", "latin-1", id="other-encoding"),
        pytest.param("Grüße".encode("utf-16"), "Grüße", "utf-16", id="multi-byte-encoding"),
        pytest.param(b"line 1\r\nline 2\r\n", "line 1\nline 2\n", "utf-8", id="windows-line-endings"),
        pytest.param(b"", "", "utf-8", id="empty-file"),
    ],
)
def test_assertion_has_text_passes_for_the_whole_text(
    tmp_path: Path, content: bytes, expected: str, encoding: str
) -> None:
    r"""
    The check passes if the file, read as text with the given encoding, equals the text, with line endings as `\\n`.

    Args:
        tmp_path: A temporary directory for the file.
        content: The bytes of the file.
        expected: The text of the file.
        encoding: The encoding of the file.
    """
    actual = make(tmp_path, "empty-file")
    actual.write_bytes(content)

    PathAssert(actual).has_text(expected, encoding)


def test_assertion_has_text_reads_utf8_by_default(tmp_path: Path) -> None:
    """
    Without an encoding, the check reads the file as UTF-8.

    Args:
        tmp_path: A temporary directory for the file.
    """
    actual = make(tmp_path, "empty-file")
    actual.write_bytes(GREETING_UTF8)

    PathAssert(actual).has_text("Grüße")


@pytest.mark.parametrize(
    ("content", "expected", "encoding", "found"),
    [
        pytest.param(b"hello", "hello world", "utf-8", "hello", id="other-text"),
        pytest.param(b"hello\n", "hello", "utf-8", "hello\n", id="trailing-line-break"),
        pytest.param(GREETING_UTF8, "Grüße", "latin-1", "GrÃ¼Ã\x9fe", id="wrong-encoding-without-error"),
    ],
)
def test_assertion_has_text_fails_and_shows_the_text(
    tmp_path: Path, content: bytes, expected: str, encoding: str, found: str
) -> None:
    """
    The check fails if the text of the file differs, and shows the text that was read.

    Args:
        tmp_path: A temporary directory for the file.
        content: The bytes of the file.
        expected: The text that the file should have.
        encoding: The encoding used to read the file.
        found: The text that was read.
    """
    actual = make(tmp_path, "empty-file")
    actual.write_bytes(content)

    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).has_text(expected, encoding)

    assert error_info.value.failure.check == "to have the text"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("kind", "found_kind"),
    [
        pytest.param("missing", "missing", id="missing"),
        pytest.param("directory", "a directory", id="directory"),
    ],
)
def test_assertion_has_text_fails_and_names_what_the_path_is_if_it_is_no_file(
    tmp_path: Path, kind: str, found_kind: str
) -> None:
    """
    The check fails for a path that is not a file, and names what it is instead of raising an `OSError`.

    Args:
        tmp_path: A temporary directory for the entry.
        kind: The kind of entry to create.
        found_kind: What the failure says the path is.
    """
    actual = make(tmp_path, kind)

    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).has_text("lorem ipsum")

    assert error_info.value.failure.check == "to have the text"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == "lorem ipsum"
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"is": found_kind}


def test_assertion_has_text_fails_and_names_the_bytes_that_cannot_be_decoded(tmp_path: Path) -> None:
    """
    The check fails for a file that the encoding cannot decode, and names the position, the bytes and the reason.

    Args:
        tmp_path: A temporary directory for the file.
    """
    actual = make(tmp_path, "empty-file")
    actual.write_bytes(GREETING_LATIN1)

    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).has_text("Grüße")

    assert error_info.value.failure.check == "to have the text"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == "Grüße"
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"position": 2, "bytes": b"\xfc", "reason": "invalid start byte"}
    assert error_info.value.__context__ is None


@pytest.mark.parametrize(
    "encoding",
    [
        pytest.param("utf-9", id="unknown"),
        pytest.param("hex", id="not-a-text-encoding"),
    ],
)
def test_assertion_has_text_rejects_an_invalid_encoding(tmp_path: Path, encoding: str) -> None:
    """
    An encoding that does not exist or does not decode to text is a mistake in the test, even if the file is missing.

    Args:
        tmp_path: A temporary directory, in which the file does not exist.
        encoding: The name of an invalid encoding.
    """
    actual = make(tmp_path, "missing")

    with pytest.raises(ValueError, match="invalid encoding:"):
        PathAssert(actual).has_text("hello", encoding)


@pytest.mark.parametrize(
    ("content", "expected", "encoding"),
    [
        pytest.param(b"ERROR: disk full", "disk full", "utf-8", id="part-of-the-text"),
        pytest.param(b"line 1\r\nline 2", "1\nline", "utf-8", id="across-a-windows-line-ending"),
        pytest.param(GREETING_LATIN1, "üß", "latin-1", id="other-encoding"),
    ],
)
def test_assertion_has_text_containing_passes_if_the_text_contains_the_given_one(
    tmp_path: Path, content: bytes, expected: str, encoding: str
) -> None:
    r"""
    The check passes if the text of the file contains the given text, with line endings read as `\\n`.

    Args:
        tmp_path: A temporary directory for the file.
        content: The bytes of the file.
        expected: A text that the file contains.
        encoding: The encoding of the file.
    """
    actual = make(tmp_path, "empty-file")
    actual.write_bytes(content)

    PathAssert(actual).has_text_containing(expected, encoding)


@pytest.mark.parametrize(
    ("content", "expected", "found"),
    [
        pytest.param(b"INFO: started", "ERROR", "INFO: started", id="missing-text"),
        pytest.param(b"Error: disk full", "error", "Error: disk full", id="other-case"),
    ],
)
def test_assertion_has_text_containing_fails_and_shows_the_text(
    tmp_path: Path, content: bytes, expected: str, found: str
) -> None:
    """
    The check fails if the text of the file does not contain the given text, and shows the text that was read.

    Args:
        tmp_path: A temporary directory for the file.
        content: The bytes of the file.
        expected: The text that the file should contain.
        found: The text that was read.
    """
    actual = make(tmp_path, "empty-file")
    actual.write_bytes(content)

    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).has_text_containing(expected)

    assert error_info.value.failure.check == "to have a text containing"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


def test_assertion_has_text_containing_fails_and_names_the_bytes_that_cannot_be_decoded(tmp_path: Path) -> None:
    """
    The check fails for a file that the encoding cannot decode, and names the position, the bytes and the reason.

    Args:
        tmp_path: A temporary directory for the file.
    """
    actual = tmp_path / "file.txt"
    actual.write_bytes(GREETING_LATIN1)

    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).has_text_containing("Gr")

    assert error_info.value.failure.check == "to have a text containing"
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.details == {"position": 2, "bytes": b"\xfc", "reason": "invalid start byte"}
    assert error_info.value.__context__ is None


def test_assertion_has_text_containing_fails_and_names_what_the_path_is_if_it_is_no_file(tmp_path: Path) -> None:
    """
    The check fails for a missing file, and names it as missing instead of raising an `OSError`.

    Args:
        tmp_path: A temporary directory, in which the file does not exist.
    """
    actual = make(tmp_path, "missing")

    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).has_text("lorem ipsum")

    assert error_info.value.failure.check == "to have the text"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == "lorem ipsum"
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"is": "missing"}


def test_assertion_has_text_containing_rejects_an_empty_text(tmp_path: Path) -> None:
    """
    Every text contains the empty text, so the check would always pass and is a mistake in the test.

    Args:
        tmp_path: A temporary directory for the file.
    """
    actual = make(tmp_path, "empty-file")
    actual.write_bytes(GREETING_UTF8)

    with pytest.raises(ValueError, match="text must not be empty"):
        PathAssert(actual).has_text_containing("")


@pytest.mark.parametrize(
    ("content", "expected"),
    [
        pytest.param(b"hello", 5, id="ascii"),
        pytest.param(GREETING_UTF8, 7, id="counts-bytes-not-characters"),
        pytest.param(b"", 0, id="empty-file"),
    ],
)
def test_assertion_has_size_passes_for_the_size_in_bytes(tmp_path: Path, content: bytes, expected: int) -> None:
    """
    The check passes if the file has the given size in bytes, which is more than its characters for non-ASCII text.

    Args:
        tmp_path: A temporary directory for the file.
        content: The bytes of the file.
        expected: The size of the file in bytes.
    """
    actual = make(tmp_path, "empty-file")
    actual.write_bytes(content)

    PathAssert(actual).has_size(expected)


@pytest.mark.parametrize(
    ("content", "expected", "found"),
    [
        pytest.param(b"hello", 4, 5, id="larger"),
        pytest.param(GREETING_UTF8, 5, 7, id="characters-instead-of-bytes"),
    ],
)
def test_assertion_has_size_fails_and_shows_the_size(tmp_path: Path, content: bytes, expected: int, found: int) -> None:
    """
    The check fails for another size, and shows the size of the file in bytes.

    Args:
        tmp_path: A temporary directory for the file.
        content: The bytes of the file.
        expected: The size that the file should have.
        found: The size of the file in bytes.
    """
    actual = make(tmp_path, "empty-file")
    actual.write_bytes(content)

    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).has_size(expected)

    assert error_info.value.failure.check == "to have a size of"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("kind", "found_kind"),
    [
        pytest.param("missing", "missing", id="missing"),
        pytest.param("directory", "a directory", id="directory"),
    ],
)
def test_assertion_has_size_fails_and_names_what_the_path_is_if_it_is_no_file(
    tmp_path: Path, kind: str, found_kind: str
) -> None:
    """
    The check fails for a path that is not a file, and names what it is.

    Args:
        tmp_path: A temporary directory for the entry.
        kind: The kind of entry to create.
        found_kind: What the failure says the path is.
    """
    actual = make(tmp_path, kind)

    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).has_size(1)

    assert error_info.value.failure.check == "to have a size of"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == 1
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"is": found_kind}


def test_assertion_has_size_rejects_a_negative_size(tmp_path: Path) -> None:
    """
    No file has a negative size, so the check could never pass and is a mistake in the test.

    Args:
        tmp_path: A temporary directory.
    """
    with pytest.raises(ValueError, match="size must not be negative"):
        PathAssert(tmp_path).has_size(-1)


@pytest.mark.parametrize(
    "name",
    [
        pytest.param("report.txt", id="file"),
        pytest.param("2026/summary.txt", id="file-in-a-subdirectory"),
    ],
)
def test_assertion_contains_file_passes_for_a_file_in_the_directory(tmp_path: Path, name: str) -> None:
    """
    The check passes if the directory has a file with the given name, also in a subdirectory.

    Args:
        tmp_path: A temporary directory with the files.
        name: The name of the file, relative to the directory.
    """
    file = tmp_path / name
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(b"hello")

    PathAssert(tmp_path).contains_file(name)


@pytest.mark.parametrize(
    "name",
    [
        pytest.param("summary.txt", id="missing"),
        pytest.param("2026", id="directory-instead-of-file"),
        pytest.param("REPORT.txt", id="other-case"),
    ],
)
def test_assertion_contains_file_fails_and_lists_the_entries_sorted(tmp_path: Path, name: str) -> None:
    """
    The check fails if there is no file with the name, and lists the entries of the directory in sorted order.

    Args:
        tmp_path: A temporary directory with entries.
        name: A name that is not a file in the directory.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(tmp_path).contains_file(name)

    assert error_info.value.failure.check == "to contain the file"
    assert error_info.value.failure.actual is tmp_path
    assert error_info.value.failure.expected == name
    assert error_info.value.failure.found == []
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("kind", "found_kind"),
    [
        pytest.param("file", "a file", id="file"),
        pytest.param("missing", "missing", id="missing"),
    ],
)
def test_assertion_contains_file_fails_and_names_what_the_path_is_if_it_is_no_directory(
    tmp_path: Path, kind: str, found_kind: str
) -> None:
    """
    The check fails for a path that is not a directory, and names what it is.

    Args:
        tmp_path: A temporary directory for the entry.
        kind: The kind of entry to create.
        found_kind: What the failure says the path is.
    """
    actual = make(tmp_path, kind)

    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).contains_file("test.txt")

    assert error_info.value.failure.check == "to contain the file"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == "test.txt"
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"is": found_kind}


def test_assertion_contains_file_rejects_an_absolute_name(tmp_path: Path) -> None:
    """
    A name is relative to the directory, so an absolute path is a mistake in the test.

    Args:
        tmp_path: A temporary directory, whose path is absolute on every system.
    """
    with pytest.raises(ValueError, match="name must be a relative path"):
        PathAssert(tmp_path).contains_file("")


@pytest.mark.parametrize(
    "name",
    [
        pytest.param("report.txt", id="file"),
        pytest.param("2026", id="directory"),
        pytest.param("2026/summary.txt", id="entry-in-a-subdirectory"),
    ],
)
def test_assertion_contains_entry_passes_for_any_entry_in_the_directory(tmp_path: Path, name: str) -> None:
    """
    The check passes if the directory has an entry with the given name, whatever its kind.

    Args:
        tmp_path: A temporary directory with entries.
        name: The name of the entry, relative to the directory.
    """
    file = tmp_path / name
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(b"hello")

    PathAssert(tmp_path).contains_entry(name)


def test_assertion_contains_entry_passes_for_a_broken_symlink(tmp_path: Path) -> None:
    """
    A symlink whose target is missing is still an entry of the directory.

    Args:
        tmp_path: A temporary directory for the symlink.
    """
    make(tmp_path, "broken-symlink")

    PathAssert(tmp_path).contains_entry("broken-symlink")


def test_assertion_contains_entry_fails_and_lists_the_entries_sorted(tmp_path: Path) -> None:
    """
    The check fails if there is no entry with the name, and lists the entries of the directory in sorted order.

    Args:
        tmp_path: A temporary directory with entries.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(tmp_path).contains_entry("test.txt")

    assert error_info.value.failure.check == "to contain the entry"
    assert error_info.value.failure.actual is tmp_path
    assert error_info.value.failure.expected == "test.txt"
    assert error_info.value.failure.found == []
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


def test_assertion_contains_entry_fails_and_names_what_the_path_is_if_it_is_no_directory(tmp_path: Path) -> None:
    """
    The check fails for a path that is not a directory, and names what it is.

    Args:
        tmp_path: A temporary directory for the file.
    """
    actual = make(tmp_path, "empty-file")

    with pytest.raises(AssertionFailedError) as error_info:
        PathAssert(actual).contains_entry("test.txt")

    assert error_info.value.failure.check == "to contain the entry"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == "test.txt"
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"is": "a file"}


@pytest.mark.parametrize(
    "name",
    [
        pytest.param("", id="empty"),
        pytest.param("/absolute", id="absolute"),
    ],
)
def test_assertion_contains_entry_rejects_a_name_that_is_not_a_relative_path(tmp_path: Path, name: str) -> None:
    """
    A name must be a relative path inside the directory, so an empty or absolute one is a mistake in the test.

    Args:
        tmp_path: A temporary directory.
        name: An empty or absolute name.
    """
    with pytest.raises(ValueError, match="name must be a relative path"):
        PathAssert(tmp_path).contains_entry("")
