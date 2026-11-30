"""Answer generation: LLM when ANTHROPIC_API_KEY is set, extractive fallback otherwise."""
from __future__ import annotations

import os

from .retriever import Passage

SYSTEM = ("Answer ONLY from the provided context. If the context does not contain the answer, "
          "say you do not know. Cite sources as [source].")


def build_prompt(question: str, passages: list[Passage]) -> str:
    ctx = "\n\n".join(f"[{p.source}] {p.text}" for p in passages)
    return f"Context:\n{ctx}\n\nQuestion: {question}"


def generate(question: str, passages: list[Passage]) -> str:
    if not passages:
        return "I do not know: no relevant passage was found in the knowledge base."
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        top = passages[0]
        return f"(extractive mode, no LLM configured) Most relevant passage [{top.source}]: {top.text}"
    import anthropic  # lazy import: the package works without it

    client = anthropic.Anthropic(api_key=key)
    resp = client.messages.create(
        model=os.getenv("RAG_MODEL", "claude-sonnet-4-6"),
        max_tokens=600,
        system=SYSTEM,
        messages=[{"role": "user", "content": build_prompt(question, passages)}],
    )
    return "".join(b.text for b in resp.content if b.type == "text")
