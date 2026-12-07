"""Tests for dashboard document processing and exports."""

from io import BytesIO
import json

import pytest

from documind.dashboard import export_json, export_txt, process_upload
from documind.models import DocumentAnalysisOutput, DocumentInput, FactCheckResult, ReaderOutput, SourceChunk, SummaryOutput


class RecordingOrchestrator:
    def __init__(self):
        self.document = None

    def run(self, document):
        self.document = document
        chunk = SourceChunk(index=0, text=document.content)
        return DocumentAnalysisOutput(
            reader_output=ReaderOutput(
                filename=document.filename,
                text=document.content,
                chunks=[chunk],
                overview="A clear overview.",
                sections=["Overview"],
                source_references=[chunk],
            ),
            summary=SummaryOutput(summary="A short summary."),
            key_points=["First point."],
            fact_checks=[FactCheckResult(claim="First point.", status="supported", evidence=["Source evidence."])],
        )


@pytest.mark.parametrize(("filename", "content"), [
    ("report.pdf", b"PDF bytes"),
    ("report.docx", BytesIO(b"DOCX bytes")),
    ("report.txt", BytesIO(b"TXT content")),
])
def test_process_upload_extracts_each_supported_format(monkeypatch, filename, content):
    import documind.dashboard as dashboard
    expected = "Extracted " + filename.rsplit(".", 1)[1].upper()
    calls = []
    def extract(source):
        calls.append(source)
        return expected
    monkeypatch.setitem(dashboard._EXTRACTORS, "." + filename.rsplit(".", 1)[1], extract)
    orchestrator = RecordingOrchestrator()

    result = process_upload(filename, content, orchestrator)

    assert isinstance(result, DocumentAnalysisOutput)
    assert calls == [content]
    assert isinstance(orchestrator.document, DocumentInput)
    assert orchestrator.document.filename == filename
    assert orchestrator.document.content == expected


def test_process_upload_runs_stage7_orchestrator(monkeypatch):
    import documind.dashboard as dashboard
    monkeypatch.setitem(dashboard._EXTRACTORS, ".txt", lambda _source: "The source text.")
    seen = []
    class FakeOrchestrator:
        def run(self, document):
            seen.append(document)
            return RecordingOrchestrator().run(document)
    monkeypatch.setattr(dashboard, "AgentOrchestrator", FakeOrchestrator)

    result = process_upload("notes.txt", b"source")

    assert isinstance(result, DocumentAnalysisOutput)
    assert seen[0].content == "The source text."


def test_process_upload_rejects_unsupported_file_type():
    with pytest.raises(ValueError, match="Unsupported file type"):
        process_upload("archive.zip", b"bytes", RecordingOrchestrator())


@pytest.mark.parametrize("content", [b"", "  \n", "\t"])
def test_process_upload_rejects_empty_document(monkeypatch, content):
    import documind.dashboard as dashboard
    monkeypatch.setitem(dashboard._EXTRACTORS, ".txt", lambda _source: content)
    with pytest.raises(ValueError, match="empty|no readable text"):
        process_upload("blank.txt", content, RecordingOrchestrator())


def test_export_json_contains_complete_serializable_result():
    result = RecordingOrchestrator().run(DocumentInput(filename="notes.txt", content="Some text."))

    payload = json.loads(export_json(result))

    assert payload["reader_output"]["filename"] == "notes.txt"
    assert payload["summary"]["summary"] == "A short summary."
    assert payload["fact_checks"][0]["status"] == "supported"


def test_export_txt_is_readable_and_includes_analysis_sections():
    result = RecordingOrchestrator().run(DocumentInput(filename="notes.txt", content="Some text."))

    report = export_txt(result)

    assert "Document Analysis: notes.txt" in report
    assert "OVERVIEW\nA clear overview." in report
    assert "SUMMARY\nA short summary." in report
    assert "- First point." in report
    assert "[SUPPORTED] First point." in report
    assert "Evidence: Source evidence." in report
