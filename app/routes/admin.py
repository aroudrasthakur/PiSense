from typing import Any
from fastapi import APIRouter, Body
from core.rag_pipeline import get_default_rag

router = APIRouter()


@router.post("/index")
async def index_document(doc_id: str = Body(...), text: str = Body(...)) -> Any:
    """Index a document into the shared RAG pipeline.

    This is a simple admin endpoint for local development. In prod, use an async job and a persistent vector store.
    """
    rag = get_default_rag()
    await rag.index_document(doc_id, text)
    return {"status": "indexed", "doc_id": doc_id}
