"""Unit tests for the RAG Service."""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from backend.src.services.rag_service import RAGService


class TestRAGService:
    """Test suite for RAGService."""

    @pytest.fixture
    def mock_openai_client(self):
        """Mock OpenAI client."""
        mock_client = Mock()
        mock_client.chat = Mock()
        mock_client.chat.completions = Mock()

        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message = Mock()
        mock_response.choices[0].message.content = "Test response"

        mock_client.chat.completions.create.return_value = mock_response
        return mock_client

    @pytest.fixture
    def mock_vector_store_service(self):
        """Mock vector store service."""
        mock_service = Mock()
        mock_service.retrieve_similar_chunks = AsyncMock(return_value=[])
        return mock_service

    @pytest.fixture
    def rag_service(self, mock_openai_client, mock_vector_store_service):
        """Create a RAGService instance with mocked dependencies."""
        service = RAGService.__new__(RAGService)  # Create without calling __init__
        service.openai_client = mock_openai_client
        service.vector_store_service = mock_vector_store_service
        return service

    @pytest.mark.asyncio
    async def test_retrieve_context_without_selected_text(self, rag_service):
        """Test context retrieval without selected text."""
        # Arrange
        query = "Test query"
        mock_chunks = [{"content": "test content", "source_document": "test_doc.md"}]
        rag_service.vector_store_service.retrieve_similar_chunks.return_value = mock_chunks

        # Act
        result = await rag_service.retrieve_context(query, limit=5, selected_text=None)

        # Assert
        assert result == mock_chunks
        rag_service.vector_store_service.retrieve_similar_chunks.assert_called_once_with(query, limit=5)

    @pytest.mark.asyncio
    async def test_retrieve_context_with_selected_text(self, rag_service):
        """Test context retrieval with selected text."""
        # Arrange
        query = "Test query"
        selected_text = "Selected text"
        mock_chunks = [{"content": "test content", "source_document": "test_doc.md"}]
        rag_service.vector_store_service.retrieve_similar_chunks.return_value = mock_chunks

        # Act
        result = await rag_service.retrieve_context(query, limit=5, selected_text=selected_text)

        # Assert
        assert result == mock_chunks
        # Check that augmented query was used
        call_args = rag_service.vector_store_service.retrieve_similar_chunks.call_args
        assert "related to this context:" in call_args[0][0]  # augmented query
        assert selected_text[:500] in call_args[0][0]

    @pytest.mark.asyncio
    async def test_generate_response_basic(self, rag_service):
        """Test basic response generation."""
        # Arrange
        query = "Test query"
        context_chunks = [{"content": "test context", "source_document": "test_doc.md"}]

        # Act
        result = await rag_service.generate_response(query, context_chunks)

        # Assert
        assert result == "Test response"
        # Verify OpenAI was called with correct parameters
        rag_service.openai_client.chat.completions.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_response_with_selected_text(self, rag_service):
        """Test response generation with selected text."""
        # Arrange
        query = "Test query"
        context_chunks = [{"content": "test context", "source_document": "test_doc.md"}]
        selected_text = "Selected text for focus"

        # Act
        result = await rag_service.generate_response(query, context_chunks, selected_text=selected_text)

        # Assert
        assert result == "Test response"
        # Verify the call was made with system prompt that includes selected text instructions
        call_args = rag_service.openai_client.chat.completions.create.call_args
        user_message = next(msg for msg in call_args[1]['messages'] if msg['role'] == 'user')['content']
        assert "USER SELECTED TEXT:" in user_message

    @pytest.mark.asyncio
    async def test_validate_grounding_basic(self, rag_service):
        """Test basic grounding validation."""
        # Arrange
        response = "The answer is based on the context provided."
        context_chunks = [
            {"content": "The answer is based on the context", "source_document": "test_doc.md"},
            {"content": "provided information is relevant", "source_document": "test_doc.md"}
        ]

        # Act
        result = await rag_service.validate_grounding(response, context_chunks)

        # Assert
        assert isinstance(result, dict)
        assert "is_properly_grounded" in result
        assert "confidence_score" in result

    @pytest.mark.asyncio
    async def test_query_method(self, rag_service):
        """Test the complete query method."""
        # Arrange
        query = "Test query"
        mock_context = [{"content": "test context", "source_document": "test_doc.md"}]
        rag_service.retrieve_context = AsyncMock(return_value=mock_context)
        rag_service.generate_response = AsyncMock(return_value="Test response")
        rag_service.validate_grounding = AsyncMock(return_value={"is_properly_grounded": True, "confidence_score": 0.9})

        # Act
        result = await rag_service.query(query)

        # Assert
        assert result["query"] == query
        assert result["response"] == "Test response"
        assert result["sources"] == ["test_doc.md"]
        rag_service.retrieve_context.assert_called_once()
        rag_service.generate_response.assert_called_once()
        rag_service.validate_grounding.assert_called_once()

    @pytest.mark.asyncio
    async def test_chat_method(self, rag_service):
        """Test the chat method."""
        # Arrange
        query = "Test query"
        conversation_history = [{"role": "user", "content": "Previous message"}]
        mock_context = [{"content": "test context", "source_document": "test_doc.md"}]
        rag_service.retrieve_context = AsyncMock(return_value=mock_context)
        rag_service.openai_client.chat.completions.create = Mock()
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "Test chat response"
        rag_service.openai_client.chat.completions.create.return_value = mock_response

        # Act
        result = await rag_service.chat(query, conversation_history)

        # Assert
        assert result["query"] == query
        assert result["response"] == "Test chat response"
        rag_service.retrieve_context.assert_called_once()

    @pytest.mark.asyncio
    async def test_check_document_index_status(self, rag_service):
        """Test document index status check."""
        # Arrange
        mock_documents = ["doc1.md", "doc2.md"]
        rag_service.vector_store_service.get_all_documents = AsyncMock(return_value=mock_documents)

        # Act
        result = await rag_service.check_document_index_status()

        # Assert
        assert result["indexed_document_count"] == 2
        assert "doc1.md" in result["indexed_documents"]
        assert "doc2.md" in result["indexed_documents"]
        rag_service.vector_store_service.get_all_documents.assert_called_once()