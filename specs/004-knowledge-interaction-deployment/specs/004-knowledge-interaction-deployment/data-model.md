# Data Model: RAG System for Docusaurus Book

## Entities

### ChatSession
- **Name**: ChatSession
- **Fields**:
  - id: UUID (unique identifier for the session)
  - user_id: String (optional, for logged-in users)
  - session_token: String (identifier for anonymous sessions)
  - created_at: DateTime (timestamp of session creation)
  - updated_at: DateTime (timestamp of last activity)
  - metadata: JSON (additional session information)

### ChatMessage
- **Name**: ChatMessage
- **Fields**:
  - id: UUID (unique identifier for the message)
  - session_id: UUID (foreign key to ChatSession)
  - role: String (either "user" or "assistant")
  - content: String (the message content)
  - timestamp: DateTime (when the message was created)
  - metadata: JSON (additional message information like citations)

### RetrievedChunk
- **Name**: RetrievedChunk
- **Fields**:
  - id: UUID (unique identifier for the chunk)
  - content: String (the text content of the chunk)
  - source_document: String (path to the source document)
  - source_page: Integer (page number if applicable)
  - relevance_score: Float (similarity score from vector search)
  - embedding_vector: Array<Float> (the vector embedding of the content)

### QueryResult
- **Name**: QueryResult
- **Fields**:
  - id: UUID (unique identifier for the result)
  - session_id: UUID (foreign key to ChatSession)
  - query_text: String (original user query)
  - selected_text: String (optional text selected by user)
  - retrieved_chunks: Array<Reference> (references to RetrievedChunk objects)
  - generated_response: String (the AI-generated response)
  - timestamp: DateTime (when the query was processed)
  - metadata: JSON (additional information like processing time, tokens used)

### DocumentMetadata
- **Name**: DocumentMetadata
- **Fields**:
  - id: UUID (unique identifier for the document)
  - filepath: String (path to the document in the book)
  - title: String (document title)
  - checksum: String (to detect changes)
  - last_indexed: DateTime (when the document was last processed)
  - chunk_count: Integer (number of chunks for this document)

## Relationships

- **ChatSession** 1 -- * **ChatMessage** (one session has many messages)
- **ChatSession** 1 -- * **QueryResult** (one session has many query results)
- **QueryResult** * -- * **RetrievedChunk** (many-to-many through query_results_retrieved_chunks)
- **DocumentMetadata** 1 -- * **RetrievedChunk** (one document has many chunks)

## Validation Rules

- ChatSession must have either user_id or session_token
- ChatMessage role must be either "user" or "assistant"
- RetrievedChunk relevance_score must be between 0 and 1
- QueryResult must have at least one retrieved chunk when generated_response exists
- DocumentMetadata filepath must be unique

## State Transitions

- **ChatSession**: Active → Inactive (after period of inactivity)
- **DocumentMetadata**: Pending Index → Indexed (after successful processing)
- **DocumentMetadata**: Indexed → Outdated (when source document changes)