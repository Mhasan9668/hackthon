from typing import AsyncGenerator
from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from backend.src.config.database import get_db_session
from backend.src.services.rag_service import RAGService
from backend.src.services.vector_store_service import VectorStoreService


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency to get database session"""
    async with get_db_session() as session:
        yield session


def get_rag_service() -> RAGService:
    """Dependency to get RAG service instance"""
    return RAGService()


def get_vector_store_service() -> VectorStoreService:
    """Dependency to get vector store service instance"""
    return VectorStoreService()