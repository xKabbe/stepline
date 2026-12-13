"""Assertions for paths."""

from pathlib import Path
from typing import Self

from stepline.assertions._helpers import check_encoding, decode_error_details
from stepline.assertions._object_assert import ObjectAssert


def _kind(path: Path) -> str:
    """
    Describe what a path is, for failure messages, such as "a file", "a broken symlink" or "missing".

    Symlinks are named as such, with what they point to, because the other checks follow them.

    Args:
        path: The path to describe.

    Returns:
        A short description that completes the sentence "the path is …".
    """
    if path.is_symlink():
        if path.is_file():
            return "a symlink to a file"
        if path.is_dir():
            return "a symlink to a directory"
        return "a broken symlink"
    if path.is_file():
        return "a file"
    if path.is_dir():
        return "a directory"
    if not path.exists():
        return "missing"
    return "another kind of entry"


def _check_suffix(suffix: str) -> None:
    """
    Reject a suffix that does not start with a dot, as it is almost always a typo.

    Args:
        suffix: The suffix to check, such as ".txt".

    Raises:
        ValueError: If the suffix does not start with a dot or is a dot alone.
    """
    if not suffix.startswith(".") or suffix == ".":
        raise ValueError("suffix must start with a dot")


def _entries(path: Path) -> list[str]:
    """
    Return the names of the entries of a directory, sorted, so that a failure message is the same on every system.

    Args:
        path: The directory to list.

    Returns:
        The names of its direct entries, in sorted order.
    """
    return sorted(entry.name for entry in path.iterdir())


