# CodeInsightAI

**Paste any code, ask anything, get a senior engineer's explanation in seconds.**

CodeInsightAI is an AI code-comprehension assistant. Drop in a snippet or upload a file, ask "how does this work?", "where's the bug?" or "what would break if I change this?", and it answers with a focused, readable walkthrough. Every Q&A is saved to a session history you can reopen with one click. Built for the Unisys Innovation Program 2024 ([UIP7222](https://idea.unisys.com/UIP7222)): *AI-Assisted Development Tools for Enhanced Productivity and Project Comprehension*.

## Why it's cool

- **Model-agnostic.** Talks to any OpenAI-compatible endpoint: OpenAI, Groq, Together, a local Ollama or vLLM box. Swap models with one secret, no code change.
- **Primary + fallback.** A primary code model with an automatic backup model via a context-managed client.
- **Zero-setup history.** Q&A history persists to Firestore when configured, and falls back to an in-memory store when it isn't, so the app boots with just an API key.
- **Whole-repo indexing.** `embd.py` pulls every file from a GitHub repo, embeds it with `all-MiniLM-L6-v2` and stores it in ChromaDB: the retrieval layer for asking questions across a whole codebase.
- **Safe by construction.** Structured JSON summaries are parsed with `json.loads` plus a truncation repair, never `eval`.

## How it works

```mermaid
flowchart LR
    U[You: code + question] --> UI[Streamlit UI<br/>app.py]
    UI --> P[Prompt builder]
    P --> A[OpenAIChatAgent<br/>interface.py]
    A -->|primary| M1[Code model<br/>any OpenAI-compatible API]
    A -.->|fallback| M2[Backup model]
    M1 --> UI
    UI --> H[(History<br/>Firestore or in-memory<br/>api.py)]
    G[GitHub repo] --> E[embd.py<br/>scrape + MiniLM embeddings] --> C[(ChromaDB)]
```

## Quickstart

```bash
git clone https://github.com/myselfshravan/CodeInsightAI.git && cd CodeInsightAI
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # add your OPENAI_API_KEY
streamlit run app.py
```

Point it at another provider by setting `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL` in `secrets.toml`.

Index a whole repo into ChromaDB:

```bash
pip install -r requirements-indexer.txt
python embd.py https://github.com/<owner>/<repo>
```

Run the checks:

```bash
pip install -r requirements-dev.txt
ruff check . && pytest -q
```

## Tech stack

Python, Streamlit, OpenAI Python SDK (any OpenAI-compatible backend), Pydantic, Firebase Firestore, ChromaDB, Sentence-Transformers, BeautifulSoup.

## Team

Built by [Shravan Revanna](https://github.com/myselfshravan) and [Yugesh K](https://github.com/yugzz) for the Unisys Innovation Program 2024. Design doc: [Google Doc](https://docs.google.com/document/d/e/2PACX-1vTP8920Cysi5rTDci8vADA30x3l52xzXZnGFLd6C6xyswWuN_kXs5-RZz3XXHpW4FucxJFbQrcAuMUy/pub).
