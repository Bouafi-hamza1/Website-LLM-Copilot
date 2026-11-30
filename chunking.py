"""Word-based sliding-window chunking."""
from __future__ import annotations


def chunk_text(text: str, size: int = 120, overlap: int = 30) -> list[str]:
    """Split text into chunks of `size` words with `overlap` shared words."""
    if size <= 0:
        raise ValueError("size must be positive")
    if not 0 <= overlap < size:
        raise ValueError("overlap must be in [0, size)")
    words = text.split()
    if not words:
        return []
    step = size - overlap
    chunks = []
    for start in range(0, len(words), step):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            break
    return chunks
