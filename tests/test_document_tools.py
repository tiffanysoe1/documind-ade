"""Unit tests for document extractors and text chunking."""

from io import BytesIO

import fitz
import pytest
from docx import Document

from documind.tools.docx_extractor import extract_docx
from documind.tools.pdf_extractor import extract_pdf
from documind.tools.text_chunker import chunk_text
from documind.tools.text_extractor import extract_txt


def _pdf_bytes() -> bytes:
    pdf = fitz.open()
    page = pdf.new_page()
    page.insert_text((72, 72), "PDF sample text")
    data = pdf.tobytes()
    pdf.close()
    return data


def _docx_bytes() -> bytes:
    document = Document()
    document.add_paragraph("DOCX sample paragraph")
    table = document.add_table(rows=1, cols=1)
    table.cell(0, 0).text = "DOCX table cell"
    output = BytesIO()
    document.save(output)
    return output.getvalue()


def test_extract_pdf_text_and_empty_error():
    assert "PDF sample text" in extract_pdf(_pdf_bytes())
    with pytest.raises(ValueError, match="empty"):
        extract_pdf(b"")


def test_extract_docx_paragraph_and_table():
    text = extract_docx(_docx_bytes())
    assert "DOCX sample paragraph" in text
    assert "DOCX table cell" in text
    with pytest.raises(ValueError, match="empty"):
        extract_docx(b"")


def test_extract_txt_utf8_and_invalid_bytes():
    assert extract_txt(b"\xef\xbb\xbfHello") == "Hello"
    assert extract_txt("Hello") == "Hello"
    with pytest.raises(ValueError, match="UTF-8"):
        extract_txt(b"\xff")


def test_chunk_text_preserves_order_and_overlap():
    assert chunk_text("abcdefgh", chunk_size=3) == ["abc", "def", "gh"]
    assert chunk_text("abcdef", chunk_size=4, overlap=2) == ["abcd", "cdef"]
    assert chunk_text("") == []


@pytest.mark.parametrize(
    ("chunk_size", "overlap"), [(0, 0), (3, -1), (3, 3)]
)
def test_chunk_text_rejects_invalid_sizes(chunk_size, overlap):
    with pytest.raises(ValueError):
        chunk_text("text", chunk_size=chunk_size, overlap=overlap)
