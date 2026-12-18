"""Assertions for URLs."""

from collections.abc import Mapping, Sequence
from typing import Self
from urllib.parse import parse_qs, urlsplit

from stepline.assertions._object_assert import ObjectAssert


def _single_or_list(values: list[str]) -> str | list[str]:
    """
    Return a single value on its own and several values as a list, to show them in failure messages.

    Args:
        values: The values of a query parameter.

    Returns:
        The only value, or the list of all values.
    """
    return values[0] if len(values) == 1 else values


class UrlAssert(ObjectAssert[str]):
    """
    Assertions for the structure of a URL, reached from a string with `StringAssert.as_url()`.

    `assert_that` returns a `StringAssert` for every string, also for URLs. `as_url()` checks that the string is a URL
    and returns this class, which looks at the parts of the URL. The URL is parsed with `urllib.parse.urlsplit`, and no
    request is sent: whether a URL is reachable is not checked.

    The URL checks, grouped by what they look at:

    - Kind: `is_absolute`, `is_relative`
    - Parts: `has_scheme`, `has_host`, `has_port`, `has_path`, `has_fragment`, `has_no_fragment`
    - Query: `has_query_parameter`, `has_no_query_parameter`, `has_query`, `has_no_query`
    - Security: `has_no_credentials`

    Scheme and host are compared in any case, as `HTTPS://Example.COM` is the same as `https://example.com`. Path and
    fragment are compared exactly as written, also encoded. Query parameters are decoded first, so `q=a+b` and
    `q=a%20b` both have the value "a b". Without a port in the URL, `has_port` uses the default port of http, https,
    ws, wss and ftp.

    Failure messages show the URL as the original string and keep the description given to `assert_that`. All generic
    checks of `ObjectAssert` are available as well and compare the string. Every check returns the assertion itself, so
    checks can be chained. A failed check raises `AssertionFailedError`.

    Examples:
        ```python
        assert_that(response.headers["Location"], description="redirect").as_url().is_relative().has_path("/login")
        assert_that(link.href).as_url().has_scheme("https").has_host("shop.example.com")
        assert_that(webhook.url).as_url().has_no_credentials()
        ```
    """

    def __init__(self, actual: str, *, description: str | None = None) -> None:
        super().__init__(actual, description=description)
        self._parts = urlsplit(actual)

    def is_absolute(self) -> Self:
        """
        Check that the URL has a scheme, such as `https:` or `mailto:`.

        A URL with a scheme is absolute, also without a host. A scheme-relative URL such as `//cdn.example.com/app.js`
        has a host but no scheme, so it is not absolute.

        Examples:
            ```python
            assert_that(invite.link).as_url().is_absolute()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the URL has no scheme.
        """
        __tracebackhide__ = True

        if not self._parts.scheme:
            self._fail(check="to be absolute")
        return self

    def is_relative(self) -> Self:
        """
        Check that the URL has no scheme, as a path like `/search?q=1` or a scheme-relative URL.

        The failure message names the scheme that the URL has.

        Examples:
            ```python
            assert_that(response.headers["Location"]).as_url().is_relative()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the URL has a scheme.
        """
        __tracebackhide__ = True

        if self._parts.scheme:
            self._fail(check="to be relative", details={"scheme": self._parts.scheme})
        return self

    def has_scheme(self, expected: str) -> Self:
        """
        Check that the URL has the given scheme, in any case.

        The scheme is given without the separator, so "https" and not "https://".

        Examples:
            ```python
            assert_that(link.href).as_url().has_scheme("https")
            ```

        Args:
            expected: The scheme that the URL must have, e.g. "https" or "mailto".

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the URL has another scheme or none.
            ValueError: If the scheme is empty or contains ":" or "/".
        """
        __tracebackhide__ = True

        if not expected:
            raise ValueError("scheme must not be empty")

        if ":" in expected or "/" in expected:
            raise ValueError("scheme must be given without '://'")

        if self._parts.scheme != expected.casefold():
            self._fail(check="to have the scheme", expected=expected, found=self._parts.scheme)
        return self

    def has_host(self, expected: str) -> Self:
        """
        Check that the URL has the given host, in any case.

        The host is the name or address without user, password and port, so `https://ada@example.com:8443` has the
        host "example.com". A subdomain is another host. An IPv6 address can be given with or without its brackets.

        Examples:
            ```python
            assert_that(link.href).as_url().has_host("shop.example.com")
            ```

        Args:
            expected: The host that the URL must have.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the URL has another host or none.
            ValueError: If the host is empty.
        """
        __tracebackhide__ = True

        if not expected:
            raise ValueError("host must not be empty")

        if self._parts.hostname != expected.strip("[]").lower():
            self._fail(check="to have the host", expected=expected, found=self._parts.hostname)
        return self

    def has_port(self, expected: int) -> Self:
        """
        Check that the URL uses the given port.

        Without a port in the URL, the default port of the scheme counts: 80 for http and ws, 443 for https and wss,
        21 for ftp. So `https://example.com` passes for 443. For other schemes without a port, the check fails.

        Examples:
            ```python
            assert_that(service.url).as_url().has_port(8443)
            ```

        Args:
            expected: The port that the URL must use, from 0 to 65535.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the URL uses another port, or has no port and no known default port.
            ValueError: If the port is outside 0 to 65535.
        """
        __tracebackhide__ = True

        if not 0 <= expected <= 65535:
            raise ValueError("port must be from 0 to 65535")

        port = self._parts.port
        if port is None:
            match self._parts.scheme:
                case "http" | "ws":
                    port = 80
                case "https" | "wss":
                    port = 443
                case "ftp":
                    port = 21
                case _:
                    port = None

        if port != expected:
            self._fail(check="to have the port", expected=expected, found=port)
        return self

    def has_path(self, expected: str) -> Self:
        """
        Check that the URL has the given path, exactly as written in the URL.

        The path comes without query and fragment, and stays encoded, so a space is "%20". A trailing slash counts, and
        `https://example.com` has an empty path, not "/".

        Examples:
            ```python
            assert_that(response.headers["Location"]).as_url().has_path("/orders/42")
            ```

        Args:
            expected: The path that the URL must have.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the URL has another path.
        """
        __tracebackhide__ = True

        if self._parts.path != expected:
            self._fail(check="to have the path", expected=expected, found=self._parts.path)
        return self

    def has_query_parameter(self, name: str, value: str | None = None) -> Self:
        """
        Check that the query has the given parameter, and optionally the given value.

        Names and values are decoded, so `q=a+b` has the value "a b". A parameter that appears several times passes if
        any of its values equals the given one. Without a value, only the name is checked, and `?debug=` has the
        parameter "debug".

        Examples:
            ```python
            assert_that(link.href).as_url().has_query_parameter("utm_source")
            assert_that(link.href).as_url().has_query_parameter("page", "2")
            ```

        Args:
            name: The name of the parameter.
            value: A value that the parameter must have, or `None` to check only the name.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the parameter is missing, or none of its values equals the given one.
            ValueError: If the name is empty.
        """
        __tracebackhide__ = True

        check = "to have the query parameter"

        if not name:
            raise ValueError("name must not be empty")

        parameters = self._query_parameters()

        if value is None:
            if name not in parameters:
                self._fail(check=check, expected=name, found=list(parameters))
            return self

        if name not in parameters:
            self._fail(check=check, expected={name: value}, details={"missing": [name]})

        if value not in parameters[name]:
            self._fail(
                check=check,
                expected={name: value},
                found={name: _single_or_list(parameters[name])},
            )
        return self

    def has_no_query_parameter(self, name: str) -> Self:
        """
        Check that the query does not have the given parameter, with any value.

        Examples:
            ```python
            assert_that(share.link).as_url().has_no_query_parameter("session_id")
            ```

        Args:
            name: The name of the parameter that must not appear.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the parameter appears, also with an empty value.
            ValueError: If the name is empty.
        """
        __tracebackhide__ = True

        if not name:
            raise ValueError("name must not be empty")

        parameters = self._query_parameters()

        if name in parameters:
            self._fail(
                check="not to have the query parameter",
                expected=name,
                found={name: _single_or_list(parameters[name])},
                negated=True,
            )
        return self

    def has_query(self, expected: Mapping[str, str | Sequence[str]]) -> Self:
        """
        Check that the query has exactly the given parameters and values, in any order.

        Names and values are decoded before the comparison. A parameter that appears several times is given with a
        sequence of its values, in the order of the URL, for example `{"tag": ["a", "b"]}` for `?tag=a&tag=b`.

        Examples:
            ```python
            assert_that(link.href).as_url().has_query({"q": "shoes", "page": "2"})
            ```

        Args:
            expected: The parameters by name, each with its value or a sequence of its values.

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If a parameter is missing or extra, or has other values.
            ValueError: If no parameters are given. Use `has_no_query` for a URL without a query.
        """
        __tracebackhide__ = True

        if not expected:
            raise ValueError("at least one parameter must be given")

        parameters = self._query_parameters()
        wanted = {name: [values] if isinstance(values, str) else list(values) for name, values in expected.items()}

        if parameters != wanted:
            self._fail(
                check="to have the query",
                expected=dict(expected),
                found={name: _single_or_list(values) for name, values in parameters.items()},
            )
        return self

    def has_no_query(self) -> Self:
        """
        Check that the URL has no query.

        A question mark with nothing after it counts as no query.

        Examples:
            ```python
            assert_that(canonical.url).as_url().has_no_query()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the URL has a query.
        """
        __tracebackhide__ = True

        if self._parts.query:
            self._fail(check="not to have a query", found=self._parts.query, negated=True)
        return self

    def has_fragment(self, expected: str) -> Self:
        """
        Check that the URL has the given fragment, the part after the "#".

        The fragment is compared exactly as written, and case counts.

        Examples:
            ```python
            assert_that(docs.link).as_url().has_fragment("install")
            ```

        Args:
            expected: The fragment that the URL must have, without the "#".

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the URL has another fragment or none.
            ValueError: If the fragment is empty or starts with "#".
        """
        __tracebackhide__ = True

        if not expected:
            raise ValueError("fragment must not be empty")

        if expected.startswith("#"):
            raise ValueError("fragment must be given without '#'")

        if self._parts.fragment != expected:
            self._fail(check="to have the fragment", expected=expected, found=self._parts.fragment)
        return self

    def has_no_fragment(self) -> Self:
        """
        Check that the URL has no fragment.

        A "#" with nothing after it counts as no fragment.

        Examples:
            ```python
            assert_that(api.endpoint).as_url().has_no_fragment()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the URL has a fragment.
        """
        __tracebackhide__ = True

        if self._parts.fragment:
            self._fail(check="not to have a fragment", found=self._parts.fragment, negated=True)
        return self

    def has_no_credentials(self) -> Self:
        """
        Check that the URL contains no user name and no password, as in `https://ada:secret@example.com`.

        Only the part before the host counts, so an "@" in the path or a parameter named "password" passes. The failure
        message names the user but never the password. The URL itself still appears in the message as it was given.

        Examples:
            ```python
            assert_that(config.webhook_url).as_url().has_no_credentials()
            ```

        Returns:
            This assertion, so that further checks can be chained.

        Raises:
            AssertionFailedError: If the URL contains a user name, a password or both.
        """
        __tracebackhide__ = True

        details = {}

        if self._parts.username:
            details["username"] = self._parts.username

        if self._parts.password is not None:
            details["password"] = "<hidden>"

        if details:
            self._fail(check="not to contain credentials", negated=True, details=details)
        return self

    def _query_parameters(self) -> dict[str, list[str]]:
        """
        Return the decoded parameters of the query, each with all its values in the order of the URL.

        Returns:
            The values by parameter name, with empty values kept.
        """
        return parse_qs(self._parts.query, keep_blank_values=True)
