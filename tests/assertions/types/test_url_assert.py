"""Tests for the assertions for URLs."""

import pytest

from stepline._core.failure import NotSet
from stepline.assertions import ObjectAssert, UrlAssert
from stepline.errors import AssertionFailedError


def test_assert_class_is_an_object_assert() -> None:
    """The assertion is an `ObjectAssert`, so all generic checks work on the URL string."""
    assert issubclass(UrlAssert, ObjectAssert)


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param("https://example.com/search", id="web-url"),
        pytest.param("mailto:ada@example.com", id="without-host"),
        pytest.param("urn:isbn:0451450523", id="urn"),
    ],
)
def test_assertion_is_absolute_passes_with_a_scheme(actual: str) -> None:
    """
    The check passes for every URL with a scheme, also without a host.

    Args:
        actual: A URL with a scheme.
    """
    UrlAssert(actual).is_absolute()


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param("/search?q=1", id="path"),
        pytest.param("//cdn.example.com/app.js", id="scheme-relative"),
        pytest.param("page.html", id="file-name"),
    ],
)
def test_assertion_is_absolute_fails_without_a_scheme(actual: str) -> None:
    """
    The check fails for a URL without a scheme, also for a scheme-relative URL with a host.

    Args:
        actual: A URL without a scheme.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        UrlAssert(actual).is_absolute()

    assert error_info.value.failure.check == "to be absolute"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param("/search?q=1", id="path"),
        pytest.param("//cdn.example.com/app.js", id="scheme-relative"),
        pytest.param("page.html", id="file-name"),
    ],
)
def test_assertion_is_relative_passes_without_a_scheme(actual: str) -> None:
    """
    The check passes for a URL without a scheme, for example from a `Location` header.

    Args:
        actual: A URL without a scheme.
    """
    UrlAssert(actual).is_relative()


@pytest.mark.parametrize(
    ("actual", "scheme"),
    [
        pytest.param("https://example.com/search", "https", id="web-url"),
        pytest.param("mailto:ada@example.com", "mailto", id="without-host"),
    ],
)
def test_assertion_is_relative_fails_with_a_scheme_and_names_it(actual: str, scheme: str) -> None:
    """
    The check fails for a URL with a scheme, and names the scheme.

    Args:
        actual: A URL with a scheme.
        scheme: The scheme of the URL.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        UrlAssert(actual).is_relative()

    assert error_info.value.failure.check == "to be relative"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"scheme": scheme}


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param("https://example.com", "https", id="lower-case"),
        pytest.param("HTTPS://example.com", "https", id="upper-case-in-url"),
        pytest.param("https://example.com", "HTTPS", id="upper-case-expected"),
        pytest.param("mailto:ada@example.com", "mailto", id="without-host"),
    ],
)
def test_assertion_has_scheme_passes_for_the_scheme_in_any_case(actual: str, expected: str) -> None:
    """
    The check passes for the scheme of the URL, whatever its case.

    Args:
        actual: The checked URL.
        expected: Its scheme, in any case.
    """
    UrlAssert(actual).has_scheme(expected)


