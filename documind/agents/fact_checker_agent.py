"""Conservative deterministic text matching for extracted claims.

This MVP reports textual overlap only. It cannot establish whether a source
statement is true, detect paraphrases reliably, or resolve conflicting evidence.
"""

import re

from documind.models import FactCheckResult, ReaderOutput


class FactCheckerAgent:
    """Compare key point wording with sentences in the original document."""

    _word = re.compile(r"[a-z0-9]+")
    _sentence = re.compile(r"(?<=[.!?])\s+|\n+")
    _stop_words = {
        "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
        "in", "is", "it", "of", "on", "or", "that", "the", "this", "to",
        "was", "were", "with",
    }

    @classmethod
    def _tokens(cls, text: str) -> list[str]:
        return cls._word.findall(text.lower())

    def run(
        self, key_points: list[str], reader_output: ReaderOutput
    ) -> list[FactCheckResult]:
        """Check claims against source sentences without outside information.

        Exact contiguous token matches are supported. Partial substantive overlap
        is uncertain; no substantive overlap is unsupported (meaning no matching
        evidence was found, not that the claim has been disproved).
        """
        source = reader_output.text
        if not source or not source.strip():
            raise ValueError("Reader output contains no readable source text.")

        sentences = [
            sentence.strip()
            for sentence in self._sentence.split(source)
            if sentence.strip()
        ]
        tokenized_sentences = [self._tokens(sentence) for sentence in sentences]
        results: list[FactCheckResult] = []

        for claim in key_points:
            claim_tokens = self._tokens(claim)
            substantive = [
                token for token in claim_tokens if token not in self._stop_words
            ]
            if not substantive:
                results.append(
                    FactCheckResult(claim=claim, status="uncertain", evidence=[])
                )
                continue

            exact_evidence = []
            for sentence, tokens in zip(sentences, tokenized_sentences):
                width = len(claim_tokens)
                if width and any(
                    tokens[index : index + width] == claim_tokens
                    for index in range(len(tokens) - width + 1)
                ):
                    exact_evidence.append(sentence)

            if exact_evidence:
                results.append(
                    FactCheckResult(
                        claim=claim, status="supported", evidence=exact_evidence
                    )
                )
                continue

            best_match: tuple[float, str] | None = None
            claim_set = set(substantive)
            for sentence, tokens in zip(sentences, tokenized_sentences):
                sentence_set = {token for token in tokens if token not in self._stop_words}
                overlap = claim_set & sentence_set
                if overlap:
                    score = len(overlap) / len(claim_set)
                    if best_match is None or score > best_match[0]:
                        best_match = (score, sentence)

            if best_match and best_match[0] >= 0.5:
                results.append(
                    FactCheckResult(
                        claim=claim,
                        status="uncertain",
                        evidence=[best_match[1]],
                    )
                )
            else:
                results.append(
                    FactCheckResult(claim=claim, status="unsupported", evidence=[])
                )

        return results
