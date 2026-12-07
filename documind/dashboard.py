"""Reusable document processing and report export helpers for the dashboard."""

from __future__ import annotations

import json
from os import PathLike
from typing import BinaryIO

from documind.agents.orchestrator import AgentOrchestrator
from documind.models import DocumentAnalysisOutput, DocumentInput
from documind.tools.docx_extractor import extract_docx
from documind.tools.pdf_extractor import extract_pdf
from documind.tools.text_extractor import extract_txt


def _extract_text_upload(source: bytes | bytearray | str | BinaryIO) -> str:
    """Adapt file-like TXT uploads to the existing bytes/string extractor."""
    if hasattr(source, "read"):
        source = source.read()
    return extract_txt(source)


_EXTRACTORS = {
    ".pdf": extract_pdf,
    ".docx": extract_docx,
    ".txt": _extract_text_upload,
}


def process_upload(
    filename: str | PathLike[str],
    source: bytes | bytearray | str | BinaryIO,
    orchestrator: AgentOrchestrator | None = None,
) -> DocumentAnalysisOutput:
    """Extract and analyze an uploaded PDF, DOCX, or TXT document."""
    name = str(filename)
    suffix = name.lower().rsplit(".", 1)[-1] if "." in name else ""
    extractor = _EXTRACTORS.get(f".{suffix}")
    if extractor is None:
        raise ValueError(f"Unsupported file type for '{name}'. Supported formats: PDF, DOCX, and TXT.")

    content = extractor(source)
    if not content or not content.strip():
        raise ValueError(f"The document '{name}' contains no readable text.")

    document = DocumentInput(filename=name, content=content.strip())
    return (orchestrator or AgentOrchestrator()).run(document)


def process_pdf(source: bytes | bytearray | BinaryIO, filename: str = "upload.pdf", orchestrator: AgentOrchestrator | None = None) -> DocumentAnalysisOutput:
    """Process an uploaded PDF document."""
    return process_upload(filename, source, orchestrator)


def process_docx(source: bytes | bytearray | BinaryIO, filename: str = "upload.docx", orchestrator: AgentOrchestrator | None = None) -> DocumentAnalysisOutput:
    """Process an uploaded DOCX document."""
    return process_upload(filename, source, orchestrator)


def process_txt(source: bytes | bytearray | str | BinaryIO, filename: str = "upload.txt", orchestrator: AgentOrchestrator | None = None) -> DocumentAnalysisOutput:
    """Process an uploaded TXT document."""
    return process_upload(filename, source, orchestrator)


def export_json(result: DocumentAnalysisOutput, *, indent: int = 2) -> str:
    """Serialize a complete analysis result as JSON text."""
    if not isinstance(result, DocumentAnalysisOutput):
        raise TypeError("result must be a DocumentAnalysisOutput instance.")
    return json.dumps(result.model_dump(mode="json"), ensure_ascii=False, indent=indent)


def export_txt(result: DocumentAnalysisOutput) -> str:
    """Render a concise, readable plain-text analysis report."""
    if not isinstance(result, DocumentAnalysisOutput):
        raise TypeError("result must be a DocumentAnalysisOutput instance.")

    reader = result.reader_output
    lines = [
        f"Document Analysis: {reader.filename}",
        "=" * (len("Document Analysis: ") + len(reader.filename)),
        "",
        "OVERVIEW",
        reader.overview,
        "",
        "SUMMARY",
        result.summary.summary,
        "",
        "KEY POINTS",
    ]
    lines.extend(f"- {point}" for point in result.key_points)
    lines.extend(["", "FACT CHECKS"])
    for check in result.fact_checks:
        lines.append(f"- [{check.status.upper()}] {check.claim}")
        if check.evidence:
            lines.extend(f"  Evidence: {item}" for item in check.evidence)
    if reader.sections:
        lines.extend(["", "SECTIONS"])
        lines.extend(f"- {section}" for section in reader.sections)
    return "\n".join(lines).rstrip() + "\n"
