from __future__ import annotations

from pathlib import Path

from .chunking import chunk_text
from .generator import generate
from .retriever import Passage, TfidfRetriever

SUPPORTED = {".txt", ".md"}


class RAGPipeline:
    def __init__(self, chunk_size: int = 120, overlap: int = 30, k: int = 3) -> None:
        self.chunk_size, self.overlap, self.k = chunk_size, overlap, k
        self.retriever = TfidfRetriever()

    def ingest_dir(self, folder: str | Path) -> int:
        folder = Path(folder)
        if not folder.is_dir():
            raise FileNotFoundError(f"Not a directory: {folder}")
        passages: list[Passage] = []
        for f in sorted(folder.rglob("*")):
            if f.suffix.lower() in SUPPORTED:
                text = f.read_text(encoding="utf-8", errors="ignore")
                passages += [Passage(c, f.name) for c in chunk_text(text, self.chunk_size, self.overlap)]
        self.retriever.fit(passages)
        return len(passages)

    def ask(self, question: str) -> dict:
        hits = self.retriever.search(question, self.k)
        return {"answer": generate(question, hits),
                "sources": [{"source": p.source, "score": round(p.score, 4)} for p in hits]}
