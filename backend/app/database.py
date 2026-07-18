from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

# For better reliability in long-running applications, use:
# engine = create_async_engine(settings.database_url, pool_pre_ping=True)
engine = create_async_engine(settings.database_url)

# expire_on_commit=False matters here:
# the agent process reads/writes turns, across a long-lived call,
# and we don't want SQLAlchemy re-querying attributes after every commit
# just to populate a Python object we're about to discard anyway.
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


# Any function that uses yield is a generator
# That's why the return type is "AsyncGenerator" and not "AsyncSession"
# AsyncGenerator accepts two type parameters: AsyncGenerator[YieldType, SendType]
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency — one session per request."""
    async with AsyncSessionLocal() as session:  # session: AsyncSession
        yield session
