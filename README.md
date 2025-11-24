# PiSense Backend

PiSense is a modular backend for running, evaluating, and improving conversational agents with retrieval and safety controls.

Quickstart

1. Create a Python virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate
pip install -r requirements.txt
```

2. Configure environment variables

- Copy `.env.example` to `.env` and update values. Important variables:

  - `DATABASE_URL` (default uses SQLite: `sqlite+aiosqlite:///./pisense.db`)
  - `OPENAI_API_KEY` (optional — when present the backend will call OpenAI for generation)
  - `OPENAI_MODEL` (e.g. `text-davinci-003`)
  - `PISENSE_MODEL` (fallback local HF model identifier, e.g. `distilgpt2`)
  - `EMBED_MODEL` (sentence-transformers model, default `sentence-transformers/all-MiniLM-L6-v2`)

  Note: if `OPENAI_API_KEY` is set the app will prefer OpenAI. If not, it attempts a local Hugging Face model which must be available or will fail gracefully and log an error in the response metadata.

3. Initialize the database (development)

```powershell
python -c "import asyncio, data.db as db; asyncio.run(db.init_db())"
```

For production use Postgres and Alembic migrations (see below).

4. Start the server

```powershell
# development (auto-reload can restart on file changes)
uvicorn app.main:app --reload --port 8000

# stable run (recommended for production-like testing)
.\.venv\Scripts\uvicorn.exe app.main:app --port 8000
```

API examples

- Index a document (admin):

```bash
curl -X POST "http://127.0.0.1:8000/admin/index" -H "Content-Type: application/json" \
	-d '{"doc_id":"doc1","text":"The Los Angeles Dodgers won the 2020 World Series."}'
```

- Chat:

```bash
curl -X POST "http://127.0.0.1:8000/chat/" -H "Content-Type: application/json" \
	-d '{"user_id":"u1","query":"Who won the 2020 World Series?","top_k":4}'
```

Project layout

- `app/` — FastAPI app and routers (`/chat`, `/eval`, `/admin`)
- `core/` — LLM client, RAG pipeline, safety filters, prompt builder
- `data/` — SQLAlchemy models and async DB session
- `eval/` — evaluation metrics and offline runner

Database migrations (Alembic)

Alembic is initialized in `alembic/`. Recommended workflow:

```powershell
# set a sync DATABASE_URL for alembic (sqlite example)
$env:DATABASE_URL='sqlite:///pisense.db'
.\.venv\Scripts\python.exe -m alembic revision --autogenerate -m "describe change"
.\.venv\Scripts\python.exe -m alembic upgrade head
```

Notes & troubleshooting

- If the LLM returns an empty `text` field, check `.env`:
  - If you want OpenAI, set `OPENAI_API_KEY`.
  - If you want local HF models, set `PISENSE_MODEL` to a valid model id (e.g. `distilgpt2`) or local model path.
- The current RAG implementation uses an in-memory vector store for prototyping. For production replace with Qdrant or pgvector and adapt `core/rag_pipeline.py`.
- All chat calls are logged to the DB (`conversation_logs`, `retrieval_logs`, `safety_logs`) for offline analysis.

Testing and utilities

- Run a built-in in-process test (indexes sample docs, calls chat, runs eval, prints DB rows):

```powershell
.\.venv\Scripts\python.exe test_run.py
```

- Run the offline evaluator directly:

```powershell
.\.venv\Scripts\python.exe -c "import asyncio; from eval.offline_eval_runner import run_offline_eval; print(asyncio.run(run_offline_eval(5)))"
```

Next steps

- Replace in-memory vector store with a persistent vector DB (Qdrant/pgvector).
- Integrate vLLM or GPU-accelerated inference for local models.
- Add Alembic migrations to CI to keep DB schema consistent.

If you'd like, I can scaffold an Alembic migration document (done) and/or switch the default `PISENSE_MODEL` to `distilgpt2` so the local fallback produces non-empty outputs for quick demos.
