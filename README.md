# Website LLM Copilot

> **Note:** This is an independent implementation of the idea. It is not the code written during the N+One internship.

An embeddable chat copilot for a website: a FastAPI backend answers visitors' questions from the site's own content using retrieval + an LLM, and a one-line JavaScript widget adds the chat box to any page.

## Problem statement
Visitors cannot always find information on a website, and a generic chatbot invents answers. The assistant must answer only from the site's content and be easy to integrate.

## Objectives
- Expose a validated `/api/chat` endpoint.
- Ground answers in Markdown content of the site.
- Provide a drop-in widget (`widget.js`).
- Restrict CORS origins and limit input size.

## Technologies used
Python, FastAPI, Pydantic, scikit-learn, Anthropic API (optional), vanilla JavaScript, pytest

## System architecture
```
browser (widget.js) ──POST /api/chat──► FastAPI ──► retriever (TF-IDF over site_content/*.md) ──► LLM / extractive fallback
                    ◄──── JSON {answer, sources} ──────────────────────────────────────────────┘
```

## Implementation methodology
Site pages live as Markdown in `site_content/`. They are chunked at start-up and indexed. Requests are validated by Pydantic (1-500 characters). The widget renders answers with `textContent` to prevent HTML injection.

## Algorithms explained
- TF-IDF retrieval + cosine similarity.
- Grounded prompt with a refusal rule when the context lacks the answer.

## Installation guide
```bash
git clone https://github.com/Bouafi-hamza1/website-llm-copilot.git
cd website-llm-copilot
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Secrets are read from environment variables only (see `.env.example`); no key is stored in the code.

## How to run
```bash
cp .env.example .env            # set ANTHROPIC_API_KEY to enable the LLM (optional)
uvicorn app.main:app --reload   # open http://localhost:8000 for the demo page
```
Embed on any page: `<script src="https://YOUR_HOST/widget.js" data-api="https://YOUR_HOST"></script>` and add the page origin to `ALLOWED_ORIGINS`.

Run the tests with `python -m pytest -q`.

## Results and evaluation
4 API tests pass (health, grounded answer, input validation, widget served).

## Future improvements
Streaming responses, conversation memory, per-IP rate limiting, dense embeddings, analytics on unanswered questions.
