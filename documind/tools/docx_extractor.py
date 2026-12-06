"""Extract paragraph and table text from DOCX documents."""

from io import BytesIO

from docx import Document
from docx.opc.exceptions import PackageNotFoundError


def extract_docx(source: bytes | bytearray | BytesIO) -> str:
    """Return document paragraphs and table cell text in document order."""
    if hasattr(source, "read"):
        source = source.read()
    if not source:
        raise ValueError("The DOCX document is empty.")

    try:
        document = Document(BytesIO(bytes(source)))
        parts = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
        parts.extend(
            cell.text
            for table in document.tables
            for row in table.rows
            for cell in row.cells
            if cell.text.strip()
        )
        return "\n".join(parts).strip()
    except (PackageNotFoundError, TypeError, OSError, ValueError) as exc:
        raise ValueError(f"Unable to read DOCX document: {exc}") from exc
