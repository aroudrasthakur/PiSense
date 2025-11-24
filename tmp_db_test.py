import asyncio
from data.db import async_session, init_db
from data.schemas import ConversationLog


async def main():
    await init_db()
    async with async_session() as session:
        conv = ConversationLog(id='test123', user_id='u_test', query='q', response='r', meta={'x':1})
        session.add(conv)
        try:
            await session.commit()
            print('commit ok')
        except Exception as e:
            print('commit error:', e)
            try:
                await session.rollback()
            except Exception as e2:
                print('rollback error:', e2)

if __name__ == '__main__':
    asyncio.run(main())
