from typing import Any
from fastapi import APIRouter, Depends
from data.db import get_session
from eval.offline_eval_runner import run_offline_eval

router = APIRouter()


@router.post("/run")
async def run_eval(sample_count: int = 10, session=Depends(get_session)) -> Any:
    """Trigger an evaluation run (sync for now). Returns the evaluation results.

    In production this should schedule a background job; this endpoint runs the evaluator directly.
    """
    results = await run_offline_eval(sample_count)
    return {"status": "completed", "sample_count": sample_count, "results": results}
