"""A small deterministic reader for extracted document text."""

import re

from documind.models import DocumentInput, ReaderOutput, SourceChunk
from documind.tools.text_chunker import chunk_text


class ReaderAgent:
    """Create a short overview and detect straightforward section headings."""

    _heading = re.compile(r"^(?:#{1,6}\s+|\d+(?:\.\d+)*[.)]?\s+)(.+?)\s*$")

    def run(self, document: DocumentInput) -> ReaderOutput:
        """Read a document and return its overview, headings, and source chunks."""
        source = document.content
        if not source.strip():
            raise ValueError("Document content must not be empty.")

        lines = source.splitlines()
        sections: list[str] = []
        body_lines: list[str] = []
        for line in lines:
            stripped = line.strip()
            match = self._heading.match(stripped)
            if match:
                sections.append(match.group(1).strip())
            elif stripped.isupper() and len(stripped.split()) <= 10 and any(c.isalpha() for c in stripped):
                sections.append(stripped)
            elif stripped:
                body_lines.append(stripped)

        overview_source = " ".join(body_lines) or " ".join(sections)
        sentences = re.split(r"(?<=[.!?])\s+", overview_source)
        overview = " ".join(sentences[:2]).strip()[:300]
        if not overview:
            overview = "Document contains no readable text."

        chunks = [
            SourceChunk(index=index, text=chunk)
            for index, chunk in enumerate(chunk_text(source))
        ]
        return ReaderOutput(
            filename=document.filename,
            text=source,
            chunks=chunks,
            overview=overview,
            sections=sections,
            source_references=chunks,
        )
