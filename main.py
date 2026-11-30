"""FastAPI backend of an embeddable website copilot grounded in the site own content."""
from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from rag import RAGPipeline

ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = Path(os.getenv("SITE_CONTENT_DIR", ROOT / "site_content"))
ORIGINS = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:8000").split(",") if o.strip()]
MAX_LEN = 500

app = FastAPI(title="Website LLM Copilot", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=ORIGINS, allow_methods=["POST", "GET"], allow_headers=["*"])

rag = RAGPipeline(chunk_size=80, overlap=20, k=3)
rag.ingest_dir(CONTENT_DIR)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=MAX_LEN)


class ChatResponse(BaseModel):
    answer: str
    sources: list[dict]


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "chunks": len(rag.retriever)}


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    if not req.message.strip():
        return ChatResponse(answer="Please type a question.", sources=[])
    return ChatResponse(**rag.ask(req.message))


app.mount("/", StaticFiles(directory=ROOT / "static", html=True), name="static")
