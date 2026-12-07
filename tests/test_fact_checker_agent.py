"""Focused tests for deterministic fact checking against source text."""

import pytest

from documind.agents.fact_checker_agent import FactCheckerAgent
from documind.models import FactCheckResult, ReaderOutput, SourceChunk


SOURCE = (
    "The library opened in 2018. "
    "The coastal town opened a marine research center in 2020. "
    "The facility employs twelve researchers."
)


def make_reader_output(text: str = SOURCE) -> ReaderOutput:
    reference = text or "empty"
    return ReaderOutput(
        filename="town-report.txt",
        text=text,
        chunks=[SourceChunk(index=0, text=reference)],
        overview="The library opened in 2018.",
        sections=[],
        source_references=[SourceChunk(index=0, text=reference)],
    )


def test_agent_accepts_claims_and_reader_output():
    claims = ["The library opened in 2018."]

    results = FactCheckerAgent().run(claims, make_reader_output())

    assert len(results) == 1


def test_agent_returns_structured_fact_check_results():
    results = FactCheckerAgent().run(
        ["The library opened in 2018."], make_reader_output()
    )

    assert all(isinstance(result, FactCheckResult) for result in results)


def test_exact_matching_claim_is_supported():
    result = FactCheckerAgent().run(
        ["The library opened in 2018."], make_reader_output()
    )[0]

    assert result.status == "supported"


def test_partial_overlap_is_uncertain():
    claim = "The town opened a research center in 2020."

    result = FactCheckerAgent().run([claim], make_reader_output())[0]

    assert result.status == "uncertain"
    assert result.evidence == [
        "The coastal town opened a marine research center in 2020."
    ]


def test_claim_without_meaningful_evidence_is_unsupported():
    result = FactCheckerAgent().run(
        ["The city operates an airport."], make_reader_output()
    )[0]

    assert result.status == "unsupported"
    assert result.evidence == []


def test_evidence_is_copied_from_original_document():
    results = FactCheckerAgent().run(
        ["The town opened a research center in 2020."], make_reader_output()
    )

    assert results[0].evidence
    assert all(evidence in SOURCE for evidence in results[0].evidence)


def test_original_claim_is_preserved():
    claim = "The library opened in 2018!"

    result = FactCheckerAgent().run([claim], make_reader_output())[0]

    assert result.claim == claim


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
        FactCheckerAgent().run(["Any claim."], reader_output)
