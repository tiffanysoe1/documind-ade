"""Focused tests for the deterministic Summarizer Agent."""

import pytest

from documind.agents.summarizer_agent import SummarizerAgent
from documind.models import ReaderOutput, SourceChunk, SummaryOutput


SOURCE = (
    "The solar observatory opened in 2020. "
    "It studies distant stars using a new telescope. "
    "The team publishes annual findings."
)


def make_reader_output(text: str = SOURCE) -> ReaderOutput:
    return ReaderOutput(
        filename="observatory.txt",
        text=text,
        chunks=[SourceChunk(index=0, text=text or "empty")],
        overview="The solar observatory opened in 2020. It studies distant stars.",
        sections=[],
        source_references=[SourceChunk(index=0, text=text or "empty")],
    )


def test_agent_accepts_valid_reader_output():
    reader_output = make_reader_output()

    result = SummarizerAgent().run(reader_output)

    assert result.summary


def test_agent_returns_valid_summary_output():
    result = SummarizerAgent().run(make_reader_output())

    assert isinstance(result, SummaryOutput)


def test_summary_is_non_empty():
    result = SummarizerAgent().run(make_reader_output())

    assert result.summary.strip()


def test_summary_includes_information_from_original_document():
    result = SummarizerAgent().run(make_reader_output())

    assert "solar observatory opened in 2020" in result.summary


def test_summary_does_not_invent_information():
    result = SummarizerAgent().run(make_reader_output())
    source_sentences = {
        sentence.strip().removesuffix(".")
        for sentence in SOURCE.split(". ")
    }
    summary_sentences = {
        sentence.strip()
        for sentence in result.summary.removesuffix(".").split(". ")
    }

    assert summary_sentences <= source_sentences
    assert "discovered life on Mars" not in result.summary


@pytest.mark.parametrize("text", ["", "   \n\t"])
def test_empty_or_whitespace_source_raises_clear_value_error(text):
    reader_output = ReaderOutput.model_construct(
        filename="empty.txt",
        text=text,
        chunks=[],
        overview="Empty overview",
        sections=[],
        source_references=[],
    )

    with pytest.raises(ValueError, match="no readable source text"):
        SummarizerAgent().run(reader_output)