@pytest.mark.parametrize(
    ("actual", "expected", "found"),
    [
        pytest.param("http://example.com", "https", "http", id="other-scheme"),
        pytest.param("/search", "https", "", id="relative-url"),
    ],
)
def test_assertion_has_scheme_fails_and_shows_the_scheme(actual: str, expected: str, found: str) -> None:
    """
    The check fails for another scheme, and shows the scheme of the URL in lower case, or nothing for a relative URL.

    Args:
        actual: The checked URL.
        expected: A scheme that the URL does not have.
        found: The scheme of the URL.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        UrlAssert(actual).has_scheme(expected)

    assert error_info.value.failure.check == "to have the scheme"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("expected", "message"),
    [
        pytest.param("", "scheme must not be empty", id="empty"),
        pytest.param("https://", "scheme must be given without '://'", id="with-separator"),
        pytest.param("https:", "scheme must be given without '://'", id="with-colon"),
    ],
)
def test_assertion_has_scheme_rejects_an_empty_scheme_or_one_with_a_separator(expected: str, message: str) -> None:
    """
    An empty scheme, or a scheme with the separator, is a mistake in the test.

    Args:
        expected: An invalid scheme.
        message: The start of the error message.
    """
    with pytest.raises(ValueError, match=message):
        UrlAssert("http://example.com").has_scheme(expected)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param("https://example.com/search", "example.com", id="host"),
        pytest.param("https://Example.COM", "example.com", id="upper-case-in-url"),
        pytest.param("https://example.com", "EXAMPLE.com", id="upper-case-expected"),
        pytest.param("https://ada:secret@example.com:8443/", "example.com", id="with-credentials-and-port"),
        pytest.param("http://[::1]:8080/", "::1", id="ipv6"),
        pytest.param("http://[::1]:8080/", "[::1]", id="ipv6-in-brackets"),
        pytest.param("//cdn.example.com/app.js", "cdn.example.com", id="scheme-relative"),
    ],
)
def test_assertion_has_host_passes_for_the_host_in_any_case(actual: str, expected: str) -> None:
    """
    The check passes for the host in any case, without credentials and port, and for IPv6 with or without brackets.

    Args:
        actual: The checked URL.
        expected: Its host.
    """
    UrlAssert(actual).has_host(expected)


@pytest.mark.parametrize(
    ("actual", "expected", "found"),
    [
        pytest.param("https://example.com", "example.org", "example.com", id="other-host"),
        pytest.param("https://api.example.com", "example.com", "api.example.com", id="subdomain"),
        pytest.param("/search", "example.com", None, id="relative-url"),
    ],
)
def test_assertion_has_host_fails_and_shows_the_host(actual: str, expected: str, found: str | None) -> None:
    """
    The check fails for another host, also for a subdomain, and shows the host in lower case, or `None` without one.

    Args:
        actual: The checked URL.
        expected: A host that the URL does not have.
        found: The host of the URL.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        UrlAssert(actual).has_host(expected)

    assert error_info.value.failure.check == "to have the host"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


def test_assertion_has_host_rejects_an_empty_host() -> None:
    """An empty host is a mistake in the test."""
    with pytest.raises(ValueError, match="host must not be empty"):
        UrlAssert("https://example.com").has_host("")


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param("https://example.com:8443", 8443, id="explicit"),
        pytest.param("https://example.com:443", 443, id="explicit-default"),
        pytest.param("https://example.com", 443, id="https-default"),
        pytest.param("http://example.com", 80, id="http-default"),
        pytest.param("wss://example.com/socket", 443, id="wss-default"),
        pytest.param("ftp://files.example.com", 21, id="ftp-default"),
    ],
)
def test_assertion_has_port_passes_for_the_explicit_or_the_default_port(actual: str, expected: int) -> None:
    """
    The check passes for the port in the URL, or without one for the default port of http, https, ws, wss and ftp.

    Args:
        actual: The checked URL.
        expected: Its port.
    """
    UrlAssert(actual).has_port(expected)


