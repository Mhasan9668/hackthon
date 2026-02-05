---
title: RAG System Architecture Overview
sidebar_label: RAG System Overview
sidebar_position: 1
description: Understanding the architecture of the Retrieval-Augmented Generation system
---

# RAG System Architecture Overview

## Introduction

The Retrieval-Augmented Generation (RAG) system provides an intelligent Q&A interface for the documentation book. It combines vector search with generative AI to deliver accurate, contextually relevant answers to user questions based on the book's content.

## System Architecture

The RAG system is composed of several interconnected components:

### Backend Components

#### FastAPI Application
- **Main Application**: Located at `api/src/main.py`, it serves as the central hub for API requests
- **Middleware**: Handles CORS, authentication, and request logging
- **Routing**: Manages API versioning and endpoint organization

#### RAG Service
- **Core Logic**: Implemented in `backend/src/services/rag_service.py`
- **Functions**: Query processing, context retrieval, response generation
- **Features**: Content grounding validation, conversation history management

#### Vector Store Service
- **Technology**: Qdrant Cloud for vector storage and similarity search
- **Functions**: Embedding generation, storage, and retrieval
- **Location**: `backend/src/services/vector_store_service.py`

#### Ingestion Service
- **Function**: Processes `.md` files and stores them in the vector store
- **Features**: Text chunking, metadata extraction, document change detection
- **Location**: `backend/src/services/ingestion_service.py`

### Frontend Components

#### Chat Widget
- **UI Components**: React-based interface including `ChatWidget`, `ChatMessage`, and `ChatInput`
- **Files**: Located in `frontend/src/components/ChatWidget/`
- **Features**: Text selection detection, responsive design, conversation history

#### API Hook
- **Function**: Manages communication between frontend and backend
- **File**: `frontend/src/hooks/useChatAPI.ts`
- **Features**: Error handling, loading states, request/response formatting

## Content Flow

### Document Ingestion
1. Markdown files from `website/docs/` are processed
2. Content is chunked into semantically meaningful segments
3. Each chunk is converted to an embedding using OpenAI's API
4. Embeddings are stored in Qdrant Cloud with metadata

### Query Processing
1. User submits a question via the chat interface
2. Question is converted to an embedding
3. Vector store performs similarity search against document embeddings
4. Most relevant content chunks are retrieved
5. LLM generates a response based on the query and retrieved context
6. Response is validated for proper grounding in the retrieved content

### Selected Text Override
1. When user selects text on a page, that content is highlighted
2. Selected text is included as high-priority context
3. RAG system prioritizes the selected text when generating responses
4. This allows for focused Q&A on specific content sections

## Technologies Used

- **Backend**: FastAPI, SQLAlchemy, asyncpg
- **AI/ML**: OpenAI API, Qdrant vector store
- **Frontend**: React, TypeScript
- **Database**: Neon Serverless Postgres
- **Deployment**: GitHub Pages for frontend, cloud provider for backend

## Security Considerations

- API keys are managed through environment variables
- All user inputs are sanitized before processing
- Rate limiting prevents abuse of the system
- Content grounding ensures responses are based only on provided documentation