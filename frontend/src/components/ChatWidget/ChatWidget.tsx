import React, { useState, useEffect, useRef } from 'react';
import { ChatMessage } from './ChatMessage';
import { ChatInput } from './ChatInput';
import { useChatAPI } from '../../hooks/useChatAPI';
import { ChatMessage as ChatMessageType } from '../../types/chat';

interface ChatWidgetProps {
  /**
   * Optional document source for context
   */
  documentSource?: string;

  /**
   * Callback for when the widget is closed
   */
  onClose?: () => void;
}

export const ChatWidget: React.FC<ChatWidgetProps> = ({ documentSource, onClose }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState<ChatMessageType[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [selectedText, setSelectedText] = useState<string | null>(null);
  const [sessionId, setSessionId] = useState<string>(() => {
    // Generate or retrieve session ID
    const savedSession = localStorage.getItem('chat-session-id');
    if (savedSession) return savedSession;

    const newSessionId = `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    localStorage.setItem('chat-session-id', newSessionId);
    return newSessionId;
  });

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const { sendMessage } = useChatAPI();

  // Function to get selected text from the page
  const getSelectedText = (): string => {
    const selection = window.getSelection();
    if (selection && selection.toString().trim() !== '') {
      return selection.toString().trim();
    }
    return '';
  };

  // Handle text selection on the page
  useEffect(() => {
    const handleSelectionChange = () => {
      const selected = getSelectedText();
      setSelectedText(selected || null);
    };

    // Listen for mouseup and keyup events to catch text selection
    document.addEventListener('mouseup', handleSelectionChange);
    document.addEventListener('keyup', handleSelectionChange);

    return () => {
      document.removeEventListener('mouseup', handleSelectionChange);
      document.removeEventListener('keyup', handleSelectionChange);
    };
  }, []);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSubmit = async (input: string) => {
    if (!input.trim() || isLoading) return;

    // Add user message to the chat
    const userMessage: ChatMessageType = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
      timestamp: new Date().toISOString(),
      sources: [],
      selectedText: selectedText || undefined
    };

    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);

    try {
      // Send message to the API
      const response = await sendMessage({
        query: input,
        selected_text: selectedText || undefined,
        session_id: sessionId,
        conversation_history: messages.map(msg => ({
          role: msg.role,
          content: msg.content
        }))
      });

      // Add assistant response to the chat
      const assistantMessage: ChatMessageType = {
        id: `resp_${Date.now()}`,
        role: 'assistant',
        content: response.response,
        timestamp: new Date().toISOString(),
        sources: response.sources || [],
        selectedText: selectedText || undefined
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error sending message:', error);

      // Add error message to the chat
      const errorMessage: ChatMessageType = {
        id: `error_${Date.now()}`,
        role: 'assistant',
        content: 'Sorry, I encountered an error processing your request. Please try again.',
        timestamp: new Date().toISOString(),
        sources: [],
        isError: true
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
      setSelectedText(null); // Clear selected text after sending
    }
  };

  const toggleWidget = () => {
    setIsOpen(!isOpen);
  };

  const closeWidget = () => {
    setIsOpen(false);
    if (onClose) onClose();
  };

  return (
    <div className={`chat-widget ${isOpen ? 'chat-widget-open' : 'chat-widget-closed'}`}>
      {/* Chat Widget Button */}
      {!isOpen && (
        <button
          className="chat-widget-toggle"
          onClick={toggleWidget}
          aria-label="Open chat"
        >
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M21 15C21 15.5304 20.7893 16.0391 20.4142 16.4142C20.0391 16.7893 19.5304 17 19 17H16.58L15.16 19.64C14.9859 20.0085 14.6965 20.3045 14.34 20.4743C13.9834 20.6441 13.5826 20.6752 13.2 20.56C12.8174 20.4448 12.4891 20.1922 12.274 19.8498C12.059 19.5074 11.975 19.103 12.04 18.7L13.42 15H5C4.46957 15 3.96086 14.7893 3.58579 14.4142C3.21071 14.0391 3 13.5304 3 13V5C3 4.46957 3.21071 3.96086 3.58579 3.58579C3.96086 3.21071 4.46957 3 5 3H19C19.5304 3 20.0391 3.21071 20.4142 3.58579C20.7893 3.96086 21 4.46957 21 5V15Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            <path d="M18 21C18.5304 21 19.0391 20.7893 19.4142 20.4142C19.7893 20.0391 20 19.5304 20 19V17H18V21Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </button>
      )}

      {/* Chat Widget Container */}
      {isOpen && (
        <div className="chat-container">
          <div className="chat-header">
            <h3>Book Assistant</h3>
            <div className="chat-actions">
              <span className="selected-text-indicator" title={selectedText || undefined}>
                {selectedText && `Using selected text (${selectedText.length} chars)`}
              </span>
              <button
                className="chat-close"
                onClick={closeWidget}
                aria-label="Close chat"
              >
                ×
              </button>
            </div>
          </div>

          <div className="chat-messages">
            {messages.length === 0 ? (
              <div className="welcome-message">
                <p>Hello! I'm your book assistant. Ask me anything about the content you're reading.</p>
                {selectedText && (
                  <p className="selected-text-preview">
                    <strong>Selected text:</strong> "{selectedText.substring(0, 100)}{selectedText.length > 100 ? '...' : ''}"
                  </p>
                )}
              </div>
            ) : (
              messages.map((message) => (
                <ChatMessage
                  key={message.id}
                  message={message}
                />
              ))
            )}
            {isLoading && <ChatMessage
              message={{
                id: 'loading',
                role: 'assistant',
                content: 'Thinking...',
                timestamp: new Date().toISOString(),
                sources: [],
                isLoading: true
              }}
            />}
            <div ref={messagesEndRef} />
          </div>

          <div className="chat-input-container">
            <ChatInput
              onSubmit={handleSubmit}
              isLoading={isLoading}
              selectedText={selectedText}
            />
          </div>
        </div>
      )}
    </div>
  );
};