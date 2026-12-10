---
icon: lucide/binary
---

# Bytes

`assert_that` returns a `BytesAssert` for `bytes` and `bytearray`, for example payloads, file
contents or encoded text. Its checks cover the content and the encoding:

```python
assert_that(image.read_bytes(), description="image").starts_with(b"\x89PNG\r\n\x1a\n")
assert_that(response.content).is_valid_utf8().contains(b"<title>")
assert_that(legacy_file.read_bytes()).decodes_to("Grüße", encoding="latin-1")
```

A `bytes` and a `bytearray` with the same content are equal, so the checks treat them alike, as
the value and as the argument. The [length checks](sized_assert.md), such as `is_empty` and
`has_length`, work for bytes, too, and count bytes, not characters: `"ä".encode()` has a length
of 2.

## Content

`contains` and `does_not_contain` look for a byte sequence anywhere in the value, or for a single
byte, given as an `int` from 0 to 255. `starts_with` and `ends_with` check the beginning and the
end, for example the signature at the start of a file that tells its format:

```python
assert_that(packet.payload).contains(b"\r\n\r\n")
assert_that(header).does_not_contain(0x00)
assert_that(archive.read_bytes()).starts_with(b"PK\x03\x04")
```

A single byte appears as bytes in the failure message, in the same notation as the value:

```text
expected b'some title' to contain the byte b'\x01'
├─ expected  b'\x01'
╰─ actual    b'some title'
```

## Encoding

`is_valid_utf8` checks that the bytes can be decoded as UTF-8. `decodes_to` decodes them with the
given encoding, UTF-8 by default, and compares the result with a text:

```python
assert_that(response.content).is_valid_utf8()
assert_that(response.content).decodes_to('{"status": "ok"}')
```

If the bytes cannot be decoded, the failure message names where and why:

```text
expected b'Gr\xfc\xdfe' to be valid UTF-8
├─ position  2
├─ bytes     b'\xfc'
╰─ reason    'invalid start byte'
```

A wrong encoding does not always fail to decode. Latin-1 accepts every byte, so UTF-8 bytes
decoded as Latin-1 give garbled text instead of an error. The check then fails because the text
differs, and the encoding in the message shows which one was used:

```text
expected b'Gr\xc3\xbc\xc3\x9fe' to decode as latin-1 to 'Grüße'
├─ expected  'Grüße'
╰─ actual    'GrÃ¼Ã\x9fe'
```

!!! note "Invalid arguments"

    An empty byte sequence, a byte outside 0 to 255 and an unknown encoding raise a `ValueError`
    instead of failing the check. They are a mistake in the test, not in the tested code.

<div class="api-reference" markdown>

::: stepline.assertions.BytesAssert

</div>