class PathAssert(ObjectAssert[Path]):
    """
    Assertions for paths: the path itself and the file or directory it points to.

    `assert_that` returns this class for `Path` values. A path given as a `str` is a string and gets a `StringAssert`,
    so wrap it in `Path(...)` to use these checks.

    The path checks, grouped by what they look at:

    - Existence: `exists`, `does_not_exist`
    - Kind: `is_file`, `is_directory`, `is_symlink`
    - Path form: `is_absolute`, `is_relative`
    - Name parts: `has_name`, `has_suffix`, `has_suffixes`, `has_stem`, `has_parent`
    - Content: `is_empty`, `has_text`, `has_text_containing`, `has_size`
    - Directories: `contains_file`, `contains_entry`

    The path form and name parts only look at the path and work without the file system, also for paths that do not
    exist. All other checks read the file system. `is_file` and `is_directory` follow symbolic links, `is_symlink`
    does not. A check on the content of a path that is missing or of another kind fails and names what the path is,
    instead of raising an `OSError`.

    All generic checks of `ObjectAssert` are available as well. Every check returns the assertion itself, so checks
    can be chained. A failed check raises `AssertionFailedError`.

    Examples:
        ```python
        assert_that(tmp_path / "report.csv", description="report").is_file().has_suffix(".csv")
        assert_that(output_dir).is_directory().contains_file("summary.json")
        assert_that(log_file).has_text_containing("finished without errors")
        ```
    """

    def _read_text(self, check: str, expected: str, encoding: str) -> str:
        r"""
        Return the text of the checked file, or fail the check if it is no file or cannot be decoded.

        Args:
            check: The description of the check, for the failure message.
            expected: The text that the check looks for, for the failure message.
            encoding: The encoding of the file.

        Returns:
            The text of the file, with line endings read as `\n`.

        Raises:
            AssertionFailedError: If the path is not a file, or the file cannot be decoded.
            ValueError: If the encoding is unknown or not a text encoding.
        """
        __tracebackhide__ = True

        check_encoding(encoding)

        if not self._actual.is_file():
            self._fail(check=check, expected=expected, details={"is": _kind(self._actual)})

        try:
            return self._actual.read_text(encoding=encoding)
        except UnicodeDecodeError as error:
            details = decode_error_details(error)

        self._fail(check=check, expected=expected, details=details)

    def _entry_in_directory(self, check: str, name: str) -> Path:
        """
        Return the path of an entry in the checked directory, after checking the name and that the path is a directory.

        Args:
            check: The description of the check, for the failure message.
            name: The name of the entry, relative to the directory.

        Returns:
            The path of the entry, which may not exist.

        Raises:
            AssertionFailedError: If the checked path is not a directory.
            ValueError: If the name is empty or absolute.
        """
        __tracebackhide__ = True

        if not name or Path(name).is_absolute():
            raise ValueError("name must be a relative path")

        if not self._actual.is_dir():
            self._fail(check=check, expected=name, details={"is": _kind(self._actual)})

        return self._actual / name

    def exists(self) -> Self:
        """
        Check that the path exists on the file system, as a file, a directory or any other entry.

        Reads the file system. A symbolic link whose target is missing does not exist, as for `Path.exists`.

        Examples:
            ```python
            assert_that(output_dir / "report.pdf").exists()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the path does not exist.
        """
        __tracebackhide__ = True

        if not self._actual.exists():
            self._fail(check="to exist")
        return self

    def does_not_exist(self) -> Self:
        """
        Check that the path does not exist on the file system.

        Reads the file system. A symbolic link whose target is missing counts as not existing, as for `Path.exists`. The
        failure message names what the path is.

        Examples:
            ```python
            assert_that(cache_dir / "session.lock").does_not_exist()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the path exists.
        """
        __tracebackhide__ = True

        if self._actual.exists():
            self._fail(check="not to exist", negated=True, details={"is": _kind(self._actual)})
        return self

    def is_file(self) -> Self:
        """
        Check that the path is a regular file, also through a symbolic link.

        Reads the file system. The failure message names what the path is instead, such as "a directory" or "missing".

        Examples:
            ```python
            assert_that(tmp_path / "export.csv").is_file()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the path is not a file.
        """
        __tracebackhide__ = True

        if not self._actual.is_file():
            self._fail(check="to be a file", details={"is": _kind(self._actual)})
        return self

    def is_directory(self) -> Self:
        """
        Check that the path is a directory, also through a symbolic link.

        Reads the file system. The failure message names what the path is instead, such as "a file" or "missing".

        Examples:
            ```python
            assert_that(build_dir / "dist").is_directory()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the path is not a directory.
        """
        __tracebackhide__ = True

        if not self._actual.is_dir():
            self._fail(check="to be a directory", details={"is": _kind(self._actual)})
        return self

    def is_symlink(self) -> Self:
        """
        Check that the path is a symbolic link, whether its target exists or not.

        Reads the file system, but does not follow the link. The failure message names what the path is instead.

        Examples:
            ```python
            assert_that(release_dir / "current").is_symlink()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the path is not a symbolic link.
        """
        __tracebackhide__ = True

        if not self._actual.is_symlink():
            self._fail(check="to be a symlink", details={"is": _kind(self._actual)})
        return self

    def is_absolute(self) -> Self:
        """
        Check that the path is absolute, as `Path.is_absolute` decides.

        Does not read the file system. On Windows, a path needs a drive to be absolute, so `Path("/reports")` is not
        absolute there.

        Examples:
            ```python
            assert_that(settings.upload_dir).is_absolute()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the path is relative.
        """
        __tracebackhide__ = True

        if not self._actual.is_absolute():
            self._fail(check="to be absolute")
        return self

    def is_relative(self) -> Self:
        """
        Check that the path is relative, the opposite of `is_absolute`.

        Does not read the file system.

        Examples:
            ```python
            assert_that(manifest.entry_point).is_relative()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the path is absolute.
        """
        __tracebackhide__ = True

        if self._actual.is_absolute():
            self._fail(check="to be relative")
        return self

    def has_name(self, expected: str) -> Self:
        """
        Check that the last part of the path, with its suffixes, is the given name.

        Does not read the file system. The name is compared exactly, including case.

        Examples:
            ```python
            assert_that(export.path).has_name("report-2026.csv")
            ```

        Args:
            expected: The name that the path must have, such as "report.txt".

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the path has another name.
        """
        __tracebackhide__ = True

        if self._actual.name != expected:
            self._fail(check="to have the name", expected=expected, found=self._actual.name)
        return self

    def has_suffix(self, expected: str) -> Self:
        """
        Check that the last suffix of the name is the given one, with its dot.

        Does not read the file system. Only the last suffix counts, so `backup.tar.gz` has the suffix ".gz". Use
        `has_suffixes` for several suffixes. The suffix is compared exactly, including case.

        Examples:
            ```python
            assert_that(export.path).has_suffix(".csv")
            ```

        Args:
            expected: The last suffix that the name must have, such as ".txt".

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the name has another last suffix or none.
            ValueError: If the suffix does not start with a dot, which is almost always a typo.
        """
        __tracebackhide__ = True

        _check_suffix(expected)

        if self._actual.suffix != expected:
            self._fail(check="to have the suffix", expected=expected, found=self._actual.suffix)
        return self

    def has_suffixes(self, *expected: str) -> Self:
        """
        Check that the suffixes of the name end with the given ones, in order.

        Does not read the file system. Dots earlier in the name do not matter, so `report-1.2.tar.gz` has the suffixes
        ".tar" and ".gz". The failure message shows all suffixes of the name.

        Examples:
            ```python
            assert_that(backup.path).has_suffixes(".tar", ".gz")
            ```

        Args:
            expected: The suffixes that the name must end with, each with its dot.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the name does not end with the suffixes.
            ValueError: If no suffixes are given, or if one does not start with a dot.
        """
        __tracebackhide__ = True

        if not expected:
            raise ValueError("at least one suffix must be given")

        for suffix in expected:
            _check_suffix(suffix)

        suffixes = list(expected)

        if self._actual.suffixes[-len(expected) :] != suffixes:
            self._fail(check="to have the suffixes", expected=suffixes, found=self._actual.suffixes)
        return self

    def has_stem(self, expected: str) -> Self:
        """
        Check that the name without its last suffix is the given stem, as `Path.stem` gives it.

        Does not read the file system. Only the last suffix is removed, so the stem of `backup.tar.gz` is "backup.tar".

        Examples:
            ```python
            assert_that(export.path).has_stem("report-2026")
            ```

        Args:
            expected: The stem that the path must have.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the path has another stem.
        """
        __tracebackhide__ = True

        if self._actual.stem != expected:
            self._fail(check="to have the stem", expected=expected, found=self._actual.stem)
        return self

    def has_parent(self, expected: Path | str) -> Self:
        """
        Check that the direct parent of the path is the given one.

        Does not read the file system, and the paths are compared as they are, without resolving them. Only the direct
        parent counts, not directories further up.

        Examples:
            ```python
            assert_that(export.path).has_parent(tmp_path / "exports")
            ```

        Args:
            expected: The parent that the path must have, as a path or a string.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the path has another parent.
        """
        __tracebackhide__ = True

        parent = Path(expected)

        if self._actual.parent != parent:
            self._fail(check="to have the parent", expected=parent, found=self._actual.parent)
        return self

    def is_empty(self) -> Self:
        """
        Check that the path is an empty file or an empty directory.

        Reads the file system. A file is empty if it has no bytes, a directory if it has no entries. The failure message
        names the size of the file, the entries of the directory in sorted order, or what the path is instead.

        Examples:
            ```python
            assert_that(tmp_path / "errors.log").is_empty()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the file has bytes, the directory has entries, or the path is neither.
        """
        __tracebackhide__ = True

        details = {}

        if self._actual.is_file():
            size = self._actual.stat().st_size

            if size != 0:
                details["size"] = size
        elif self._actual.is_dir():
            items = _entries(self._actual)

            if items:
                details["entries"] = items
        else:
            details["is"] = _kind(self._actual)

        if details:
            self._fail(check="to be empty", details=details)
        return self

    def has_text(self, expected: str, encoding: str = "utf-8") -> Self:
        r"""
        Check that the file, read as text with the given encoding, equals the given text.

        Reads the file system. Line endings are read as `\n` on every system, as `Path.read_text` does. A trailing line
        break is part of the text. If the file cannot be decoded, the failure message names the position, the bytes and
        the reason.

        Examples:
            ```python
            assert_that(tmp_path / "greeting.txt").has_text("Hello, Ada!\n")
            ```

        Args:
            expected: The text that the file must have.
            encoding: The name of the encoding, as for `bytes.decode`, e.g. "utf-8" or "latin-1".

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the path is not a file, the file cannot be decoded, or its text differs.
            ValueError: If the encoding is unknown or not a text encoding.
        """
        __tracebackhide__ = True

        check = "to have the text"
        found = self._read_text(check, expected, encoding)

        if found != expected:
            self._fail(check=check, expected=expected, found=found)
        return self

    def has_text_containing(self, expected: str, encoding: str = "utf-8") -> Self:
        r"""
        Check that the file, read as text with the given encoding, contains the given text.

        Reads the file system. Line endings are read as `\n` on every system, as `Path.read_text` does. The text is
        compared exactly, including case.

        Examples:
            ```python
            assert_that(log_file).has_text_containing("finished without errors")
            ```

        Args:
            expected: The text that the file must contain.
            encoding: The name of the encoding, as for `bytes.decode`, e.g. "utf-8" or "latin-1".

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the path is not a file, the file cannot be decoded or it does not contain the text.
            ValueError: If the text is empty, or the encoding is unknown or not a text encoding.
        """
        __tracebackhide__ = True

        if not expected:
            raise ValueError("text must not be empty")

        check = "to have a text containing"
        found = self._read_text(check, expected, encoding)

        if expected not in found:
            self._fail(check=check, expected=expected, found=found)
        return self

    def has_size(self, expected: int) -> Self:
        """
        Check that the file has the given size in bytes.

        Reads the file system. The size counts bytes, not characters, so a text with non-ASCII characters is larger than
        its number of characters.

        Examples:
            ```python
            assert_that(thumbnail.path).has_size(4096)
            ```

        Args:
            expected: The size in bytes that the file must have.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the path is not a file, or the file has another size.
            ValueError: If the size is negative.
        """
        __tracebackhide__ = True

        check = "to have a size of"

        if expected < 0:
            raise ValueError("size must not be negative")

        if not self._actual.is_file():
            self._fail(check=check, expected=expected, details={"is": _kind(self._actual)})

        found = self._actual.stat().st_size

        if found != expected:
            self._fail(check=check, expected=expected, found=found)
        return self

    def contains_file(self, name: str) -> Self:
        """
        Check that the directory has a file with the given name, also in a subdirectory.

        Reads the file system. The name is relative to the directory and may contain subdirectories, such as
        "2026/summary.txt". A directory with the name does not count. The failure message lists the entries of the
        directory in sorted order.

        Examples:
            ```python
            assert_that(output_dir).contains_file("summary.json")
            ```

        Args:
            name: The name of the file, relative to the directory.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the path is not a directory, or the file is missing.
            ValueError: If the name is empty or absolute.
        """
        __tracebackhide__ = True

        check = "to contain the file"
        entry = self._entry_in_directory(check, name)

        if not entry.is_file():
            self._fail(check=check, expected=name, found=_entries(self._actual))
        return self

    def contains_entry(self, name: str) -> Self:
        """
        Check that the directory has an entry with the given name, whatever its kind.

        Reads the file system. Files, directories and symbolic links count, also a link whose target is missing. The
        name is relative to the directory and may contain subdirectories. The failure message lists the entries of the
        directory in sorted order.

        Examples:
            ```python
            assert_that(project_dir).contains_entry("node_modules")
            ```

        Args:
            name: The name of the entry, relative to the directory.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the path is not a directory, or the entry is missing.
            ValueError: If the name is empty or absolute.
        """
        __tracebackhide__ = True

        check = "to contain the entry"
        entry = self._entry_in_directory(check, name)

        if not (entry.exists() or entry.is_symlink()):
            self._fail(check=check, expected=name, found=_entries(self._actual))
        return self
