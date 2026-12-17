---
icon: lucide/type
---

# String

`assert_that` returns a `StringAssert` for `str` values, for example names, messages, identifiers
or rendered output. Its checks cover blankness, content, patterns, comparisons that ignore case
or whitespace, and the kinds of characters. Strings that hold a URL can be converted to check
their parts:

```python
assert_that(user.name, description="user name").is_not_blank().has_length_less_than_or_equal_to(50)
assert_that(order.number).matches(r"ORD-\d{6}")
assert_that(response.text).contains("Welcome back").does_not_contain("Error")
```

The [length checks](sized_assert.md), such as `is_empty` and `has_length`, work for strings, too,
and count characters, not bytes: `"ä"` has a length of 1. Bytes get a
[`BytesAssert`](bytes_assert.md). Decode them first to check them as text.

## Empty and blank

`is_empty` passes only for `""`. `is_blank` also passes for a string of whitespace, such as spaces,
tabs, line breaks or non-breaking spaces. That is usually what a form field or an optional text
means by "nothing entered":

| Value      | `is_empty` | `is_blank` |
|------------|------------|------------|
| `""`       | passes     | passes     |
| `"   "`    | fails      | passes     |
| `"\n\t"`   | fails      | passes     |
| `" a "`    | fails      | fails      |

```python
assert_that(form.errors["comment"]).is_blank()
assert_that(user.name).is_not_blank()
```

## Content

`contains` looks for a text anywhere in the string, `starts_with` and `ends_with` at the start and
the end. Each has a negation. Case and whitespace count, so `"Error"` is not found in
`"error: file missing"`:

```python
assert_that(redirect.location).starts_with("https://")
assert_that(export.filename).ends_with(".csv")
assert_that(log_output).does_not_contain("Traceback")
```

When the start or the end differs, the failure message shows as many characters of it as the
expected text has:

```text
expected 'http://example.com' to start with 'https://'
├─ expected  'https://'
╰─ actual    'http://e'
```

## Patterns

`matches` and `does_not_match` check whether a regular expression matches the **whole** string,
as `re.fullmatch` does. `contains_pattern` and `does_not_contain_pattern` check whether it matches
**any part**, as `re.search` and `pytest.raises(match=...)` do:

| Check                      | `r"\d+"` on `"order-17"` | Like            |
|----------------------------|--------------------------|-----------------|
| `matches`                  | fails                    | `re.fullmatch`  |
| `does_not_match`           | passes                   | `re.fullmatch`  |
| `contains_pattern`         | passes                   | `re.search`     |
| `does_not_contain_pattern` | fails                    | `re.search`     |

```python
assert_that(order.number).matches(r"ORD-\d{6}")
assert_that(log_output).contains_pattern(r"finished in \d+ ms")
assert_that(user.email).matches(re.compile(r"[a-z.]+@example\.com", re.IGNORECASE))
```

To make sure that a pattern appears nowhere, for example an error in a log, use
`does_not_contain_pattern`, not `does_not_match`. `does_not_match` passes as soon as the pattern
does not cover the whole string, so it would not notice the error. The failure message names the
first match and where it starts, which helps when a long string is shortened in the message:

```text
expected 'Started\nERROR: disk full\nDone' not to contain a match for 'ERROR|Traceback'
├─ expected not  'ERROR|Traceback'
├─ actual        'Started\nERROR: disk full\nDone'
├─ match         'ERROR'
╰─ position      8
```

A pattern is given as text or compiled with `re.compile`, which keeps flags such as
`re.IGNORECASE`. Write patterns as raw strings, `r"..."`, so that a backslash reaches the regular
expression unchanged. For plain text with characters such as `(`, `.` or `?`, use `contains`, or
escape the text with `re.escape`.

## Ignoring case or whitespace

`is_equal_to_ignoring_case` compares with `str.casefold`, not `str.lower`. It also handles letters
that change with the case, so `"Straße"` equals `"STRASSE"`.

`is_equal_to_ignoring_whitespace` ignores whitespace at the start and the end, and treats every
run of whitespace inside as a single space. A missing space between two words still fails,
because it changes the text:

| Value              | Compared with   | Result |
|--------------------|-----------------|--------|
| `"Hello  World"`   | `"Hello World"` | passes |
| `"Hello\n\tWorld"` | `"Hello World"` | passes |
| `"  Hello World "` | `"Hello World"` | passes |
| `"HelloWorld"`     | `"Hello World"` | fails  |

```python
assert_that(response.headers["Content-Type"]).is_equal_to_ignoring_case("application/json")
assert_that(rendered_text).is_equal_to_ignoring_whitespace("Total: 42 items")
```

## Characters

`is_lower_case` and `is_upper_case` check that no letter has the other case. Characters without
case, such as digits, spaces and punctuation, are allowed, so `"order 42"` is lower case.

`is_digits` accepts only the digits 0 to 9, unlike `str.isdigit`, which also accepts `"²"` and the
digits of other scripts. `is_alphanumeric` accepts letters of any language and the digits 0 to 9,
so `"Müller2"` passes and `"user_42"` fails. An empty string fails both, because it has no
characters to check.

```python
assert_that(customer.postal_code).is_digits().has_length(5)
assert_that(voucher.code).is_alphanumeric().is_upper_case()
```

The failure message names the position, counted from zero, and the first character that does
not fit:

```text
expected 'Hello World' to be lower case
├─ position   0
╰─ character  'H'
```

## URLs

URLs reach a test as strings, so `assert_that` returns a `StringAssert` for them, too. To check
the parts of a URL, convert it with `as_url()`. It returns a [`UrlAssert`](url_assert.md) with
checks for the scheme, host, port, path, query and fragment:

```python
assert_that(link.href).as_url().has_scheme("https").has_host("shop.example.com")
assert_that(response.headers["Location"], description="redirect").as_url().has_path("/login")
```

The conversion fails for a string that cannot be a URL, for example because of a space, and names
the reason:

```text
expected 'https://example.com/my file' to be a URL
╰─ reason  'the string contains whitespace'
```

After `as_url()`, only the URL checks can be chained. Put string checks before the conversion.

!!! note "Invalid arguments"

    An empty text for `contains` and `does_not_contain`, an empty prefix or suffix and an invalid
    regular expression raise a `ValueError` instead of failing the check. They are a mistake in
    the test, not in the tested code.

<div class="api-reference" markdown>

::: stepline.assertions.StringAssert

</div>
