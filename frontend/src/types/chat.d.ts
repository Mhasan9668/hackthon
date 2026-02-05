// Type definitions for chat functionality

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  sources?: string[];
  selectedText?: string;
  isError?: boolean;
  isLoading?: boolean;
}

export interface ChatMessageRequest {
  query: string;
  selected_text?: string;
  session_id?: string;
  conversation_history?: Array<{role: string; content: string}>;
}

export interface ChatMessageResponse {
  response: string;
  sources: string[];
  session_id: string;
  query: string;
  selected_text?: string;
}

export interface QueryRequest {
  query: string;
  selected_text?: string;
  context_limit?: number;
}

export interface QueryResponse {
  query: string;
  response: string;
  sources: string[];
  selected_text?: string;
  retrieved_context: Array<{
    id: string;
    content: string;
    source_document: string;
    source_page?: number;
    relevance_score: number;
  }>;
}