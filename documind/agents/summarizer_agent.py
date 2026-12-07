"""Deterministic extractive summarization for Reader Agent output."""

import re

from documind.models import ReaderOutput, SummaryOutput


class SummarizerAgent:
    """Select source sentences guided by the Reader Agent overview."""

    _heading = re.compile(r"^(?:#{1,6}\s+|\d+(?:\.\d+)*[.)]?\s+).+$")
    _word = re.compile(r"[A-Za-z0-9']+")

    def run(self, reader_output: ReaderOutput) -> SummaryOutput:
        """Return up to three source sentences guided by the extracted overview."""
        source = reader_output.text
        if not source or not source.strip():
            raise ValueError("Reader output contains no readable source text.")

        body_lines = [
            line.strip()
            for line in source.splitlines()
            if line.strip()
            and not self._heading.match(line.strip())
            and not (
                line.strip().isupper()
                and len(line.split()) <= 10
                and any(char.isalpha() for char in line)
            )
        ]
        source_body = " ".join(body_lines)
        sentences = [
            sentence.strip()
            for sentence in re.split(r"(?<=[.!?])\s+", source_body)
            if sentence.strip()
        ]
        if not sentences:
            raise ValueError("Reader output contains no summarizable source text.")

        overview_words = {
            word.lower() for word in self._word.findall(reader_output.overview)
        }
        scored = []
        for index, sentence in enumerate(sentences):
            words = {word.lower() for word in self._word.findall(sentence)}
            score = len(words & overview_words) / max(len(words), 1)
            scored.append((score, index))

        selected_indexes = {
            index
            for _, index in sorted(scored, key=lambda item: (-item[0], item[1]))[:3]
        }
        summary = " ".join(
            sentence for index, sentence in enumerate(sentences) if index in selected_indexes
        )
        return SummaryOutput(summary=summary)