@pytest.mark.parametrize(
    ("actual", "expected", "found"),
    [
        pytest.param("https://example.com:8443", 443, 8443, id="other-explicit-port"),
        pytest.param("https://example.com", 80, 443, id="other-default-port"),
        pytest.param("redis://cache.example.com", 6379, None, id="unknown-scheme"),
    ],
)
def test_assertion_has_port_fails_and_shows_the_port(actual: str, expected: int, found: int | None) -> None:
    """
    The check fails for another port, and shows the port in effect, or `None` for an unknown scheme without a port.

    Args:
        actual: The checked URL.
        expected: A port that the URL does not use.
        found: The port in effect.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        UrlAssert(actual).has_port(expected)

    assert error_info.value.failure.check == "to have the port"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    "expected",
    [
        pytest.param(-1, id="negative"),
        pytest.param(65536, id="above-65535"),
    ],
)
def test_assertion_has_port_rejects_a_port_that_no_url_can_have(expected: int) -> None:
    """
    Ports go from 0 to 65535, so any other number is a mistake in the test.

    Args:
        expected: A number outside 0 to 65535.
    """
    with pytest.raises(ValueError, match="port must be from 0 to 65535"):
        UrlAssert("https://example.com").has_port(expected)


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param("https://example.com/search?q=1#top", "/search", id="without-query-and-fragment"),
        pytest.param("https://example.com/my%20files", "/my%20files", id="encoded"),
        pytest.param("https://example.com", "", id="empty"),
        pytest.param("/orders/42", "/orders/42", id="relative-url"),
    ],
)
def test_assertion_has_path_passes_for_the_path_as_written(actual: str, expected: str) -> None:
    """
    The check passes for the path exactly as written in the URL, encoded and without query and fragment.

    Args:
        actual: The checked URL.
        expected: Its path.
    """
    UrlAssert(actual).has_path(expected)


@pytest.mark.parametrize(
    ("actual", "expected", "found"),
    [
        pytest.param("https://example.com/search/", "/search", "/search/", id="trailing-slash"),
        pytest.param("https://example.com/Search", "/search", "/Search", id="other-case"),
        pytest.param("https://example.com/my%20files", "/my files", "/my%20files", id="decoded-expected"),
        pytest.param("https://example.com", "/", "", id="slash-for-empty-path"),
    ],
)
def test_assertion_has_path_fails_and_shows_the_path(actual: str, expected: str, found: str) -> None:
    """
    The check fails for any other path, also for a trailing slash, another case or a decoded path, and shows it.

    Args:
        actual: The checked URL.
        expected: A path that the URL does not have.
        found: The path of the URL.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        UrlAssert(actual).has_path(expected)

    assert error_info.value.failure.check == "to have the path"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("actual", "name", "value"),
    [
        pytest.param("https://example.com/?q=1", "q", None, id="name-only"),
        pytest.param("https://example.com/?q=1&page=2", "page", "2", id="name-and-value"),
        pytest.param("https://example.com/?q=a+b", "q", "a b", id="plus-decoded"),
        pytest.param("https://example.com/?q=a%20b", "q", "a b", id="percent-decoded"),
        pytest.param("https://example.com/?tag=a&tag=b", "tag", "b", id="one-of-several-values"),
        pytest.param("https://example.com/?debug=", "debug", "", id="empty-value"),
        pytest.param("https://example.com/?debug=", "debug", None, id="empty-value-name-only"),
    ],
)
def test_assertion_has_query_parameter_passes_for_the_parameter(actual: str, name: str, value: str | None) -> None:
    """
    The check passes if the parameter is there, and with a value if any of its values equals it after decoding.

    Args:
        actual: The checked URL.
        name: The name of a parameter in the URL.
        value: One of its values, or `None` to check only the name.
    """
    UrlAssert(actual).has_query_parameter(name, value)


