"""Focused tests for the complete local document analysis workflow."""

import pytest

from documind.agents.orchestrator import AgentOrchestrator
from documind.models import (
    DocumentAnalysisOutput,
    DocumentInput,
    FactCheckResult,
    SummaryOutput,
)


def test_orchestrator_runs_all_agents_and_returns_combined_result():
    document = DocumentInput(
        filename="community-garden.txt",
        content=(
            "# Community Garden\n"
            "The garden opened in 2021. Volunteers grow vegetables and herbs. "
            "The site hosts monthly workshops."
        ),
    )

    result = AgentOrchestrator().run(document)

    assert isinstance(result, DocumentAnalysisOutput)
    assert result.reader_output.filename == document.filename
    assert result.reader_output.text == document.content
    assert isinstance(result.summary, SummaryOutput)
    assert result.summary.summary
    assert result.key_points
    assert all(isinstance(point, str) for point in result.key_points)
    assert len(result.fact_checks) == len(result.key_points)
    assert all(isinstance(check, FactCheckResult) for check in result.fact_checks)
    assert [check.claim for check in result.fact_checks] == result.key_points


def test_orchestrator_rejects_whitespace_only_document_content():
    document = DocumentInput(filename="blank.txt", content="  \n\t")

    with pytest.raises(ValueError, match="content must not be empty"):
        AgentOrchestrator().run(document)


def test_orchestrator_rejects_invalid_document_input_type():
    with pytest.raises(TypeError, match="DocumentInput"):
        AgentOrchestrator().run("raw text")
