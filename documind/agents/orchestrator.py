"""Coordinate the local document analysis agents into one workflow."""

from documind.agents.fact_checker_agent import FactCheckerAgent
from documind.agents.key_points_agent import KeyPointsAgent
from documind.agents.reader_agent import ReaderAgent
from documind.agents.summarizer_agent import SummarizerAgent
from documind.models import DocumentAnalysisOutput, DocumentInput


class AgentOrchestrator:
    """Run reader, summary, key point, and fact-check steps in sequence."""

    def __init__(self) -> None:
        self.reader = ReaderAgent()
        self.summarizer = SummarizerAgent()
        self.key_points_agent = KeyPointsAgent()
        self.fact_checker = FactCheckerAgent()

    def run(self, document: DocumentInput) -> DocumentAnalysisOutput:
        """Analyze one extracted document using the existing local agents."""
        if not isinstance(document, DocumentInput):
            raise TypeError("document must be a DocumentInput instance.")

        reader_output = self.reader.run(document)
        summary = self.summarizer.run(reader_output)
        key_points = self.key_points_agent.run(reader_output)
        fact_checks = self.fact_checker.run(key_points, reader_output)

        return DocumentAnalysisOutput(
            reader_output=reader_output,
            summary=summary,
            key_points=key_points,
            fact_checks=fact_checks,
        )
