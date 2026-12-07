"""Deterministic extractive key point selection."""

import re

from documind.models import ReaderOutput


class KeyPointsAgent:
    """Select concise source sentences guided by the Reader overview."""

    _heading = re.compile(r"^(?:#{1,6}\s+|\d+(?:\.\d+)*[.)]?\s+).+$")
    _word = re.compile(r"[A-Za-z0-9']+")

    def run(self, reader_output: ReaderOutput) -> list[str]:
        """Return up to five informative sentences copied from the source."""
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
        body = " ".join(body_lines)
        sentences = [
            sentence.strip()
            for sentence in re.split(r"(?<=[.!?])\s+", body)
            if sentence.strip()
        ]
        if not sentences:
            raise ValueError("Reader output contains no key point source text.")

        overview_words = {
            word.lower() for word in self._word.findall(reader_output.overview)
        }
        ranked: list[tuple[float, int, str]] = []
        for index, sentence in enumerate(sentences):
            words = {word.lower() for word in self._word.findall(sentence)}
            if not words:
                continue
            overview_relevance = len(words & overview_words) / len(words)
            concise_score = min(len(words), 20) / 20
            ranked.append((overview_relevance + concise_score, index, sentence))

        chosen = sorted(ranked, key=lambda item: (-item[0], item[1]))[:5]
        return [sentence for _, _, sentence in sorted(chosen, key=lambda item: item[1])]
