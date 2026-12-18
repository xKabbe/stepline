---
icon: lucide/link
---

# URL

URLs reach a test as strings, so `assert_that` returns a [`StringAssert`](string_assert.md) for
them. To check the parts of a URL, convert the string with `as_url()`. It returns a `UrlAssert`
with checks for the kind of URL, its parts, its query and its credentials:

```python
assert_that(link.href).as_url().has_scheme("https").has_host("shop.example.com")
assert_that(response.headers["Location"], description="redirect").as_url().is_relative().has_path("/login")
assert_that(search_url).as_url().has_query_parameter("page", "2").has_no_fragment()
```

The URL is parsed with `urllib.parse.urlsplit`. No request is sent, so the checks do not tell
whether the URL is reachable. Failure messages show the URL as the original string and keep the
description given to `assert_that`.

## Converting a string

`as_url()` accepts absolute URLs such as `https://example.com/search` and relative ones such as
`/search?q=1`. It fails for an empty string, a string with whitespace, which a URL must encode as
`%20`, and a string that `urllib` rejects, such as an unclosed IPv6 address or a port that is not
a number from 0 to 65535:

```text
expected 'https://example.com/my file' to be a URL
╰─ reason  'the string contains whitespace'
```

After `as_url()`, only the URL checks and the generic checks can be chained. Put string checks,
such as `starts_with`, before the conversion.

## Absolute and relative

`is_absolute` passes for a URL with a scheme, `is_relative` for one without. A URL needs no host
to be absolute, and a scheme-relative URL with a host is still relative:

| URL                          | `is_absolute` | `is_relative` |
|------------------------------|---------------|---------------|
| `https://example.com/search` | passes        | fails         |
| `mailto:ada@example.com`     | passes        | fails         |
| `//cdn.example.com/app.js`   | fails         | passes        |
| `/search?q=1`                | fails         | passes        |

## Parts

`has_scheme`, `has_host`, `has_port`, `has_path` and `has_fragment` each check one part of the
URL:

```text
https://ada@shop.example.com:8443/orders/42?page=2#items
└─┬─┘   └┬┘ └──────┬───────┘ └┬─┘└────┬───┘ └─┬──┘ └─┬─┘
scheme  user      host      port   path    query fragment
```

Scheme and host are compared in any case, as `HTTPS://Example.COM` is the same URL as
`https://example.com`. A subdomain is another host. Path and fragment are compared exactly as
written: the path stays encoded, so a space is `%20`, a trailing slash counts and
`https://example.com` has an empty path, not `/`:

```text
expected '/search/?q=1' to have the path '/search'
├─ expected  '/search'
╰─ actual    '/search/'
```

Without a port in the URL, `has_port` uses the default port of the scheme: 80 for http and ws,
443 for https and wss, 21 for ftp. So the question it answers is which port the URL uses:

```text
expected 'https://example.com' to have the port 8443
├─ expected  8443
╰─ actual    443
```

## Query

`has_query_parameter` checks a single parameter, with or without a value. `has_query` checks the
whole query, in any order. Names and values are decoded first, so `q=a+b` and `q=a%20b` both have
the value `"a b"`:

```python
assert_that(link.href).as_url().has_query_parameter("utm_source")
assert_that(link.href).as_url().has_query_parameter("page", "2")
assert_that(link.href).as_url().has_query({"q": "shoes", "page": "2"})
assert_that(share.link).as_url().has_no_query_parameter("session_id")
```

A parameter can appear several times, as in `?tag=a&tag=b`. `has_query_parameter` passes if any
of its values fits. For `has_query`, give all values as a list, in the order of the URL. The
failure message shows one value as a string and several as a list:

```text
expected 'https://shop.exam...tag=a&tag=b&page=2' to have the query {'page': '2', 'tag': 'a'}
├─ expected  {'page': '2', 'tag': 'a'}
╰─ actual    {'page': '2', 'tag': ['a', 'b']}
```

`has_no_query` and `has_no_fragment` pass for a URL that ends with `?` or `#` and nothing after it.

## Credentials

`has_no_credentials` checks that the URL contains no user name and no password before the host,
as in `https://ada:secret@example.com`. An `@` in the path or a parameter named `password` does
not count. The failure message names the user, but never the password on its own:

```text
expected 'https://ada:secre....example.com/build' not to contain credentials
╰─ username  'ada'
```

!!! warning "The URL appears in the message"

    The headline shows the URL as it was given, so a password in it can appear there, too. Long
    URLs are shortened, but a short one is shown in full. Keep real secrets out of test data.

!!! note "Invalid arguments"

    An empty scheme, host, name or fragment, a scheme with `://`, a fragment with `#`, a port
    outside 0 to 65535 and `has_query` without parameters raise a `ValueError` instead of failing
    the check. They are a mistake in the test, not in the tested code.

<div class="api-reference" markdown>

::: stepline.assertions.UrlAssert

</div>
