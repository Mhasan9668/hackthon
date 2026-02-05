from sqlalchemy import Column, String, DateTime, JSON, UUID, Integer, Float, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import uuid

Base = declarative_base()


class RetrievedChunk(Base):
    __tablename__ = "retrieved_chunks"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    content = Column(Text, nullable=False)  # The text content of the chunk
    source_document = Column(String, nullable=False)  # Path to the source document
    source_page = Column(Integer, nullable=True)  # Page number if applicable
    relevance_score = Column(Float, nullable=False)  # Similarity score from vector search
    metadata = Column(JSON, default=dict)

    def __repr__(self):
        return f"<RetrievedChunk(id={self.id}, source={self.source_document}, score={self.relevance_score})>"


class QueryResult(Base):
    __tablename__ = "query_results"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(PG_UUID(as_uuid=True), nullable=False)  # Foreign key to ChatSession
    query_text = Column(String, nullable=False)  # Original user query
    selected_text = Column(String, nullable=True)  # Optional selected text
    retrieved_chunk_ids = Column(JSON, default=list)  # List of retrieved chunk IDs
    generated_response = Column(Text, nullable=False)  # AI-generated response
    timestamp = Column(DateTime, default=datetime.utcnow)
    metadata = Column(JSON, default=dict)  # Additional info like processing time, tokens used

    def __repr__(self):
        return f"<QueryResult(id={self.id}, session_id={self.session_id}, query='{self.query_text[:50]}...')>"


class DocumentMetadata(Base):
    __tablename__ = "document_metadata"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    filepath = Column(String, nullable=False, unique=True)  # Path to document in book
    title = Column(String, nullable=False)
    checksum = Column(String, nullable=False)  # To detect changes
    last_indexed = Column(DateTime, default=datetime.utcnow)  # When last processed
    chunk_count = Column(Integer, default=0)  # Number of chunks for this document

    def __repr__(self):
        return f"<DocumentMetadata(id={self.id}, filepath={self.filepath}, chunks={self.chunk_count})>"