# Quickstart Guide: RAG System for Docusaurus Book

This guide provides a quick overview of how to set up and run the RAG system for your Docusaurus book.

## Prerequisites

- Python 3.8+
- Node.js (for Docusaurus development)
- OpenAI API key
- Qdrant Cloud account (free tier available)
- Neon Serverless Postgres account (free tier available)

## Setup

### 1. Clone and Install Dependencies

```bash
git clone <your-repo-url>
cd <repo-name>
cd backend
pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file in the backend directory:

```bash
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Qdrant Configuration
QDRANT_URL=your_qdrant_cluster_url
QDRANT_API_KEY=your_qdrant_api_key
QDRANT_COLLECTION_NAME=book_content

# Database Configuration
DATABASE_URL=your_neon_postgres_connection_string

# Optional: Server Configuration
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
LOG_LEVEL=INFO
```

### 3. Start the Backend Service

```bash
cd api/src
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Ingesting Documentation

To index your Docusaurus documentation:

```bash
curl -X POST http://localhost:8000/api/v1/ingest
```

Or trigger ingestion from your Docusaurus docs directory:

```python
from backend.src.services.ingestion_service import IngestionService

ingestion_service = IngestionService()
result = await ingestion_service.ingest_from_docusaurus_docs("website/docs")
```

## Using the API

### Query Endpoint

Query the RAG system:

```bash
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the main concept of this book?",
    "selected_text": null,
    "context_limit": 5
  }'
```

### Chat Endpoint

Engage in a conversation:

```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Explain the key concepts",
    "conversation_history": [],
    "selected_text": null,
    "session_id": "unique-session-id"
  }'
```

## Frontend Integration

The chat widget is automatically integrated with Docusaurus. The JavaScript loader (`frontend/static/js/chat-widget-loader.js`) will add the chat interface to all pages.

## Testing the System

### Health Check

Verify the system is running:

```bash
curl http://localhost:8000/api/v1/health
```

### Available Sources

Check which documents are indexed:

```bash
curl http://localhost:8000/api/v1/sources
```

## Running Tests

Run the unit tests:

```bash
cd backend
pip install pytest pytest-asyncio
python -m pytest tests/unit/ -v
```

Run the integration tests:

```bash
python -m pytest tests/integration/ -v
```

## Validation Checklist

- [ ] Backend API is running and accessible
- [ ] Environment variables are properly configured
- - [ ] OpenAI API key is valid and accessible
- - [ ] Qdrant connection is established
- - [ ] Database connection is established
- [ ] Documents can be ingested successfully
- - [ ] Sample documents from website/docs can be processed
- - [ ] Ingestion endpoint returns success response
- [ ] Query endpoint returns relevant responses
- - [ ] Queries return contextual answers
- - [ ] Retrieved context is properly grounded
- [ ] Chat endpoint maintains conversation context
- - [ ] Conversation history is preserved
- - [ ] Responses are consistent with context
- [ ] Frontend widget loads on Docusaurus pages
- - [ ] Chat interface is visible and functional
- - [ ] Text selection detection works
- [ ] Rate limiting is applied to endpoints
- - [ ] Excessive requests are throttled appropriately
- [ ] Error handling works correctly
- - [ ] Invalid queries return proper error messages
- - [ ] Missing context is handled gracefully