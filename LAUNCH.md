# Launch post draft

## X / Twitter

Reading someone else's code is the slowest part of software engineering. So we built the fix.

CodeInsightAI: paste any code, ask anything, get a senior-engineer walkthrough in seconds.

- Runs on any OpenAI-compatible model: OpenAI, Groq, local Ollama
- Primary + fallback models
- Indexes whole GitHub repos into ChromaDB
- Boots with one API key

Built for the Unisys Innovation Program. Open source:
https://github.com/myselfshravan/CodeInsightAI

## LinkedIn

Every engineer loses hours to one question: "what does this code actually do?"

CodeInsightAI answers it in seconds. Paste a snippet or upload a file, ask in plain English, and get a clear, focused explanation of how it works, where it breaks and what to change. Every answer is saved to a history you can reopen in one click.

Under the hood:
- A model-agnostic agent that talks to any OpenAI-compatible API, with a primary code model and an automatic fallback
- A repo indexer that scrapes every file of a GitHub project, embeds it with MiniLM and stores it in ChromaDB for codebase-wide retrieval
- Firestore-backed history that falls back to memory, so it runs anywhere with a single key

Built with Yugesh K for the Unisys Innovation Program 2024 (UIP7222). Code is open:
https://github.com/myselfshravan/CodeInsightAI

#AI #DeveloperTools #LLM #OpenSource
