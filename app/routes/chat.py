from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
import uuid

from data.db import get_session
from data.schemas import ConversationLog, RetrievalLog, SafetyLog
from core.safety_filters import pre_filter, post_filter
from core.rag_pipeline import get_default_rag
from core.llm_client import LLMClient
from core.prompt_builder import build_prompt

router = APIRouter()


class ChatRequest(BaseModel):
    user_id: Optional[str]
    query: str
    top_k: int = 4


class ChatResponse(BaseModel):
    id: str
    text: str
    safety: Dict[str, Any]
    retrieval: Dict[str, Any]
    metadata: Dict[str, Any]


@router.post("/", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest, session=Depends(get_session)) -> ChatResponse:
    """Unified chat endpoint orchestrating the full pipeline.

    Steps:
    - pre-filter input
    - retrieval
    - assemble prompt
    - call LLM
    - post-filter output
    - log and return
    """
    # log input TODO: persist ConversationLog
    input_id = str(uuid.uuid4())

    # safety pre-filter
    pre_flags = pre_filter(req.query)
    if pre_flags.get("block"):
        raise HTTPException(status_code=400, detail="Input blocked by safety policy")

    # retrieval (use shared pipeline so indexed docs persist across requests)
    rag = get_default_rag()
    retrieved = await rag.retrieve(req.query, top_k=req.top_k)

    # build prompt
    prompt = build_prompt(system="You are PiSense assistant.", instruction=req.query, context=retrieved.get("contexts", []))

    # LLM invoke
    llm = LLMClient()
    out = await llm.generate(prompt)

    # post filter
    post_flags = post_filter(out.get("text", ""))

    # persist logs to DB
    try:
        # ConversationLog
        conv = ConversationLog(id=input_id, user_id=req.user_id, query=req.query, response=out.get("text", ""), meta=out.get("meta", {}))
        session.add(conv)

        # RetrievalLog
        hits = retrieved.get("hits", [])
        rlog = RetrievalLog(conv_id=input_id, hits=hits)
        session.add(rlog)

        # Safety logs (pre and post)
        slog_pre = SafetyLog(conv_id=input_id, stage="pre", flags=pre_flags)
        slog_post = SafetyLog(conv_id=input_id, stage="post", flags=post_flags)
        session.add(slog_pre)
        session.add(slog_post)

        await session.commit()
    except Exception:
        # best-effort logging: on failure, rollback and continue returning response
        try:
            await session.rollback()
        except Exception:
            pass

    resp = ChatResponse(
        id=input_id,
        text=out.get("text", ""),
        safety={"pre": pre_flags, "post": post_flags},
        retrieval={"hits": retrieved.get("hits", [])},
        metadata=out.get("meta", {}),
    )

    return resp
