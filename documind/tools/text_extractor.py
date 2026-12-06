"""Extract UTF-8 text from TXT content."""


def extract_txt(source: bytes | bytearray | str) -> str:
    """Return decoded text, accepting UTF-8 bytes or an existing string."""
    if isinstance(source, str):
        text = source
    else:
        if not source:
            raise ValueError("The text document is empty.")
        try:
            text = bytes(source).decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ValueError("Unable to read TXT document: expected UTF-8 text.") from exc
    if not text.strip():
        raise ValueError("The text document is empty.")
    return text.strip()
