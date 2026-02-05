from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from backend.src.api.deps import get_rag_service, get_db
from backend.src.services.rag_service import RAGService
from sqlalchemy.ext.asyncio import AsyncSession
from backend.src.api.rate_limiter import limiter
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# Pydantic models for request/response
class ChatMessageRequest(BaseModel):
    query: str
    conversation_history: List[Dict[str, str]] = []
    selected_text: Optional[str] = None
    session_id: Optional[str] = None


class ChatMessageResponse(BaseModel):
    response: str
    sources: List[str]
    session_id: str
    query: str
    selected_text: Optional[str] = None


class ChatHistoryRequest(BaseModel):
    session_id: str


class ChatHistoryResponse(BaseModel):
    messages: List[Dict[str, Any]]


@router.post("/chat", response_model=ChatMessageResponse)
@limiter.limit("5 per minute")
async def chat_message(
    request: ChatMessageRequest,
    rag_service: RAGService = Depends(get_rag_service),
    db: AsyncSession = Depends(get_db)
):
    """
    Process a chat message with conversation context.

    This endpoint handles chat interactions with the RAG system, allowing for
    conversation history and optional selected text context.
    """
    try:
        logger.info(f"Received chat request with query: {request.query[:50]}...")

        if request.selected_text:
            logger.debug(f"Selected text provided: {request.selected_text[:100]}...")

        # Use the RAG service to process the query
        result = await rag_service.chat(
            query=request.query,
            conversation_history=request.conversation_history,
            selected_text=request.selected_text
        )

        # Generate or use session ID
        session_id = request.session_id or f"session_{hash(request.query + str(len(request.conversation_history)))}"

        # Log the interaction (in a real system, you'd save this to the database)
        logger.info(f"Chat session {session_id}: Query: {request.query[:50]}..., Response length: {len(result['response'])}")

        return ChatMessageResponse(
            response=result["response"],
            sources=result["sources"],
            session_id=session_id,
            query=request.query,
            selected_text=request.selected_text
        )
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        logger.warning(f"HTTP exception in chat endpoint: {status.HTTP_500_INTERNAL_SERVER_ERROR}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error in chat endpoint: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing chat message: {str(e)}"
        )


@router.get("/sessions/{session_id}/messages", response_model=ChatHistoryResponse)
@limiter.limit("10 per minute")
async def get_chat_history(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Retrieve chat history for a session.

    This endpoint would normally fetch stored conversation history from the database.
    For this implementation, we'll return a placeholder response.
    """
    try:
        # In a real implementation, this would fetch from the database
        # For now, return an empty history
        logger.info(f"Retrieving chat history for session: {session_id}")

        return ChatHistoryResponse(messages=[])
    except Exception as e:
        logger.error(f"Error retrieving chat history: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving chat history: {str(e)}"
        )


@router.get("/sessions/status")
@limiter.limit("15 per minute")
async def get_session_status(
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Get status information about indexed documents.
    """
    try:
        status_info = await rag_service.check_document_index_status()
        return status_info
    except Exception as e:
        logger.error(f"Error getting session status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting session status: {str(e)}"
        )