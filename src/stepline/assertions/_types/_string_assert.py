"""Assertions for strings."""

import re
from collections.abc import Callable
from typing import Self
from urllib.parse import urlsplit

from stepline.assertions._object_assert import _class_of_expected_type, _conversion
from stepline.assertions._sized_assert import SizedAssert
from stepline.assertions._types._url_assert import UrlAssert


def _compile_pattern(pattern: str | re.Pattern[str]) -> re.Pattern[str]:
    """
    Compile a regular expression, or return a compiled one unchanged with its flags.

    Args:
        pattern: The regular expression, as text or as a compiled pattern.

    Returns:
        The compiled pattern.

    Raises:
        ValueError: If the pattern is not a valid regular expression.
    """
    try:
        return re.compile(pattern)
    except re.error as error:
        raise ValueError(f"invalid pattern: {error}") from error


def _first_mismatch(text: str, allowed: Callable[[str], bool]) -> dict[str, object]:
    """
    Return the position and the character of the first character that a condition does not allow.

    Args:
        text: The text to look at.
        allowed: The condition that every character must meet.

    Returns:
        The position and the character by label, or an empty dict if every character meets the condition.
    """
    for position, character in enumerate(text):
        if not allowed(character):
            return {"position": position, "character": character}
    return {}


class StringAssert(SizedAssert[str]):
    r"""
    Assertions for text: `str` values, for example names, messages, identifiers or rendered output.

    The string checks, grouped by what they look at:

    - Blankness: `is_blank`, `is_not_blank`
    - Content: `contains`, `does_not_contain`, `starts_with`, `does_not_start_with`, `ends_with`, `does_not_end_with`
    - Patterns: `matches`, `does_not_match`, `contains_pattern`, `does_not_contain_pattern`
    - Comparison: `is_equal_to_ignoring_case`, `is_equal_to_ignoring_whitespace`
    - Characters: `is_lower_case`, `is_upper_case`, `is_digits`, `is_alphanumeric`
    - Conversion: `as_url`, which returns a `UrlAssert` to check the parts of a URL

    The length checks of `SizedAssert`, such as `is_empty` or `has_length`, count characters, not bytes, and all
    generic checks of `ObjectAssert` are available as well.

    All checks compare case and whitespace exactly, except the two comparisons that ignore them. `matches` and
    `does_not_match` need the pattern to match the whole string, `contains_pattern` and `does_not_contain_pattern` any
    part of it. Patterns are given as text or compiled with `re.compile`, which keeps flags such as `re.IGNORECASE`.
    Invalid arguments, such as an empty prefix or an invalid pattern, raise a `ValueError`, as they are a mistake in
    the test and not a failed check.

    Every check returns the assertion itself, so checks can be chained. A failed check raises `AssertionFailedError`.

    Examples:
        ```python
        assert_that(user.name, description="user name").is_not_blank().has_length_less_than_or_equal_to(50)
        assert_that(order.number).matches(r"ORD-\d{6}")
        assert_that(response.text).contains("Welcome back").does_not_contain("Error")
        ```
    """

    def is_blank(self) -> Self:
        """
        Check that the string is empty or contains only whitespace.

        Whitespace is every character that `str.isspace` accepts, such as spaces, tabs, line breaks and non-breaking
        spaces. Unlike `is_empty`, a string of spaces passes.

        Examples:
            ```python
            assert_that(form.errors["comment"]).is_blank()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the string contains a character that is not whitespace.
        """
        __tracebackhide__ = True

        if self._actual.strip() != "":
            self._fail(check="to be blank")
        return self

    def is_not_blank(self) -> Self:
        """
        Check that the string contains at least one character that is not whitespace.

        Unlike `is_not_empty`, a string of spaces fails.

        Examples:
            ```python
            assert_that(user.name).is_not_blank()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the string is empty or contains only whitespace.
        """
        __tracebackhide__ = True

        if self._actual.strip() == "":
            self._fail(check="not to be blank", negated=True)
        return self

    def contains(self, expected: str) -> Self:
        """
        Check that the string contains the given text, using `in`.

        The text can appear anywhere, also as the whole string. Case counts. For a comparison of the whole string
        that ignores case, use `is_equal_to_ignoring_case`.

        Examples:
            ```python
            assert_that(response.text).contains("Welcome back")
            ```

        Args:
            expected: The text to look for.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the string does not contain the text.
            ValueError: If the text is empty, because every string contains it.
        """
        __tracebackhide__ = True

        if not expected:
            raise ValueError("text must not be empty")

        if expected not in self._actual:
            self._fail(check="to contain", expected=expected)
        return self

    def does_not_contain(self, expected: str) -> Self:
        """
        Check that the string does not contain the given text, using `in`.

        Case counts, so "error" does not find "Error".

        Examples:
            ```python
            assert_that(log_output).does_not_contain("Traceback")
            ```

        Args:
            expected: The text that must not appear.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the string contains the text.
            ValueError: If the text is empty, because every string contains it.
        """
        __tracebackhide__ = True

        if not expected:
            raise ValueError("text must not be empty")

        if expected in self._actual:
            self._fail(check="not to contain", expected=expected, negated=True)
        return self

    def starts_with(self, prefix: str) -> Self:
        """
        Check that the string starts with the given text.

        The failure message shows the start of the string, as many characters as the prefix has.

        Examples:
            ```python
            assert_that(redirect.location).starts_with("https://")
            ```

        Args:
            prefix: The text that the string must start with.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the string does not start with the text.
            ValueError: If the prefix is empty, because every string starts with it.
        """
        __tracebackhide__ = True

        if not prefix:
            raise ValueError("prefix must not be empty")

        if not self._actual.startswith(prefix):
            self._fail(check="to start with", expected=prefix, found=self._actual[0 : len(prefix)])
        return self

    def does_not_start_with(self, prefix: str) -> Self:
        """
        Check that the string does not start with the given text.

        Examples:
            ```python
            assert_that(api_key).does_not_start_with("test_")
            ```

        Args:
            prefix: The text that the string must not start with.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the string starts with the text.
            ValueError: If the prefix is empty, because every string starts with it.
        """
        __tracebackhide__ = True

        if not prefix:
            raise ValueError("prefix must not be empty")

        if self._actual.startswith(prefix):
            self._fail(check="not to start with", expected=prefix, negated=True)
        return self

    def ends_with(self, suffix: str) -> Self:
        """
        Check that the string ends with the given text.

        The failure message shows the end of the string, as many characters as the suffix has.

        Examples:
            ```python
            assert_that(export.filename).ends_with(".csv")
            ```

        Args:
            suffix: The text that the string must end with.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the string does not end with the text.
            ValueError: If the suffix is empty, because every string ends with it.
        """
        __tracebackhide__ = True

        if not suffix:
            raise ValueError("suffix must not be empty")

        if not self._actual.endswith(suffix):
            self._fail(check="to end with", expected=suffix, found=self._actual[-len(suffix) :])
        return self

    def does_not_end_with(self, suffix: str) -> Self:
        """
        Check that the string does not end with the given text.

        Examples:
            ```python
            assert_that(base_url).does_not_end_with("/")
            ```

        Args:
            suffix: The text that the string must not end with.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the string ends with the text.
            ValueError: If the suffix is empty, because every string ends with it.
        """
        __tracebackhide__ = True

        if not suffix:
            raise ValueError("suffix must not be empty")

        if self._actual.endswith(suffix):
            self._fail(check="not to end with", expected=suffix, negated=True)
        return self

    def matches(self, pattern: str | re.Pattern[str]) -> Self:
        r"""
        Check that a regular expression matches the whole string, as with `re.fullmatch`.

        A pattern that matches only a part of the string fails, so `\d+` does not match "order-17". To look for a
        match anywhere in the string, use `contains_pattern`. A compiled pattern keeps its flags, for example
        `re.IGNORECASE`.

        Examples:
            ```python
            assert_that(order.number).matches(r"ORD-\d{6}")
            assert_that(user.email).matches(re.compile(r"[a-z.]+@example\.com", re.IGNORECASE))
            ```

        Args:
            pattern: The regular expression that must match the whole string, as text or as a compiled pattern.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the pattern does not match the whole string.
            ValueError: If the pattern is not a valid regular expression.
        """
        __tracebackhide__ = True

        compiled = _compile_pattern(pattern)

        if not compiled.fullmatch(self._actual):
            self._fail(check="to match", expected=compiled.pattern)
        return self

    def does_not_match(self, pattern: str | re.Pattern[str]) -> Self:
        r"""
        Check that a regular expression does not match the whole string, as with `re.fullmatch`.

        A pattern that matches only a part of the string passes, so `\d+` does not match "order-17" and the check
        passes. To check that the pattern matches nowhere in the string, use `does_not_contain_pattern`. A compiled
        pattern keeps its flags, for example `re.IGNORECASE`.

        Examples:
            ```python
            assert_that(user.password).does_not_match(r"\d+")
            ```

        Args:
            pattern: The regular expression that must not match the whole string, as text or as a compiled pattern.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the pattern matches the whole string.
            ValueError: If the pattern is not a valid regular expression.
        """
        __tracebackhide__ = True

        compiled = _compile_pattern(pattern)

        if compiled.fullmatch(self._actual):
            self._fail(check="not to match", expected=compiled.pattern, negated=True)
        return self

    def contains_pattern(self, pattern: str | re.Pattern[str]) -> Self:
        r"""
        Check that a regular expression matches anywhere in the string, as with `re.search`.

        Unlike `matches`, a match of any part of the string passes. Start the pattern with `^` or end it with `$` to
        anchor it. A compiled pattern keeps its flags, for example `re.IGNORECASE`.

        Examples:
            ```python
            assert_that(log_output).contains_pattern(r"finished in \d+ ms")
            ```

        Args:
            pattern: The regular expression to look for, as text or as a compiled pattern.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the pattern matches no part of the string.
            ValueError: If the pattern is not a valid regular expression.
        """
        __tracebackhide__ = True

        compiled = _compile_pattern(pattern)

        if not compiled.search(self._actual):
            self._fail(check="to contain a match for", expected=compiled.pattern)
        return self

    def does_not_contain_pattern(self, pattern: str | re.Pattern[str]) -> Self:
        r"""
        Check that a regular expression matches nowhere in the string, as with `re.search`.

        Unlike `does_not_match`, a match of any part of the string fails. The failure message names the first match
        and its position, which helps when a long string is shortened in the message. A compiled pattern keeps its
        flags, for example `re.IGNORECASE`.

        Examples:
            ```python
            assert_that(log_output).does_not_contain_pattern(r"ERROR|Traceback")
            assert_that(response.text).does_not_contain_pattern(re.compile(r"password", re.IGNORECASE))
            ```

        Args:
            pattern: The regular expression that must match nowhere, as text or as a compiled pattern.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the pattern matches a part of the string.
            ValueError: If the pattern is not a valid regular expression.
        """
        __tracebackhide__ = True

        compiled = _compile_pattern(pattern)
        match = compiled.search(self._actual)

        if match is not None:
            self._fail(
                check="not to contain a match for",
                expected=compiled.pattern,
                negated=True,
                details={"match": match.group(), "position": match.start()},
            )
        return self

    def is_equal_to_ignoring_case(self, expected: str) -> Self:
        """
        Check that the string equals the given text when case is ignored.

        Both texts are compared with `str.casefold`, which also handles letters that change with the case, such as the
        German "ß", which equals "SS". Whitespace counts.

        Examples:
            ```python
            assert_that(response.headers["Content-Type"]).is_equal_to_ignoring_case("application/json")
            ```

        Args:
            expected: The text that the string must equal, in any case.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the texts differ in more than case.
        """
        __tracebackhide__ = True

        if self._actual.casefold() != expected.casefold():
            self._fail(check="to be equal, ignoring case, to", expected=expected)
        return self

    def is_equal_to_ignoring_whitespace(self, expected: str) -> Self:
        """
        Check that the string equals the given text when differences in whitespace are ignored.

        Whitespace at the start and the end is ignored, and every run of whitespace inside counts as a single space.
        A missing space between two words still fails, so "HelloWorld" does not equal "Hello World". Case counts.

        Examples:
            ```python
            assert_that(rendered_html_text).is_equal_to_ignoring_whitespace("Total: 42 items")
            ```

        Args:
            expected: The text that the string must equal, with any whitespace.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the texts differ in more than whitespace.
        """
        __tracebackhide__ = True

        if self._actual.split() != expected.split():
            self._fail(check="to be equal, ignoring whitespace, to", expected=expected)
        return self

    def is_lower_case(self) -> Self:
        """
        Check that the string has no upper-case letters.

        Characters without case, such as digits, spaces and punctuation, are allowed, so "order 42" passes, and so
        does an empty string. The failure message names the position and the first upper-case letter.

        Examples:
            ```python
            assert_that(user.username).is_lower_case()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the string has an upper-case letter.
        """
        __tracebackhide__ = True

        details = _first_mismatch(self._actual, lambda char: char == char.lower())

        if details:
            self._fail(check="to be lower case", details=details)
        return self

    def is_upper_case(self) -> Self:
        """
        Check that the string has no lower-case letters.

        Characters without case, such as digits, spaces and punctuation, are allowed, so "ORDER 42" passes, and so
        does an empty string. The "ß" has no upper-case form of its own and fails. The failure message names the
        position and the first lower-case letter.

        Examples:
            ```python
            assert_that(country.code).is_upper_case()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the string has a lower-case letter.
        """
        __tracebackhide__ = True

        details = _first_mismatch(self._actual, lambda char: char == char.upper())

        if details:
            self._fail(check="to be upper case", details=details)
        return self

    def is_digits(self) -> Self:
        """
        Check that the string consists of the digits 0 to 9 only.

        Other digits, such as "²" or Arabic-Indic digits, fail, even though `str.isdigit` accepts them. Signs, decimal
        points and spaces fail, too, so use `matches` for numbers in other formats. An empty string fails. The
        failure message names the position and the first other character.

        Examples:
            ```python
            assert_that(customer.postal_code).is_digits().has_length(5)
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the string is empty or contains a character other than 0 to 9.
        """
        __tracebackhide__ = True

        details = _first_mismatch(self._actual, lambda char: char.isascii() and char.isdigit())

        if not self._actual or details:
            self._fail(check="to contain only digits", details=details)
        return self

    def is_alphanumeric(self) -> Self:
        """
        Check that the string consists of letters and the digits 0 to 9 only.

        Letters of any language count, so "Müller" passes. Digits count only from 0 to 9, as for `is_digits`.
        Underscores, spaces and punctuation fail. An empty string fails. The failure message names the position and
        the first other character.

        Examples:
            ```python
            assert_that(voucher.code).is_alphanumeric().is_upper_case()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the string is empty or contains a character that is neither a letter nor a digit.
        """
        __tracebackhide__ = True

        details = _first_mismatch(self._actual, lambda char: char.isalpha() or (char.isascii() and char.isdigit()))

        if not self._actual or details:
            self._fail(check="to contain only letters and digits", details=details)
        return self

    @_conversion(_class_of_expected_type)
    def as_url(self) -> UrlAssert:
        """
        Check that the string is a URL, and return the URL assertions to check its parts.

        The string is parsed with `urllib.parse.urlsplit`, and no request is sent. Absolute URLs such as
        `https://example.com/search` and relative ones such as `/search?q=1` are both URLs. The conversion fails for an
        empty string, a string with whitespace, which a URL must encode as "%20", and a string that `urllib` rejects,
        such as an unclosed IPv6 address or a port that is not a number from 0 to 65535. The failure message names the
        reason.

        The returned `UrlAssert` checks the same string and keeps the description, so its failure messages show the
        URL as it was given. The string checks cannot be chained after the conversion.

        Examples:
            ```python
            assert_that("https://google.com:443/search?q=1#top").as_url().has_scheme("https").has_port(443)
            assert_that(response.headers["Location"], description="redirect").as_url().has_path("/login")
            ```

        Returns:
            The URL assertions for the string.

        Raises:
            AssertionFailedError: If the string is not a URL.
        """
        __tracebackhide__ = True

        reason = None

        if not self._actual:
            reason = "the string is empty"
        elif any(char.isspace() for char in self._actual):
            reason = "the string contains whitespace"
        else:
            try:
                _ = urlsplit(self._actual).port
            except ValueError as error:
                reason = str(error)

        if reason is not None:
            self._fail(check="to be a URL", details={"reason": reason})
        return UrlAssert(self._actual, description=self._description)
