"""Extract text from PDF documents with PyMuPDF."""

from io import BytesIO

import fitz


def extract_pdf(source: bytes | bytearray | BytesIO) -> str:
    """Return text from a PDF byte string or binary file-like object."""
    if hasattr(source, "read"):
        source = source.read()
    if not source:
        raise ValueError("The PDF document is empty.")

    try:
        with fitz.open(stream=bytes(source), filetype="pdf") as document:
            return "\n\n".join(page.get_text("text") for page in document).strip()
    except (fitz.FileDataError, RuntimeError, TypeError) as exc:
        raise ValueError(f"Unable to read PDF document: {exc}") from exc
