import os
from typing import AsyncGenerator

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./pisense.db")


try:
    from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.exc import SQLAlchemyError
    _SQLALCHEMY_AVAILABLE = True
except Exception:  # pragma: no cover - handled at runtime
    _SQLALCHEMY_AVAILABLE = False


if _SQLALCHEMY_AVAILABLE:
    engine = None
    async_session = None


    def _ensure_engine() -> None:
        """Lazily create the async engine and sessionmaker.

        This avoids creating the engine at import time which can conflict if the
        Python process has already loaded the sync sqlite driver.
        """
        global engine, async_session
        if engine is None or async_session is None:
            engine = create_async_engine(DATABASE_URL, echo=False, future=True)
            async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


    async def init_db() -> None:
        """Create tables if they do not exist. For production, use migrations."""
        _ensure_engine()
        # Import schemas lazily to avoid import-time errors when SQLAlchemy missing
        from data.schemas import Base

        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)


    async def get_session() -> AsyncGenerator[AsyncSession, None]:
        """Yield an async DB session for dependency injection."""
        _ensure_engine()
        async with async_session() as session:
            try:
                yield session
            except SQLAlchemyError:
                await session.rollback()
                raise
            finally:
                await session.close()
else:
    async def init_db() -> None:  # pragma: no cover - helpful error when used without deps
        raise RuntimeError("SQLAlchemy not installed. Please install requirements: pip install -r requirements.txt")


    async def get_session() -> AsyncGenerator[None, None]:
        raise RuntimeError("SQLAlchemy not installed. Please install requirements: pip install -r requirements.txt")
