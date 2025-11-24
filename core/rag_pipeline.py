from typing import List, Dict, Any, Optional
import os
import math
from dataclasses import dataclass
import asyncio

# Simple RAG pipeline with embedding and retrieval abstractions.
# TODO: replace in-memory store with Qdrant or pgvector-backed implementation.


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """Chunk text into overlapping chunks.

    Simple whitespace-based chunking.
    """
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = words[i : i + chunk_size]
        chunks.append(" ".join(chunk))
        i += chunk_size - overlap
    return chunks


class SimpleEmbedder:
    """Wrapper around sentence-transformers.

    Runs synchronously but can be called from async context via thread executor.
    """

    def __init__(self, model_name: Optional[str] = None):
        self.model_name = model_name or os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
        self.model = None

    def _ensure(self):
        if self.model is None:
            from sentence_transformers import SentenceTransformer

            self.model = SentenceTransformer(self.model_name)

    def embed(self, texts: List[str]) -> List[List[float]]:
        self._ensure()
        return self.model.encode(texts, show_progress_bar=False, convert_to_numpy=True).tolist()


@dataclass
class Hit:
    id: str
    score: float
    chunk: str


class InMemoryVectorStore:
    """A tiny in-memory vector store for prototyping.

    Stores {id: (vector, text)} and supports brute-force cosine search.
    """

    def __init__(self):
        self._store: Dict[str, Dict[str, Any]] = {}

    def add(self, id: str, vector: List[float], text: str) -> None:
        self._store[id] = {"vector": vector, "text": text}

    def _cosine(self, a, b):
        import math

        dot = sum(x * y for x, y in zip(a, b))
        na = math.sqrt(sum(x * x for x in a))
        nb = math.sqrt(sum(y * y for y in b))
        if na == 0 or nb == 0:
            return 0.0
        return dot / (na * nb)

    def query(self, vector: List[float], top_k: int = 4) -> List[Hit]:
        scores = []
        for id, val in self._store.items():
            score = self._cosine(vector, val["vector"])
            scores.append((score, id, val["text"]))
        scores.sort(key=lambda x: x[0], reverse=True)
        return [Hit(id=s[1], score=s[0], chunk=s[2]) for s in scores[:top_k]]


class RAGPipeline:
    """Simplified RAG pipeline exposing `retrieve`.

    For production, wire in Qdrant or pgvector and async embedding.
    """

    def __init__(self):
        self.embedder = SimpleEmbedder()
        self.store = InMemoryVectorStore()

    async def index_document(self, doc_id: str, text: str) -> None:
        chunks = chunk_text(text)
        # embed synchronously in threadpool
        loop = asyncio.get_event_loop()
        vectors = await loop.run_in_executor(None, self.embedder.embed, chunks)
        for i, (vec, chunk) in enumerate(zip(vectors, chunks)):
            self.store.add(f"{doc_id}:{i}", vec, chunk)

    async def retrieve(self, query: str, top_k: int = 4) -> Dict[str, Any]:
        # embed query
        loop = asyncio.get_event_loop()
        qvec = await loop.run_in_executor(None, lambda: self.embedder.embed([query])[0])
        hits = self.store.query(qvec, top_k=top_k)
        contexts = [h.chunk for h in hits]
        return {"hits": [{"id": h.id, "score": h.score} for h in hits], "contexts": contexts}


# Module-level default pipeline instance for simple apps to share an index in-memory.
# In production, replace with a DI-managed pipeline connected to an external vector store.
_DEFAULT_RAG: Optional[RAGPipeline] = None


def get_default_rag() -> RAGPipeline:
    global _DEFAULT_RAG
    if _DEFAULT_RAG is None:
        _DEFAULT_RAG = RAGPipeline()
    return _DEFAULT_RAG
