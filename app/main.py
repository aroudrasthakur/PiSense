from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
try:
    from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
    _PROMETHEUS_AVAILABLE = True
except Exception:  # pragma: no cover - optional dependency
    _PROMETHEUS_AVAILABLE = False

from fastapi import Response

from app.routes import chat as chat_router
from app.routes import eval as eval_router
from data.db import init_db

app = FastAPI(title="PiSense Backend", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event() -> None:
    """Initialize database and other services on startup."""
    await init_db()


@app.get("/metrics")
async def metrics() -> Response:
    """Expose Prometheus metrics."""
    if not _PROMETHEUS_AVAILABLE:
        return Response(content=b"prometheus_client not installed", media_type="text/plain", status_code=501)
    data = generate_latest()
    return Response(content=data, media_type=CONTENT_TYPE_LATEST)


app.include_router(chat_router.router, prefix="/chat", tags=["chat"])
app.include_router(eval_router.router, prefix="/eval", tags=["eval"])
from app.routes import admin as admin_router
app.include_router(admin_router.router, prefix="/admin", tags=["admin"])
