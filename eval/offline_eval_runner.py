import asyncio
from typing import List
from data.db import get_session
from eval.metrics import score_response
from data.schemas import EvalScores
import random


async def sample_logs(count: int = 10) -> List[dict]:
    """Sample logs from DB. Placeholder that returns synthetic items.

    In practice query ConversationLog and RetrievalLog to assemble inputs.
    """
    samples = []
    for i in range(count):
        samples.append({"conv_id": f"synthetic_{i}", "response": "This is a sample response."})
    return samples


async def run_offline_eval(count: int = 10):
    samples = await sample_logs(count)
    results = []

    # Try to persist into DB if AsyncSession factory is available
    try:
        from data.db import async_session
        have_session = True
    except Exception:
        async_session = None
        have_session = False

    if have_session:
        async with async_session() as session:
            for s in samples:
                scores = score_response(s["response"]) 
                results.append({"conv_id": s["conv_id"], "scores": scores})
                # persist
                ev = EvalScores(conv_id=s["conv_id"], coherence=scores["coherence"], factual=scores["factual"], emotion_align=scores["emotion_align"], meta={})
                session.add(ev)
            try:
                await session.commit()
            except Exception:
                await session.rollback()
    else:
        for s in samples:
            scores = score_response(s["response"]) 
            results.append({"conv_id": s["conv_id"], "scores": scores})

    return results


if __name__ == "__main__":
    res = asyncio.run(run_offline_eval(5))
    print(res)
