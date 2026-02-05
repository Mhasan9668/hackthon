import React from 'react';
import { ChatMessage as ChatMessageType } from '../../types/chat';

interface ChatMessageProps {
  message: ChatMessageType;
}

export const ChatMessage: React.FC<ChatMessageProps> = ({ message }) => {
  const isUser = message.role === 'user';
  const isAssistant = message.role === 'assistant';

  // Format timestamp
  const formatTime = (timestamp: string) => {
    return new Date(timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className={`chat-message ${isUser ? 'user-message' : 'assistant-message'}`}>
      <div className="message-content">
        {isUser ? (
          <>
            <div className="user-icon">👤</div>
            <div className="message-bubble user-bubble">
              <p className="message-text">{message.content}</p>
              {message.selectedText && (
                <div className="selected-text-context">
                  <small>Context: "{message.selectedText.substring(0, 100)}{message.selectedText.length > 100 ? '...' : ''}"</small>
                </div>
              )}
              <div className="message-meta">
                <span className="message-time">{formatTime(message.timestamp)}</span>
              </div>
            </div>
          </>
        ) : (
          <>
            <div className="assistant-icon">🤖</div>
            <div className={`message-bubble assistant-bubble ${message.isError ? 'error-bubble' : ''} ${message.isLoading ? 'loading-bubble' : ''}`}>
              {message.isLoading ? (
                <div className="loading-indicator">
                  <div className="loading-dot"></div>
                  <div className="loading-dot"></div>
                  <div className="loading-dot"></div>
                </div>
              ) : (
                <>
                  <p className="message-text">{message.content}</p>
                  {message.sources && message.sources.length > 0 && (
                    <div className="sources-section">
                      <small>Sources:</small>
                      <ul className="sources-list">
                        {message.sources.slice(0, 3).map((source, index) => (
                          <li key={index} className="source-item">
                            {source.replace('website/docs/', '').replace('.md', '')}
                          </li>
                        ))}
                        {message.sources.length > 3 && (
                          <li className="source-item">... and {message.sources.length - 3} more</li>
                        )}
                      </ul>
                    </div>
                  )}
                  <div className="message-meta">
                    <span className="message-time">{formatTime(message.timestamp)}</span>
                  </div>
                </>
              )}
            </div>
          </>
        )}
      </div>
    </div>
  );
};