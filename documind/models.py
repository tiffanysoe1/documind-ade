"""Shared Pydantic data models for document agent workflows."""

from typing import Literal

from pydantic import BaseModel, Field


class SourceChunk(BaseModel):
    """A text chunk with its position in the source document."""

    index: int = Field(ge=0)
    text: str = Field(min_length=1)


class DocumentInput(BaseModel):
    """Extracted source document content supplied to the agent workflow."""

    filename: str = Field(min_length=1)
    content: str = Field(min_length=1)


class ReaderOutput(BaseModel):
    """Reader overview and detected sections with source references."""

    filename: str = Field(min_length=1)
    text: str = Field(min_length=1)
    chunks: list[SourceChunk] = Field(min_length=1)
    overview: str = Field(min_length=1)
    sections: list[str]
    source_references: list[SourceChunk]


class SummaryOutput(BaseModel):
    """Summary agent output for a source document."""

    summary: str = Field(min_length=1)


class FactCheckResult(BaseModel):
    """Deterministic text-match result for one source claim."""

    claim: str = Field(min_length=1)
    status: Literal["supported", "unsupported", "uncertain"]
    evidence: list[str] = Field(default_factory=list)


class DocumentAnalysisOutput(BaseModel):
    """Combined output from the document analysis workflow."""

    reader_output: ReaderOutput
    summary: SummaryOutput
    key_points: list[str]
    fact_checks: list[FactCheckResult]
