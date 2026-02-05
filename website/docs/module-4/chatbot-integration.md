---
title: Chatbot Integration Guide
sidebar_label: Chatbot Integration
sidebar_position: 2
description: Guide for integrating the chatbot widget into Docusaurus pages
---

# Chatbot Integration Guide

## Overview

This guide explains how to integrate the chatbot widget into your Docusaurus documentation site. The widget provides an interactive Q&A interface that allows users to ask questions about the book content directly from any page.

## Widget Installation

### Automatic Integration

The chat widget is designed to automatically integrate with Docusaurus pages. The loader script in `frontend/static/js/chat-widget-loader.js` dynamically adds the chat interface to your site.

### Manual Integration Steps

1. **Include the loader script** in your Docusaurus site:
   - Place the `chat-widget-loader.js` file in your `static/js/` directory
   - The script will automatically initialize when the page loads

2. **Configure the API endpoint** (optional):
   ```javascript
   window.CHAT_WIDGET_CONFIG = {
       apiUrl: 'https://your-backend-domain.com/api'
   };
   ```

3. **Customize appearance** (optional):
   - The widget comes with default styling that matches most documentation themes
   - You can override styles by modifying the CSS in the loader script

## Widget Features

### Text Selection Integration

The chatbot automatically detects when users select text on the page:

1. **Selection Detection**: The widget listens for `mouseup` and `keyup` events to detect text selection
2. **Context Priority**: When text is selected, it's prioritized in the query context
3. **Visual Feedback**: Selected text is indicated in the chat interface

### Responsive Design

- **Positioning**: The widget appears as a floating button in the bottom-right corner
- **Size**: Expands to a full chat interface when opened
- **Mobile Support**: Adapts to smaller screen sizes

### Conversation Features

- **History**: Maintains conversation context across messages
- **Sources**: Citations show which documents informed the response
- **Loading States**: Visual indicators during processing

## API Endpoints

The widget communicates with your backend through these endpoints:

### Chat Endpoint
- **Method**: POST
- **URL**: `/api/v1/chat`
- **Payload**:
  ```json
  {
    "query": "User's question",
    "selected_text": "Optionally selected text from the page",
    "session_id": "Unique session identifier",
    "conversation_history": [
      {
        "role": "user|assistant",
        "content": "Previous message content"
      }
    ]
  }
  ```

### Query Endpoint
- **Method**: POST
- **URL**: `/api/v1/query`
- **Payload**:
  ```json
  {
    "query": "User's question",
    "selected_text": "Optionally selected text from the page",
    "context_limit": 5
  }
  ```

## Customization Options

### Styling

The widget comes with default styles that can be customized:

1. **Colors**: Modify the CSS variables in the loader script
2. **Position**: Adjust the positioning in the `.chat-widget` class
3. **Size**: Change the dimensions in `.chat-container`

### Behavior

1. **Opening/Closing**: The widget toggles with the floating button
2. **Auto-focus**: Input field automatically focuses when opened
3. **Scrolling**: Messages automatically scroll to the latest

## Security Considerations

- **CORS**: The widget respects your backend's CORS configuration
- **API Keys**: All sensitive keys are stored server-side
- **Input Sanitization**: User inputs are validated before processing

## Troubleshooting

### Widget Not Appearing

- Verify the loader script is included in your site
- Check browser console for JavaScript errors
- Ensure your site allows external script execution

### API Connection Issues

- Verify your backend API is accessible
- Check that CORS headers are properly configured
- Confirm API endpoint URLs are correct

### Text Selection Not Working

- Ensure your page content is selectable (not disabled by CSS)
- Check that event listeners are not being blocked
- Verify the selection detection logic is functioning

## Performance

- **Lazy Loading**: Widget resources are loaded only when needed
- **Efficient Queries**: Vector searches are optimized for speed
- **Caching**: Responses may be cached to improve performance