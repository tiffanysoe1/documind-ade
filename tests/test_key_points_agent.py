"""Focused tests for the deterministic Key Points Agent."""

import pytest

from documind.agents.key_points_agent import KeyPointsAgent
from documind.models import ReaderOutput, SourceChunk


SOURCE = " ".join(
    [
        "The garden opened in spring.",
        "Volunteers planted native flowers.",
        "The site includes three walking paths.",
        "A rainwater tank supplies the beds.",
        "The garden hosts weekly workshops.",
        "Local schools visit each month.",
        "The project employs two coordinators.",
    ]
)


def make_reader_output(text: str = SOURCE) -> ReaderOutput:
    return ReaderOutput(
        filename="garden.txt",
        text=text,
        chunks=[SourceChunk(index=0, text=text or "empty")],
        overview="The garden opened in spring. Volunteers planted native flowers.",
        sections=[],
        source_references=[SourceChunk(index=0, text=text or "empty")],
    )


def test_agent_accepts_valid_reader_output():
    points = KeyPointsAgent().run(make_reader_output())

    assert points


def test_agent_returns_list_of_strings():
    points = KeyPointsAgent().run(make_reader_output())

    assert isinstance(points, list)
    assert all(isinstance(point, str) for point in points)


def test_agent_returns_at_most_five_points():
    points = KeyPointsAgent().run(make_reader_output())

    assert len(points) <= 5


def test_points_are_non_empty_and_from_original_document():
    points = KeyPointsAgent().run(make_reader_output())

    assert points
    assert all(point.strip() and point in SOURCE for point in points)


def test_points_preserve_source_order():
    points = KeyPointsAgent().run(make_reader_output())
    source_positions = [SOURCE.index(point) for point in points]

    assert source_positions == sorted(source_positions)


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
        KeyPointsAgent().run(reader_output)
