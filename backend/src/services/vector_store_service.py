import asyncio
from typing import List, Dict, Any, Optional
from qdrant_client.http import models
from qdrant_client import QdrantClient
from uuid import uuid4
import logging
from backend.src.config.vector_store import get_vector_store_client, get_vector_store_config
from openai import OpenAI
from backend.src.config.env import get_env_var, config

logger = logging.getLogger(__name__)

class VectorStoreService:
    """Service for managing vector storage and retrieval operations"""

    def __init__(self):
        self.client: QdrantClient = get_vector_store_client()
        self.config = get_vector_store_config()
        self.openai_client = OpenAI(api_key=config.OPENAI_API_KEY)

        # Ensure collection exists
        self.config.ensure_collection_exists(self.client)

    async def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a text using OpenAI"""
        try:
            logger.debug(f"Generating embedding for text of length: {len(text)}")

            response = self.openai_client.embeddings.create(
                input=text,
                model="text-embedding-ada-002"
            )

            embedding = response.data[0].embedding
            logger.debug(f"Generated embedding of dimension: {len(embedding) if embedding else 'None'}")
            return embedding

        except Exception as e:
            logger.error(f"Error generating embedding for text '{text[:50]}...': {str(e)}", exc_info=True)
            raise

    async def store_document_chunk(self, content: str, source_document: str,
                                  source_page: Optional[int] = None,
                                  metadata: Optional[Dict[str, Any]] = None) -> str:
        """Store a document chunk in the vector store"""
        try:
            logger.info(f"Storing document chunk from {source_document}, length: {len(content)}")

            # Generate embedding for the content
            embedding = await self.embed_text(content)

            # Generate a unique ID for this chunk
            chunk_id = str(uuid4())

            # Prepare the payload
            payload = {
                "content": content,
                "source_document": source_document,
                "source_page": source_page,
                **(metadata or {})
            }

            # Store in Qdrant
            self.client.upsert(
                collection_name=self.config.collection_name,
                points=[
                    models.PointStruct(
                        id=chunk_id,
                        vector=embedding,
                        payload=payload
                    )
                ]
            )

            logger.info(f"Stored chunk {chunk_id} from {source_document}")
            return chunk_id

        except Exception as e:
            logger.error(f"Error storing document chunk from {source_document}: {str(e)}", exc_info=True)
            raise

    async def retrieve_similar_chunks(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Retrieve similar chunks based on the query"""
        try:
            logger.info(f"Retrieving similar chunks for query: {query[:50]}..., limit: {limit}")

            # Generate embedding for the query
            query_embedding = await self.embed_text(query)

            # Search in Qdrant
            search_results = self.client.search(
                collection_name=self.config.collection_name,
                query_vector=query_embedding,
                limit=limit,
                with_payload=True
            )

            # Format results
            chunks = []
            for result in search_results:
                chunk_data = {
                    "id": result.id,
                    "content": result.payload["content"],
                    "source_document": result.payload["source_document"],
                    "source_page": result.payload.get("source_page"),
                    "relevance_score": result.score,
                    "metadata": {k: v for k, v in result.payload.items()
                               if k not in ["content", "source_document", "source_page"]}
                }
                chunks.append(chunk_data)

            logger.info(f"Retrieved {len(chunks)} similar chunks for query: {query[:50]}...")
            return chunks

        except Exception as e:
            logger.error(f"Error retrieving similar chunks for query '{query[:50]}...': {str(e)}", exc_info=True)
            raise

    async def delete_document_chunks(self, source_document: str) -> int:
        """Delete all chunks associated with a source document"""
        try:
            logger.info(f"Deleting chunks for document: {source_document}")

            # Find all points with this source document
            scroll_result = self.client.scroll(
                collection_name=self.config.collection_name,
                scroll_filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="source_document",
                            match=models.MatchValue(value=source_document)
                        )
                    ]
                ),
                limit=10000  # Assuming no document has more than 10k chunks
            )

            ids_to_delete = [point.id for point in scroll_result.points]

            if ids_to_delete:
                logger.debug(f"Found {len(ids_to_delete)} chunks to delete for document {source_document}")

                # Delete the points
                self.client.delete(
                    collection_name=self.config.collection_name,
                    points_selector=models.PointIdsList(
                        points=ids_to_delete
                    )
                )

                logger.info(f"Deleted {len(ids_to_delete)} chunks for document {source_document}")
                return len(ids_to_delete)
            else:
                logger.info(f"No chunks found for document {source_document}")
                return 0

        except Exception as e:
            logger.error(f"Error deleting document chunks for {source_document}: {str(e)}", exc_info=True)
            raise

    async def get_all_documents(self) -> List[str]:
        """Get a list of all unique source documents in the store"""
        try:
            logger.info("Getting all indexed documents")

            # Get all unique source_document values
            result = self.client.scroll(
                collection_name=self.config.collection_name,
                limit=0,  # We just want the count/filter, not actual points
                with_payload=True
            )

            # Scroll through all points to get unique source documents
            unique_docs = set()
            offset = None
            iteration = 0

            while True:
                logger.debug(f"Fetching documents batch {iteration + 1}")

                scroll_result = self.client.scroll(
                    collection_name=self.config.collection_name,
                    scroll_filter=None,
                    limit=1000,
                    offset=offset,
                    with_payload=True
                )

                for point in scroll_result.points:
                    if "source_document" in point.payload:
                        unique_docs.add(point.payload["source_document"])

                offset = scroll_result.next_page_offset
                iteration += 1

                if offset is None:
                    break

            logger.info(f"Found {len(unique_docs)} unique documents")
            return list(unique_docs)

        except Exception as e:
            logger.error(f"Error getting all documents: {str(e)}", exc_info=True)
            raise