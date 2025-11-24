import os
import asyncio

def load_dotenv(path: str = ".env"):
    """Minimal .env loader to populate os.environ for tests."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                # don't overwrite existing env vars
                if k not in os.environ:
                    os.environ[k] = v
    except FileNotFoundError:
        pass

# Load .env to ensure OPENAI_API_KEY and others are available to this process
load_dotenv()

# Ensure we use the async sqlite driver for SQLAlchemy when running tests here.
os.environ["DATABASE_URL"] = os.environ.get("DATABASE_URL", "sqlite+aiosqlite:///pisense.db")

from core.rag_pipeline import get_default_rag
from app.routes.chat import chat_endpoint, ChatRequest
from data.db import async_session, init_db
from eval.offline_eval_runner import run_offline_eval


async def main():
    print('Initializing DB...')
    await init_db()

    rag = get_default_rag()
    print('Indexing sample documents...')
    await rag.index_document('doc1', 'The Los Angeles Dodgers won the 2020 World Series.')
    await rag.index_document('doc2', 'The New York Yankees have many titles.')

    async with async_session() as session:
        print('Calling chat endpoint...')
        req = ChatRequest(user_id='test_user', query='Who won the 2020 World Series?', top_k=4)
        resp = await chat_endpoint(req, session=session)
        print('\nCHAT RESPONSE:\n', resp)

    print('\nRunning offline evaluation...')
    eval_res = await run_offline_eval(2)
    print('\nEVAL RESULTS:\n', eval_res)

    print('\nDumping DB rows (up to 10 each):')
    # import sqlite3 here so we don't load the sync sqlite driver before SQLAlchemy async init
    import sqlite3
    conn = sqlite3.connect('pisense.db')
    cur = conn.cursor()
    for t in ['conversation_logs', 'retrieval_logs', 'safety_logs', 'eval_scores']:
        try:
            rows = cur.execute(f"SELECT * FROM {t} ORDER BY created_at DESC LIMIT 10").fetchall()
            print('\nTABLE', t)
            for r in rows:
                print(r)
        except Exception as e:
            print('ERROR reading', t, e)
    conn.close()


if __name__ == '__main__':
    asyncio.run(main())