@pytest.mark.parametrize(
    ("actual", "name", "found"),
    [
        pytest.param("https://example.com/?q=1&page=2", "sort", ["q", "page"], id="other-parameters"),
        pytest.param("https://example.com/", "q", [], id="no-query"),
    ],
)
def test_assertion_has_query_parameter_fails_without_the_name_and_shows_the_names(
    actual: str, name: str, found: list[str]
) -> None:
    """
    Without a value, the check fails if the parameter is missing, and shows the names of the parameters in order.

    Args:
        actual: The checked URL.
        name: A parameter that the URL does not have.
        found: The names of the parameters of the URL.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        UrlAssert(actual).has_query_parameter(name)

    assert error_info.value.failure.check == "to have the query parameter"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is name
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


def test_assertion_has_query_parameter_fails_for_a_missing_parameter_with_a_value() -> None:
    """With a value, the check fails for a missing parameter, and names it as missing."""
    actual = "https://example.com/?q=1"

    with pytest.raises(AssertionFailedError) as error_info:
        UrlAssert(actual).has_query_parameter("page", "2")

    assert error_info.value.failure.check == "to have the query parameter"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == {"page": "2"}
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {"missing": ["page"]}


@pytest.mark.parametrize(
    ("actual", "value", "found"),
    [
        pytest.param("https://example.com/?page=3", "2", "3", id="other-value"),
        pytest.param("https://example.com/?page=1&page=3", "2", ["1", "3"], id="none-of-several-values"),
        pytest.param("https://example.com/?page=", "2", "", id="empty-value"),
    ],
)
def test_assertion_has_query_parameter_fails_for_another_value_and_shows_the_values(
    actual: str, value: str, found: str | list[str]
) -> None:
    """
    With a value, the check fails if no value of the parameter equals it, and shows one value or a list of several.

    Args:
        actual: The checked URL.
        value: A value that the parameter does not have.
        found: The values of the parameter, as a string for one and as a list for several.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        UrlAssert(actual).has_query_parameter("page", value)

    assert error_info.value.failure.check == "to have the query parameter"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == {"page": value}
    assert error_info.value.failure.found == {"page": found}
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


def test_assertion_has_query_parameter_rejects_an_empty_name() -> None:
    """A parameter without a name is a mistake in the test."""
    with pytest.raises(ValueError, match="name must not be empty"):
        UrlAssert("https://example.com/?debug=1").has_query_parameter("")


@pytest.mark.parametrize(
    ("actual", "name"),
    [
        pytest.param("https://example.com/?q=1", "debug", id="other-parameter"),
        pytest.param("https://example.com/", "debug", id="no-query"),
        pytest.param("https://example.com/?debugging=1", "debug", id="longer-name"),
    ],
)
def test_assertion_has_no_query_parameter_passes_without_the_parameter(actual: str, name: str) -> None:
    """
    The check passes if no parameter has exactly the name.

    Args:
        actual: The checked URL.
        name: A parameter that the URL does not have.
    """
    UrlAssert(actual).has_no_query_parameter(name)


@pytest.mark.parametrize(
    ("actual", "found"),
    [
        pytest.param("https://example.com/?debug=1", "1", id="with-value"),
        pytest.param("https://example.com/?debug=", "", id="empty-value"),
        pytest.param("https://example.com/?debug=1&debug=2", ["1", "2"], id="several-values"),
    ],
)
def test_assertion_has_no_query_parameter_fails_and_shows_the_values(actual: str, found: str | list[str]) -> None:
    """
    The check fails if the parameter is there, also with an empty value, and shows its values.

    Args:
        actual: The checked URL.
        found: The values of the parameter, as a string for one and as a list for several.
    """
    name = "debug"

    with pytest.raises(AssertionFailedError) as error_info:
        UrlAssert(actual).has_no_query_parameter(name)

    assert error_info.value.failure.check == "not to have the query parameter"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is name
    assert error_info.value.failure.found == {name: found}
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {}


def test_assertion_has_no_query_parameter_rejects_an_empty_name() -> None:
    """A parameter without a name is a mistake in the test."""
    with pytest.raises(ValueError, match="name must not be empty"):
        UrlAssert("https://example.com/?debug=1").has_no_query_parameter("")


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param("https://example.com/?q=1&page=2", {"q": "1", "page": "2"}, id="same-order"),
        pytest.param("https://example.com/?page=2&q=1", {"q": "1", "page": "2"}, id="other-order"),
        pytest.param("https://example.com/?q=a+b", {"q": "a b"}, id="decoded"),
        pytest.param("https://example.com/?tag=a&tag=b", {"tag": ["a", "b"]}, id="several-values-as-list"),
        pytest.param("https://example.com/?tag=a&tag=b", {"tag": ("a", "b")}, id="several-values-as-tuple"),
        pytest.param("https://example.com/?debug=", {"debug": ""}, id="empty-value"),
    ],
)
def test_assertion_has_query_passes_for_exactly_these_parameters(
    actual: str, expected: dict[str, str | list[str] | tuple[str, ...]]
) -> None:
    """
    The check passes for exactly these parameters after decoding, in any order, with several values as a sequence.

    Args:
        actual: The checked URL.
        expected: All parameters of the URL with their values.
    """
    UrlAssert(actual).has_query(expected)


