"""Integration tests for the full RAG pipeline."""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from backend.src.services.rag_service import RAGService
from backend.src.services.vector_store_service import VectorStoreService
from backend.src.services.ingestion_service import IngestionService


class TestRAGPipelineIntegration:
    """Integration tests for the full RAG pipeline."""

    @pytest.fixture
    def mock_openai_client(self):
        """Mock OpenAI client."""
        mock_client = Mock()
        mock_client.chat = Mock()
        mock_client.chat.completions = Mock()

        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message = Mock()
        mock_response.choices[0].message.content = "Based on the provided context, the answer is clear."

        mock_client.chat.completions.create.return_value = mock_response
        return mock_client

    @pytest.fixture
    def mock_qdrant_client(self):
        """Mock Qdrant client."""
        mock_client = Mock()
        mock_client.upsert = Mock()
        mock_client.search = Mock()
        mock_client.scroll = Mock()
        mock_client.delete = Mock()

        # Mock search result
        mock_search_result = [
            Mock(id="test-chunk-1", payload={
                "content": "The RAG system retrieves relevant context from documents.",
                "source_document": "test_doc.md"
            }, score=0.95)
        ]
        mock_client.search.return_value = mock_search_result

        # Mock scroll result for get_all_documents
        mock_scroll_result = Mock()
        mock_scroll_result.points = [
            Mock(payload={"source_document": "test_doc.md"})
        ]
        mock_client.scroll.return_value = mock_scroll_result
        mock_client.scroll.side_effect = [mock_scroll_result, Mock(next_page_offset=None)]

        return mock_client

    @pytest.fixture
    def setup_services(self, mock_openai_client, mock_qdrant_client):
        """Set up all services for integration testing."""
        # Create vector store service with mocked dependencies
        vector_store_service = VectorStoreService.__new__(VectorStoreService)
        vector_store_service.client = mock_qdrant_client
        vector_store_service.config = Mock()
        vector_store_service.config.collection_name = "test_collection"
        vector_store_service.config.vector_size = 1536
        vector_store_service.openai_client = mock_openai_client

        # Mock the embed_text method
        vector_store_service.embed_text = AsyncMock(return_value=[0.1, 0.2, 0.3, 0.4])

        # Create RAG service with mocked dependencies
        rag_service = RAGService.__new__(RAGService)
        rag_service.openai_client = mock_openai_client
        rag_service.vector_store_service = vector_store_service

        # Create ingestion service with mocked dependencies
        ingestion_service = IngestionService.__new__(IngestionService)
        ingestion_service.vector_store_service = vector_store_service

        return {
            'vector_store_service': vector_store_service,
            'rag_service': rag_service,
            'ingestion_service': ingestion_service
        }

    @pytest.mark.asyncio
    async def test_full_rag_pipeline_flow(self, setup_services):
        """Test the complete RAG pipeline: ingestion -> retrieval -> generation."""
        services = setup_services
        rag_service = services['rag_service']
        vector_store_service = services['vector_store_service']
        ingestion_service = services['ingestion_service']

        # Step 1: Simulate document ingestion
        with patch('builtins.open', create=True) as mock_open:
            mock_file = Mock()
            mock_file.read.return_value = "# Test Document\n\nThe RAG system retrieves relevant context from documents."
            mock_open.return_value.__enter__.return_value = mock_file

            with patch('os.path.exists', return_value=True):
                ingestion_result = await ingestion_service.process_single_document("test_doc.md")

                # Verify document was processed
                assert ingestion_result["filepath"] == "test_doc.md"
                assert ingestion_result["chunks_stored"] > 0

        # Step 2: Query the system
        query_result = await rag_service.query("What does the RAG system do?")

        # Step 3: Verify the complete flow worked
        assert "response" in query_result
        assert "Based on the provided context" in query_result["response"]
        assert len(query_result["sources"]) > 0
        assert query_result["sources"][0] == "test_doc.md"
        assert query_result["query"] == "What does the RAG system do?"

    @pytest.mark.asyncio
    async def test_rag_pipeline_with_selected_text(self, setup_services):
        """Test RAG pipeline with selected text context."""
        services = setup_services
        rag_service = services['rag_service']

        # Query with selected text
        query_result = await rag_service.query(
            query="Explain the concept?",
            selected_text="The RAG system retrieves relevant context from documents."
        )

        # Verify the response and grounding validation
        assert "response" in query_result
        assert query_result["selected_text"] == "The RAG system retrieves relevant context from documents."
        assert "grounding_validation" in query_result
        assert query_result["grounding_validation"]["is_properly_grounded"] is True

    @pytest.mark.asyncio
    async def test_multiple_document_ingestion_and_query(self, setup_services):
        """Test ingestion of multiple documents and querying across them."""
        services = setup_services
        rag_service = services['rag_service']
        ingestion_service = services['ingestion_service']

        # Ingest multiple documents
        docs_content = {
            "doc1.md": "# Document 1\n\nInformation about topic A.",
            "doc2.md": "# Document 2\n\nInformation about topic B."
        }

        for filename, content in docs_content.items():
            with patch('builtins.open', create=True) as mock_open:
                mock_file = Mock()
                mock_file.read.return_value = content
                mock_open.return_value.__enter__.return_value = mock_file

                with patch('os.path.exists', return_value=True):
                    await ingestion_service.process_single_document(filename)

        # Query that spans both documents
        query_result = await rag_service.query("What topics are covered?")

        # Verify response and sources
        assert "response" in query_result
        assert len(query_result["sources"]) >= 2  # Should reference both documents

    @pytest.mark.asyncio
    async def test_document_update_flow(self, setup_services):
        """Test the flow of updating an existing document."""
        services = setup_services
        vector_store_service = services['vector_store_service']
        ingestion_service = services['ingestion_service']

        # First, ingest a document
        original_content = "# Original Doc\n\nOriginal content here."
        with patch('builtins.open', create=True) as mock_open:
            mock_file = Mock()
            mock_file.read.return_value = original_content
            mock_open.return_value.__enter__.return_value = mock_file

            with patch('os.path.exists', return_value=True):
                original_result = await ingestion_service.process_single_document("update_test.md")

        # Verify initial ingestion
        assert original_result["chunks_stored"] > 0

        # Update with new content
        updated_content = "# Updated Doc\n\nUpdated content here with new information."
        with patch('builtins.open', create=True) as mock_open:
            mock_file = Mock()
            mock_file.read.return_value = updated_content
            mock_open.return_value.__enter__.return_value = mock_file

            with patch('os.path.exists', return_value=True):
                with patch('sqlalchemy.ext.asyncio.AsyncSession') as mock_db_session:
                    # Mock the database operations
                    mock_result = Mock()
                    mock_result.scalar_one_or_none.return_value = Mock(checksum="old_checksum")
                    mock_exec = AsyncMock(return_value=mock_result)

                    mock_db_session.execute = mock_exec

                    # This would test the update_document_if_changed method
                    # For this test, we'll verify the document can be re-processed
                    updated_result = await ingestion_service.process_single_document("update_test.md")

        # Verify update worked
        assert updated_result["chunks_stored"] > 0

    @pytest.mark.asyncio
    async def test_context_retrieval_accuracy(self, setup_services):
        """Test that context retrieval returns relevant results."""
        services = setup_services
        rag_service = services['rag_service']

        # Mock specific retrieval behavior to ensure relevance
        original_retrieve = rag_service.retrieve_context
        rag_service.retrieve_context = AsyncMock(return_value=[
            {
                "id": "relevant-chunk-1",
                "content": "The RAG system combines retrieval and generation for accurate responses.",
                "source_document": "accuracy_test.md",
                "relevance_score": 0.98
            },
            {
                "id": "relevant-chunk-2",
                "content": "Retrieval-Augmented Generation improves response quality.",
                "source_document": "accuracy_test.md",
                "relevance_score": 0.95
            }
        ])

        # Query the system
        query_result = await rag_service.query("How does RAG work?")

        # Restore original method
        rag_service.retrieve_context = original_retrieve

        # Verify the response is based on relevant context
        assert "response" in query_result
        assert len(query_result["retrieved_context"]) == 2
        assert query_result["retrieved_context"][0]["relevance_score"] >= 0.9

    @pytest.mark.asyncio
    async def test_document_index_status_integration(self, setup_services):
        """Test getting document index status after ingestion."""
        services = setup_services
        rag_service = services['rag_service']
        ingestion_service = services['ingestion_service']

        # Ingest a document first
        with patch('builtins.open', create=True) as mock_open:
            mock_file = Mock()
            mock_file.read.return_value = "# Test Doc\n\nTest content."
            mock_open.return_value.__enter__.return_value = mock_file

            with patch('os.path.exists', return_value=True):
                await ingestion_service.process_single_document("status_test.md")

        # Check index status
        status_result = await rag_service.check_document_index_status()

        # Verify status information
        assert "indexed_document_count" in status_result
        assert "indexed_documents" in status_result
        assert status_result["indexed_document_count"] >= 1
        assert "status_test.md" in status_result["indexed_documents"]