"""Split text into ordered, optionally overlapping character chunks."""


def chunk_text(text: str, chunk_size: int = 2000, overlap: int = 0) -> list[str]:
    """Split text by character count without changing source order.

    Overlap repeats the final ``overlap`` characters of a chunk at the start
    of the next chunk. Whitespace-only pieces are omitted.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be non-negative and smaller than chunk_size.")
    if not text:
        return []

    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end]
        if chunk.strip():
            chunks.append(chunk)
        if end == len(text):
            break
        start = end - overlap
    return chunks
