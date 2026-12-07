"""Focused tests for the deterministic Reader Agent."""

import pytest

from documind.agents.reader_agent import ReaderAgent
from documind.models import DocumentInput, ReaderOutput


def test_reader_returns_overview_for_normal_document():
    document = DocumentInput(
        filename="brief.txt",
        content="The project builds a local document assistant. It processes files quickly.",
    )

    result = ReaderAgent().run(document)

    assert isinstance(result, ReaderOutput)
    assert result.filename == "brief.txt"
    assert "local document assistant" in result.overview
    assert result.text == document.content


def test_reader_detects_markdown_headings():
    document = DocumentInput(
        filename="notes.md",
        content="# Introduction\nOpening text.\n## Results\nFindings here.",
    )

    result = ReaderAgent().run(document)

    assert result.sections == ["Introduction", "Results"]


def test_reader_detects_numbered_headings():
    document = DocumentInput(
        filename="report.txt",
        content="1. Background\nContext.\n2.3 Findings\nDetails.",
    )

    result = ReaderAgent().run(document)

    assert result.sections == ["Background", "Findings"]


def test_reader_retains_indexed_source_chunk_references():
    source = "First source paragraph.\nSecond source paragraph."
    result = ReaderAgent().run(DocumentInput(filename="source.txt", content=source))

    assert result.source_references == result.chunks
    assert [chunk.index for chunk in result.source_references] == list(
        range(len(result.source_references))
    )
    assert "".join(chunk.text for chunk in result.source_references) == source


@pytest.mark.parametrize("content", ["", "   \n\t"])
def test_reader_rejects_empty_or_whitespace_content(content):
    if not content:
        # DocumentInput rejects an empty string before the agent can receive it.
        with pytest.raises(ValueError):
            DocumentInput(filename="empty.txt", content=content)
    else:
        document = DocumentInput(filename="empty.txt", content=content)
        with pytest.raises(ValueError, match="must not be empty"):
            ReaderAgent().run(document)
