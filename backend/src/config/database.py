from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool
from backend.src.config.env import get_env_var, config

# Get database URL from validated environment configuration
DATABASE_URL = config.DATABASE_URL

# Create async engine with connection pooling
engine = create_async_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,  # Verify connections before use
    pool_recycle=300,    # Recycle connections every 5 minutes
)

# Create async session maker
AsyncSessionFactory = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)


async def get_db_session() -> AsyncSession:
    """Get async database session"""
    async with AsyncSessionFactory() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """Initialize database tables"""
    from sqlalchemy.ext.asyncio import AsyncEngine
    from backend.src.models.chat_session import Base as ChatBase
    from backend.src.models.query_result import Base as QueryBase

    # Combine all bases
    from sqlalchemy import MetaData
    metadata = MetaData()

    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(ChatBase.metadata.create_all)
        await conn.run_sync(QueryBase.metadata.create_all)


def get_database_url():
    """Get the database URL for migrations and other uses"""
    return DATABASE_URL