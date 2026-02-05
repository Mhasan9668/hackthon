# Quickstart Guide: RAG System for Docusaurus Book

## Overview
This guide helps you get started with the integrated Retrieval-Augmented Generation (RAG) system for the Docusaurus book. The system enables contextual Q&A over full-book content and user-selected text using OpenAI, FastAPI, Neon Postgres, and Qdrant Cloud.

## Prerequisites
Before getting started, ensure you have:
- Python 3.11+ installed
- Access to OpenAI API key
- Access to Qdrant Cloud (free tier)
- Access to Neon Serverless Postgres (free tier)
- Node.js for Docusaurus integration

## Architecture Components

### Backend Services
- **FastAPI Application**: Handles API requests and orchestrates the RAG pipeline
- **Vector Store Service**: Manages document embeddings in Qdrant Cloud
- **Database Service**: Stores chat sessions and metadata in Neon Postgres
- **RAG Service**: Coordinates retrieval and generation processes

### Frontend Components
- **Chat Widget**: Embedded React component in Docusaurus pages
- **Text Selection Handler**: Detects and processes selected text
- **API Client**: Communicates with backend services

## Setup Process

### 1. Environment Configuration
Set up the following environment variables:
```
OPENAI_API_KEY=your_openai_api_key
QDRANT_URL=your_qdrant_cluster_url
QDRANT_API_KEY=your_qdrant_api_key
DATABASE_URL=your_neon_postgres_connection_string
```

### 2. Document Ingestion
The system will automatically ingest all `.md` files from the Docusaurus docs directory, chunk them appropriately, and store vector embeddings in Qdrant.

### 3. API Endpoints
Key endpoints include:
- `POST /api/v1/chat`: Process chat messages with conversation context
- `POST /api/v1/query`: Process single queries with optional selected text
- `GET /api/v1/sessions/{session_id}/messages`: Retrieve chat history

## Usage Modes

### Full-Book Queries
When users ask questions without selecting text, the system retrieves relevant content from the entire book and generates responses grounded in that content.

### Selected-Text Queries
When users select text on a page and ask questions about it, the system prioritizes that selected text over the broader book context.

## Integration with Docusaurus
The chat widget is designed to be seamlessly integrated into Docusaurus pages without affecting the existing documentation structure. It appears as an overlay that can be toggled open/closed.

## Development Workflow

1. Set up environment variables
2. Run database migrations
3. Ingest documents into vector store
4. Start the FastAPI backend
5. Integrate frontend components into Docusaurus
6. Test both full-book and selected-text query modes

## Troubleshooting

Common issues and solutions:
- If queries return no results: Check document ingestion status and embedding quality
- If responses are slow: Verify vector store connectivity and API rate limits
- If selected text isn't prioritized: Confirm the selected text is being sent with requests