@pytest.mark.parametrize(
    ("actual", "expected", "found"),
    [
        pytest.param("https://example.com/?q=1", {"q": "2"}, {"q": "1"}, id="other-value"),
        pytest.param("https://example.com/?q=1&page=2", {"q": "1"}, {"q": "1", "page": "2"}, id="extra-parameter"),
        pytest.param("https://example.com/?q=1", {"q": "1", "page": "2"}, {"q": "1"}, id="missing-parameter"),
        pytest.param("https://example.com/?tag=a&tag=b", {"tag": "a"}, {"tag": ["a", "b"]}, id="one-of-several"),
        pytest.param("https://example.com/?tag=a&tag=b", {"tag": ["b", "a"]}, {"tag": ["a", "b"]}, id="other-order"),
        pytest.param("https://example.com/", {"q": "1"}, {}, id="no-query"),
    ],
)
def test_assertion_has_query_fails_and_shows_the_parameters(
    actual: str, expected: dict[str, str | list[str]], found: dict[str, str | list[str]]
) -> None:
    """
    The check fails for another value, an extra or missing parameter, or values in another order, and shows the query.

    Args:
        actual: The checked URL.
        expected: Parameters that differ from those of the URL.
        found: The parameters of the URL, with one value as a string and several as a list.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        UrlAssert(actual).has_query(expected)

    assert error_info.value.failure.check == "to have the query"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected == expected
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


def test_assertion_has_query_rejects_no_parameters() -> None:
    """Without parameters the check would mean the same as `has_no_query`, so it is a mistake in the test."""
    with pytest.raises(ValueError, match="at least one parameter must be given"):
        UrlAssert("https://example.com/?q=1").has_query({})


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param("https://example.com/search", id="without-question-mark"),
        pytest.param("https://example.com/search?", id="empty-after-question-mark"),
        pytest.param("https://example.com/search#top", id="with-fragment"),
    ],
)
def test_assertion_has_no_query_passes_without_a_query(actual: str) -> None:
    """
    The check passes without a query, also with a question mark and nothing after it.

    Args:
        actual: A URL without a query.
    """
    UrlAssert(actual).has_no_query()


@pytest.mark.parametrize(
    ("actual", "found"),
    [
        pytest.param("https://example.com/search?q=1", "q=1", id="parameter"),
        pytest.param("https://example.com/search?debug", "debug", id="name-only"),
    ],
)
def test_assertion_has_no_query_fails_and_shows_the_query(actual: str, found: str) -> None:
    """
    The check fails for any query, and shows it as written in the URL.

    Args:
        actual: A URL with a query.
        found: The query of the URL.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        UrlAssert(actual).has_no_query()

    assert error_info.value.failure.check == "not to have a query"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        pytest.param("https://example.com/docs#install", "install", id="fragment"),
        pytest.param("https://example.com/docs?v=2#install", "install", id="after-query"),
        pytest.param("/docs#step-2", "step-2", id="relative-url"),
    ],
)
def test_assertion_has_fragment_passes_for_the_fragment(actual: str, expected: str) -> None:
    """
    The check passes for the fragment after the `#`.

    Args:
        actual: The checked URL.
        expected: Its fragment.
    """
    UrlAssert(actual).has_fragment(expected)


