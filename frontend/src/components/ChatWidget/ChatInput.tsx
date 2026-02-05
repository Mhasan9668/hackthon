import React, { useState, KeyboardEvent } from 'react';

interface ChatInputProps {
  onSubmit: (input: string) => void;
  isLoading: boolean;
  selectedText?: string | null;
}

export const ChatInput: React.FC<ChatInputProps> = ({ onSubmit, isLoading, selectedText }) => {
  const [inputValue, setInputValue] = useState('');

  const handleSubmit = () => {
    if (inputValue.trim() && !isLoading) {
      onSubmit(inputValue);
      setInputValue('');
    }
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className="chat-input-component">
      {selectedText && (
        <div className="selected-text-notification">
          <span className="selected-text-icon">📌</span>
          <span className="selected-text-preview">
            Using selected text: "{selectedText.substring(0, 50)}{selectedText.length > 50 ? '...' : ''}"
          </span>
        </div>
      )}
      <div className="chat-input-wrapper">
        <input
          type="text"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={selectedText ? "Ask about the selected text..." : "Ask about the book content..."}
          disabled={isLoading}
          className="chat-input"
          aria-label="Type your message"
        />
        <button
          onClick={handleSubmit}
          disabled={!inputValue.trim() || isLoading}
          className="chat-submit-button"
          aria-label="Send message"
        >
          {isLoading ? (
            <span className="loading-spinner">⏳</span>
          ) : (
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M22 2L11 13M22 2L15 22L11 13M11 13L2 9L22 2" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
          )}
        </button>
      </div>
    </div>
  );
};