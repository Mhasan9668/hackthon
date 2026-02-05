import { useState } from 'react';
import { ChatMessageRequest, ChatMessageResponse } from '../types/chat';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || '/api';

interface SendMessageParams {
  query: string;
  selected_text?: string;
  session_id?: string;
  conversation_history?: Array<{role: string; content: string}>;
}

export const useChatAPI = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const sendMessage = async (params: SendMessageParams): Promise<ChatMessageResponse> => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE_URL}/v1/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: params.query,
          selected_text: params.selected_text,
          session_id: params.session_id,
          conversation_history: params.conversation_history || []
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data: ChatMessageResponse = await response.json();
      return data;
    } catch (err) {
      console.error('Error sending message:', err);
      setError(err instanceof Error ? err.message : 'Unknown error occurred');
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const sendQuery = async (params: Omit<SendMessageParams, 'conversation_history'>): Promise<any> => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE_URL}/v1/query`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: params.query,
          selected_text: params.selected_text,
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (err) {
      console.error('Error sending query:', err);
      setError(err instanceof Error ? err.message : 'Unknown error occurred');
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const getHealth = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/v1/health`);
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      return await response.json();
    } catch (err) {
      console.error('Error getting health:', err);
      setError(err instanceof Error ? err.message : 'Unknown error occurred');
      throw err;
    }
  };

  return {
    sendMessage,
    sendQuery,
    getHealth,
    loading,
    error
  };
};