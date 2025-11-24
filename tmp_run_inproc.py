import asyncio
from core.rag_pipeline import get_default_rag
from app.routes.chat import chat_endpoint, ChatRequest
from data.db import async_session, init_db
import sqlite3


async def main():
    # ensure DB
    try:
        await init_db()
    except Exception as e:
        print('init_db error:', e)
    rag = get_default_rag()
    await rag.index_document('doc1', 'Dodgers won the 2020 World Series.')
    async with async_session() as session:
        req = ChatRequest(user_id='u1', query='Who won the 2020 World Series?', top_k=4)
        resp = await chat_endpoint(req, session=session)
        print('\nCHAT RESPONSE:\n', resp)
    # dump sqlite rows
    conn = sqlite3.connect('pisense.db')
    cur = conn.cursor()
    for t in ['conversation_logs', 'retrieval_logs', 'safety_logs', 'eval_scores']:
        try:
            rows = cur.execute(f"SELECT * FROM {t} ORDER BY created_at DESC LIMIT 5").fetchall()
            print('\nTABLE', t)
            for r in rows:
                print(r)
        except Exception as e:
            print('ERROR', t, e)
    conn.close()


if __name__ == '__main__':
    asyncio.run(main())
