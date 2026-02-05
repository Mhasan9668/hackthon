import os
from qdrant_client import QdrantClient
from qdrant_client.http import models
from backend.src.config.env import config
from typing import Optional

# Collection configuration
VECTOR_SIZE = 1536  # Size for OpenAI embeddings (text-embedding-ada-002)
DISTANCE_METRIC = models.Distance.COSINE


class VectorStoreConfig:
    """Configuration class for vector store connection and settings"""

    def __init__(self):
        self.url = config.QDRANT_URL
        self.api_key = config.QDRANT_API_KEY
        self.collection_name = config.QDRANT_COLLECTION_NAME
        self.vector_size = VECTOR_SIZE
        self.distance_metric = DISTANCE_METRIC

    def get_client(self) -> QdrantClient:
        """Get configured Qdrant client instance"""
        if self.api_key:
            return QdrantClient(url=self.url, api_key=self.api_key)
        else:
            return QdrantClient(url=self.url)

    def get_collection_config(self) -> models.VectorParams:
        """Get collection configuration for creating collections"""
        return models.VectorParams(
            size=self.vector_size,
            distance=self.distance_metric
        )

    def collection_exists(self, client: QdrantClient) -> bool:
        """Check if the collection exists"""
        try:
            client.get_collection(self.collection_name)
            return True
        except:
            return False

    def ensure_collection_exists(self, client: QdrantClient):
        """Ensure the collection exists, create if it doesn't"""
        if not self.collection_exists(client):
            client.create_collection(
                collection_name=self.collection_name,
                vectors_config=self.get_collection_config()
            )

            # Create payload index for faster filtering
            client.create_payload_index(
                collection_name=self.collection_name,
                field_name="source_document",
                field_schema=models.PayloadSchemaType.KEYWORD
            )


# Create global config instance
config = VectorStoreConfig()


def get_vector_store_config() -> VectorStoreConfig:
    """Get the vector store configuration instance"""
    return config


def get_vector_store_client() -> QdrantClient:
    """Get configured vector store client"""
    return config.get_client()