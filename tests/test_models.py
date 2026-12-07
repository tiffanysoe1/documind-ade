"""Focused tests for shared agent data models."""

import pytest
from pydantic import ValidationError

from documind.models import DocumentInput, ReaderOutput, SourceChunk, SummaryOutput


def test_source_chunk_valid_construction_and_validation():
    chunk = SourceChunk(index=0, text="First source passage")

    assert chunk.index == 0
    assert chunk.text == "First source passage"
    with pytest.raises(ValidationError):
        SourceChunk(index=-1, text="Passage")
    with pytest.raises(ValidationError):
        SourceChunk(index=0, text="")


def test_document_input_valid_construction_and_validation():
    document = DocumentInput(filename="report.txt", content="Source text")

    assert document.filename == "report.txt"
    assert document.content == "Source text"
    with pytest.raises(ValidationError):
        DocumentInput(filename="", content="Source text")
    with pytest.raises(ValidationError):
        DocumentInput(filename="report.txt", content="")


def test_reader_output_valid_construction_and_validation():
    output = ReaderOutput(
        filename="report.txt",
        text="Source text",
        chunks=[SourceChunk(index=0, text="Source text")],
        overview="A short overview.",
        sections=["Introduction"],
        source_references=[SourceChunk(index=0, text="Source text")],
    )

    assert output.chunks[0].text == "Source text"
    assert output.chunks[0].index == 0
    with pytest.raises(ValidationError):
        ReaderOutput(
            filename="report.txt",
            text="Source text",
            chunks=[],
            overview="A short overview.",
            sections=[],
            source_references=[],
        )
    with pytest.raises(ValidationError):
        ReaderOutput(
            filename="report.txt",
            text="",
            chunks=[SourceChunk(index=0, text="Source text")],
            overview="A short overview.",
            sections=[],
            source_references=[SourceChunk(index=0, text="Source text")],
        )


def test_summary_output_valid_construction_and_validation():
    output = SummaryOutput(summary="A concise summary.")

    assert output.summary == "A concise summary."
    with pytest.raises(ValidationError):
        SummaryOutput(summary="")
