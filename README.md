# Thoth Chat Service

A standalone version of the chat endpoint pulled out of `AI_assistant_RAGbased`.
Only what the chat path needs — no auth, no product/offers/bestseller/trending/
comparison/recommendation/review routes, no multi-route classifier.

## What it does

`POST /chat/` with `{ "session_id": "...", "message": "..." }`:

1. Retrieves context from a Chroma vector store (if populated) and a keyword
   match against the `products` table.
2. If context is found → answers the question grounded in that context.
3. If no context is found (query is outside your store data) → falls back to
   the LLM's general knowledge, and tells the user the answer isn't based on
   store data.
4. Every turn is saved to `chat_histories` and replayed as short-term memory
   on the next message in the same `session_id`.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in DATABASE_URL and GOOGLE_API_KEY
python create_tables.py         # creates products + chat_histories tables
python vector_store/ingest.py   # optional: sync products into Chroma
uvicorn app:app --reload
```

Get a free `GOOGLE_API_KEY` from [Google AI Studio](https://aistudio.google.com/apikey) — no
credit card required. The service uses `gemini-2.5-flash` for chat and
`text-embedding-004` for embeddings, both of which have a free rate-limited tier.
Change either via the `CHAT_MODEL` / `EMBEDDING_MODEL` env vars.

## Notes

- `products` table schema matches the original project's `Product` model —
  point `DATABASE_URL` at the same MySQL DB (or a copy of it) if you want
  the RAG context to have something to match against.
- No `products` rows and no populated Chroma dir just means every query goes
  straight to the general-knowledge fallback — the endpoint still works.
- Auth was intentionally dropped. If you need it back, lift `auth/security.py`
  and the `auth` route from the original repo and add a `Depends(get_current_user)`
  to `routes/chat.py`.
