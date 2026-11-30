"""TF-IDF retriever (sparse, dependency-light, fully reproducible)."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel


@dataclass
class Passage:
    text: str
    source: str
    score: float = 0.0


class TfidfRetriever:
    def __init__(self) -> None:
        self._vec = TfidfVectorizer(lowercase=True, strip_accents="unicode",
                                    ngram_range=(1, 2), sublinear_tf=True)
        self._passages: list[Passage] = []
        self._matrix = None

    def __len__(self) -> int:
        return len(self._passages)

    def fit(self, passages: list[Passage]) -> None:
        if not passages:
            raise ValueError("Cannot index an empty corpus")
        self._passages = passages
        self._matrix = self._vec.fit_transform([p.text for p in passages])

    def search(self, query: str, k: int = 3) -> list[Passage]:
        if self._matrix is None:
            raise RuntimeError("Index is empty: call fit() first")
        if not query.strip():
            raise ValueError("Empty query")
        scores = linear_kernel(self._vec.transform([query]), self._matrix).ravel()
        top = np.argsort(-scores)[:k]
        return [Passage(self._passages[i].text, self._passages[i].source, float(scores[i]))
                for i in top if scores[i] > 0]
