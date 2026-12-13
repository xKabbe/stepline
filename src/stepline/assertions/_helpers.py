"""Helpers that several assertion classes share."""


def check_encoding(encoding: str) -> None:
    """
    Reject an encoding that does not exist or does not decode to text.

    A single byte is decoded as a probe, because Python decodes empty bytes without looking up the encoding.

    Args:
        encoding: The name of the encoding, as for `bytes.decode`.

    Raises:
        ValueError: If the encoding is unknown or not a text encoding.
    """
    try:
        b"\x00".decode(encoding)
    except LookupError as error:
        raise ValueError(f"invalid encoding: {error}") from error
    except UnicodeError:
        pass


def decode_error_details(error: UnicodeDecodeError) -> dict[str, object]:
    """
    Return the details of a decoding error for a failure message: where it happened, which bytes and why.

    Args:
        error: The error raised while decoding.

    Returns:
        The position of the first invalid byte, the invalid bytes and the reason, by label.
    """
    return {"position": error.start, "bytes": error.object[error.start : error.end], "reason": error.reason}
