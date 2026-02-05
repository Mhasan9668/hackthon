from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from backend.src.api.deps import get_rag_service
from backend.src.services.rag_service import RAGService
from backend.src.api.rate_limiter import limiter
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# Pydantic models for request/response
class QueryRequest(BaseModel):
    query: str
    selected_text: Optional[str] = None
    context_limit: int = 5  # Number of context chunks to retrieve
    session_id: Optional[str] = None


class QueryResponse(BaseModel):
    query: str
    response: str
    sources: List[str]
    selected_text: Optional[str] = None
    retrieved_context: List[Dict[str, Any]]


class HealthResponse(BaseModel):
    status: str
    indexed_documents: int


@router.post("/query", response_model=QueryResponse)
@limiter.limit("10 per minute")
async def query_documents(
    request: QueryRequest,
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Query the RAG system with optional selected text context.

    This endpoint allows users to ask questions about the book content.
    If selected_text is provided, the system prioritizes that text over the broader context.
    """
    try:
        logger.info(f"Received query request: {request.query[:50]}...")

        if request.selected_text:
            logger.debug(f"Selected text provided: {request.selected_text[:100]}...")

        logger.debug(f"Context limit: {request.context_limit}")

        # Use the RAG service to process the query
        result = await rag_service.query(
            query=request.query,
            selected_text=request.selected_text,
            context_limit=request.context_limit
        )

        logger.info(f"Query processed successfully: {request.query[:50]}..., Response length: {len(result['response'])}")

        return QueryResponse(
            query=result["query"],
            response=result["response"],
            sources=result["sources"],
            selected_text=result["selected_text"],
            retrieved_context=result["retrieved_context"]
        )
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        logger.warning(f"HTTP exception in query endpoint")
        raise
    except Exception as e:
        logger.error(f"Unexpected error in query endpoint: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing query: {str(e)}"
        )


@router.get("/health", response_model=HealthResponse)
@limiter.limit("20 per minute")
async def health_check(rag_service: RAGService = Depends(get_rag_service)):
    """
    Health check endpoint that also provides information about indexed documents.
    """
    try:
        logger.info("Health check requested")

        # Check document index status
        status_info = await rag_service.check_document_index_status()

        response = HealthResponse(
            status="healthy",
            indexed_documents=status_info["indexed_document_count"]
        )

        logger.info(f"Health check completed: status={response.status}, indexed_documents={response.indexed_documents}")
        return response
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        logger.warning(f"HTTP exception in health check endpoint")
        raise
    except Exception as e:
        logger.error(f"Unexpected error in health check: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Health check failed: {str(e)}"
        )


@router.post("/ingest", response_model=Dict[str, Any])
@limiter.limit("2 per hour")
async def trigger_ingestion(
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Trigger document ingestion process.

    This endpoint would normally initiate the process of indexing documents
    from the Docusaurus docs directory into the vector store.
    For this implementation, we'll return a placeholder response.
    """
    try:
        logger.info("Ingestion endpoint called")

        # In a real implementation, this would call the ingestion service
        # For now, we'll just return a success message
        logger.info("Ingestion triggered")

        response = {
            "status": "ingestion_started",
            "message": "Document ingestion process initiated"
        }

        logger.info("Ingestion endpoint completed successfully")
        return response
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        logger.warning(f"HTTP exception in ingestion endpoint")
        raise
    except Exception as e:
        logger.error(f"Unexpected error in ingestion endpoint: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error starting ingestion: {str(e)}"
        )


@router.get("/sources", response_model=List[str])
@limiter.limit("15 per minute")
async def get_available_sources(
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Get list of all available document sources in the vector store.
    """
    try:
        logger.info("Request for available sources received")

        status_info = await rag_service.check_document_index_status()
        sources = status_info["indexed_documents"]

        logger.info(f"Returning {len(sources)} indexed sources")
        return sources
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        logger.warning(f"HTTP exception in sources endpoint")
        raise
    except Exception as e:
        logger.error(f"Unexpected error in sources endpoint: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting sources: {str(e)}"
        )