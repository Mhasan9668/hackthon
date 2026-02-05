"""Unit tests for the Vector Store Service."""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from backend.src.services.vector_store_service import VectorStoreService
import numpy as np


class TestVectorStoreService:
    """Test suite for VectorStoreService."""

    @pytest.fixture
    def mock_config(self):
        """Mock configuration object."""
        mock_config = Mock()
        mock_config.url = "http://test-qdrant:6333"
        mock_config.api_key = "test-key"
        mock_config.collection_name = "test_collection"
        mock_config.vector_size = 1536
        mock_config.distance_metric = "cosine"
        return mock_config

    @pytest.fixture
    def mock_client(self):
        """Mock Qdrant client."""
        mock_client = Mock()
        mock_client.upsert = Mock()
        mock_client.search = Mock()
        mock_client.scroll = Mock()
        mock_client.delete = Mock()
        mock_client.get_collection = Mock()
        return mock_client

    @pytest.fixture
    def mock_openai_client(self):
        """Mock OpenAI client."""
        mock_client = Mock()
        mock_client.embeddings = Mock()
        mock_client.embeddings.create = Mock()
        return mock_client

    @pytest.fixture
    def vector_store_service(self, mock_config, mock_client, mock_openai_client):
        """Create a VectorStoreService instance with mocked dependencies."""
        service = VectorStoreService.__new__(VectorStoreService)  # Create without calling __init__
        service.client = mock_client
        service.config = mock_config
        service.openai_client = mock_openai_client
        return service

    @pytest.mark.asyncio
    async def test_embed_text_success(self, vector_store_service, mock_openai_client):
        """Test successful text embedding."""
        # Arrange
        test_text = "Test text for embedding"
        mock_embedding = Mock()
        mock_embedding.data = [Mock(embedding=[0.1, 0.2, 0.3])]
        mock_openai_client.embeddings.create.return_value = mock_embedding

        # Act
        result = await vector_store_service.embed_text(test_text)

        # Assert
        assert result == [0.1, 0.2, 0.3]
        mock_openai_client.embeddings.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_store_document_chunk_success(self, vector_store_service):
        """Test successful document chunk storage."""
        # Arrange
        content = "Test content"
        source_document = "test_doc.md"
        expected_chunk_id = "test-chunk-id"

        with patch('backend.src.services.vector_store_service.uuid4', return_value=expected_chunk_id):
            # Mock the embed_text method
            vector_store_service.embed_text = AsyncMock(return_value=[0.1, 0.2, 0.3])

            # Act
            result = await vector_store_service.store_document_chunk(content, source_document)

            # Assert
            assert result == expected_chunk_id
            vector_store_service.client.upsert.assert_called_once()

    @pytest.mark.asyncio
    async def test_retrieve_similar_chunks_success(self, vector_store_service):
        """Test successful retrieval of similar chunks."""
        # Arrange
        query = "Test query"
        mock_search_result = [
            Mock(id="chunk1", payload={"content": "content1", "source_document": "doc1"}, score=0.9)
        ]
        vector_store_service.client.search.return_value = mock_search_result
        vector_store_service.embed_text = AsyncMock(return_value=[0.1, 0.2, 0.3])

        # Act
        result = await vector_store_service.retrieve_similar_chunks(query)

        # Assert
        assert len(result) == 1
        assert result[0]["id"] == "chunk1"
        assert result[0]["content"] == "content1"

    @pytest.mark.asyncio
    async def test_delete_document_chunks_success(self, vector_store_service):
        """Test successful deletion of document chunks."""
        # Arrange
        source_document = "test_doc.md"
        mock_scroll_result = Mock()
        mock_scroll_result.points = [Mock(id="chunk1"), Mock(id="chunk2")]
        vector_store_service.client.scroll.return_value = mock_scroll_result

        # Act
        result = await vector_store_service.delete_document_chunks(source_document)

        # Assert
        assert result == 2
        vector_store_service.client.delete.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_all_documents_success(self, vector_store_service):
        """Test successful retrieval of all documents."""
        # Arrange
        mock_scroll_result = Mock()
        mock_scroll_result.points = [
            Mock(payload={"source_document": "doc1"}),
            Mock(payload={"source_document": "doc2"})
        ]
        vector_store_service.client.scroll.return_value = mock_scroll_result
        # Mock the next_page_offset to stop the loop after first iteration
        vector_store_service.client.scroll.side_effect = [mock_scroll_result, Mock(next_page_offset=None)]

        # Act
        result = await vector_store_service.get_all_documents()

        # Assert
        assert "doc1" in result
        assert "doc2" in result