@pytest.mark.parametrize(
    ("actual", "expected", "found"),
    [
        pytest.param("https://example.com/docs#usage", "install", "usage", id="other-fragment"),
        pytest.param("https://example.com/docs#Install", "install", "Install", id="other-case"),
        pytest.param("https://example.com/docs", "install", "", id="no-fragment"),
    ],
)
def test_assertion_has_fragment_fails_and_shows_the_fragment(actual: str, expected: str, found: str) -> None:
    """
    The check fails for another fragment, and case counts.

    Args:
        actual: The checked URL.
        expected: A fragment that the URL does not have.
        found: The fragment of the URL.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        UrlAssert(actual).has_fragment(expected)

    assert error_info.value.failure.check == "to have the fragment"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is expected
    assert error_info.value.failure.found == found
    assert error_info.value.failure.negated is False
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    ("expected", "message"),
    [
        pytest.param("", "fragment must not be empty", id="empty"),
        pytest.param("#install", "fragment must be given without '#'", id="with-hash"),
    ],
)
def test_assertion_has_fragment_rejects_an_empty_fragment_or_one_with_a_hash(expected: str, message: str) -> None:
    """
    An empty fragment, or a fragment with the `#`, is a mistake in the test.

    Args:
        expected: An invalid fragment.
        message: The error message.
    """
    with pytest.raises(ValueError, match=message):
        UrlAssert("https://example.com/docs#Install").has_fragment(expected)


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param("https://example.com/docs", id="without-hash"),
        pytest.param("https://example.com/docs#", id="empty-after-hash"),
    ],
)
def test_assertion_has_no_fragment_passes_without_a_fragment(actual: str) -> None:
    """
    The check passes without a fragment, also with a `#` and nothing after it.

    Args:
        actual: A URL without a fragment.
    """
    UrlAssert(actual).has_no_fragment()


def test_assertion_has_no_fragment_fails_and_shows_the_fragment() -> None:
    """The check fails for any fragment, and shows it."""
    actual = "https://example.com/docs#install"

    with pytest.raises(AssertionFailedError) as error_info:
        UrlAssert(actual).has_no_fragment()

    assert error_info.value.failure.check == "not to have a fragment"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found == "install"
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == {}


@pytest.mark.parametrize(
    "actual",
    [
        pytest.param("https://example.com/", id="web-url"),
        pytest.param("mailto:ada@example.com", id="at-sign-in-path"),
        pytest.param("https://example.com/?user=ada&password=x", id="credentials-in-query"),
    ],
)
def test_assertion_has_no_credentials_passes_without_user_information(actual: str) -> None:
    """
    The check passes without a user name or a password before the host, also with an `@` elsewhere.

    Args:
        actual: A URL without credentials.
    """
    UrlAssert(actual).has_no_credentials()


@pytest.mark.parametrize(
    ("actual", "details"),
    [
        pytest.param(
            "https://ada:secret@example.com/", {"username": "ada", "password": "<hidden>"}, id="user-and-password"
        ),
        pytest.param("https://ada@example.com/", {"username": "ada"}, id="user-only"),
        pytest.param("https://:secret@example.com/", {"password": "<hidden>"}, id="password-only"),
    ],
)
def test_assertion_has_no_credentials_fails_and_names_the_user_but_not_the_password(
    actual: str, details: dict[str, str]
) -> None:
    """
    The check fails for a user name, a password or both, and names the user in the details but never the password.

    Args:
        actual: A URL with credentials.
        details: The user name, if there is one, and a hidden password, if there is one.
    """
    with pytest.raises(AssertionFailedError) as error_info:
        UrlAssert(actual).has_no_credentials()

    assert error_info.value.failure.check == "not to contain credentials"
    assert error_info.value.failure.actual is actual
    assert error_info.value.failure.expected is NotSet.NOT_SET
    assert error_info.value.failure.found is NotSet.NOT_SET
    assert error_info.value.failure.negated is True
    assert error_info.value.failure.details == details
