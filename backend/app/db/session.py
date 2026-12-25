from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

from app.config import settings

engine = (
    create_async_engine(settings.database_url, echo=False)
    if settings.database_url
    else None
)
AsyncSessionLocal = (
    async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    if engine is not None
    else None
)
Base = declarative_base()


async def get_db():
    if AsyncSessionLocal is None:
        raise RuntimeError(
            "DATABASE_URL must be configured before database access is used."
        )
    async with AsyncSessionLocal() as session:
        yield session


async def init_db():
    if engine is None:
        raise RuntimeError(
            "DATABASE_URL must be configured before the API server starts."
        )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
