/**
 * Chat Widget Loader for Docusaurus Integration
 * Dynamicaly loads the chat widget onto Docusaurus pages
 */

(function() {
    // Configuration
    const CONFIG = {
        apiUrl: window.CHAT_WIDGET_CONFIG?.apiUrl || '/api',
        containerId: 'chat-widget-container',
        widgetClass: 'docusaurus-chat-widget'
    };

    // Check if widget is already loaded
    if (document.querySelector(`.${CONFIG.widgetClass}`)) {
        console.warn('Chat widget already loaded');
        return;
    }

    // Create and inject the chat widget styles
    function injectStyles() {
        const styleId = 'chat-widget-styles';
        if (document.getElementById(styleId)) return;

        const css = `
            .chat-widget {
                position: fixed;
                bottom: 20px;
                right: 20px;
                z-index: 10000;
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
            }

            .chat-widget-closed .chat-widget-toggle {
                position: fixed;
                bottom: 20px;
                right: 20px;
                width: 60px;
                height: 60px;
                border-radius: 50%;
                background-color: #2563eb;
                color: white;
                border: none;
                cursor: pointer;
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
                display: flex;
                align-items: center;
                justify-content: center;
                z-index: 10000;
                font-size: 24px;
            }

            .chat-widget-open .chat-container {
                position: fixed;
                bottom: 20px;
                right: 20px;
                width: 400px;
                height: 600px;
                background: white;
                border-radius: 12px;
                box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
                display: flex;
                flex-direction: column;
                overflow: hidden;
                z-index: 10000;
                border: 1px solid #e5e7eb;
            }

            .chat-header {
                padding: 16px;
                background-color: #f9fafb;
                border-bottom: 1px solid #e5e7eb;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }

            .chat-header h3 {
                margin: 0;
                font-size: 16px;
                font-weight: 600;
                color: #1f2937;
            }

            .chat-actions {
                display: flex;
                align-items: center;
                gap: 8px;
            }

            .selected-text-indicator {
                font-size: 12px;
                color: #6b7280;
                background-color: #f3f4f6;
                padding: 2px 6px;
                border-radius: 12px;
            }

            .chat-close {
                background: none;
                border: none;
                font-size: 24px;
                cursor: pointer;
                color: #6b7280;
                width: 30px;
                height: 30px;
                display: flex;
                align-items: center;
                justify-content: center;
                border-radius: 50%;
            }

            .chat-close:hover {
                background-color: #f3f4f6;
                color: #1f2937;
            }

            .chat-messages {
                flex: 1;
                overflow-y: auto;
                padding: 16px;
                background-color: #ffffff;
            }

            .welcome-message {
                text-align: center;
                color: #6b7280;
                font-size: 14px;
                margin: 20px 0;
            }

            .selected-text-preview {
                background-color: #f3f4f6;
                padding: 8px;
                border-radius: 6px;
                margin-top: 8px;
                font-size: 12px;
                text-align: left;
            }

            .chat-message {
                margin-bottom: 16px;
                display: flex;
            }

            .user-message {
                justify-content: flex-end;
            }

            .assistant-message {
                justify-content: flex-start;
            }

            .message-content {
                display: flex;
                align-items: flex-start;
                max-width: 85%;
            }

            .user-icon, .assistant-icon {
                margin-right: 8px;
                font-size: 16px;
                flex-shrink: 0;
            }

            .message-bubble {
                padding: 12px 16px;
                border-radius: 18px;
                position: relative;
                word-wrap: break-word;
                overflow-wrap: break-word;
            }

            .user-bubble {
                background-color: #2563eb;
                color: white;
                border-bottom-right-radius: 4px;
            }

            .assistant-bubble {
                background-color: #f3f4f6;
                color: #1f2937;
                border-bottom-left-radius: 4px;
            }

            .error-bubble {
                background-color: #fee2e2;
                color: #dc2626;
            }

            .loading-bubble {
                background-color: #f3f4f6;
                display: flex;
                align-items: center;
            }

            .loading-indicator {
                display: flex;
                gap: 4px;
            }

            .loading-dot {
                width: 8px;
                height: 8px;
                background-color: #9ca3af;
                border-radius: 50%;
                animation: bounce 1.5s infinite ease-in-out;
            }

            .loading-dot:nth-child(2) {
                animation-delay: 0.2s;
            }

            .loading-dot:nth-child(3) {
                animation-delay: 0.4s;
            }

            @keyframes bounce {
                0%, 80%, 100% { transform: translateY(0); }
                40% { transform: translateY(-5px); }
            }

            .message-text {
                margin: 0;
                line-height: 1.5;
            }

            .sources-section {
                margin-top: 8px;
                padding-top: 8px;
                border-top: 1px solid #e5e7eb;
            }

            .sources-list {
                list-style: none;
                padding: 0;
                margin: 4px 0 0 0;
            }

            .source-item {
                font-size: 12px;
                color: #4f46e5;
                margin: 2px 0;
            }

            .selected-text-context {
                margin-top: 4px;
                font-size: 12px;
                color: #6b7280;
            }

            .message-meta {
                margin-top: 4px;
                text-align: right;
            }

            .message-time {
                font-size: 11px;
                color: #9ca3af;
            }

            .chat-input-container {
                padding: 16px;
                background-color: #f9fafb;
                border-top: 1px solid #e5e7eb;
            }

            .selected-text-notification {
                background-color: #dbeafe;
                border: 1px solid #bfdbfe;
                border-radius: 8px;
                padding: 8px;
                margin-bottom: 8px;
                display: flex;
                align-items: center;
                gap: 6px;
                font-size: 12px;
            }

            .selected-text-icon {
                font-size: 14px;
            }

            .chat-input-wrapper {
                display: flex;
                gap: 8px;
            }

            .chat-input {
                flex: 1;
                padding: 12px 16px;
                border: 1px solid #d1d5db;
                border-radius: 24px;
                font-size: 14px;
                outline: none;
            }

            .chat-input:focus {
                border-color: #2563eb;
                box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
            }

            .chat-submit-button {
                width: 44px;
                height: 44px;
                border-radius: 50%;
                background-color: #2563eb;
                color: white;
                border: none;
                cursor: pointer;
                display: flex;
                align-items: center;
                justify-content: center;
            }

            .chat-submit-button:disabled {
                background-color: #d1d5db;
                cursor: not-allowed;
            }

            .loading-spinner {
                font-size: 16px;
            }
        `;

        const style = document.createElement('style');
        style.id = styleId;
        style.textContent = css;
        document.head.appendChild(style);
    }

    // Create the chat widget container
    function createWidgetContainer() {
        const container = document.createElement('div');
        container.id = CONFIG.containerId;
        container.className = CONFIG.widgetClass;
        container.innerHTML = '<!-- Chat widget will be mounted here -->';
        document.body.appendChild(container);

        return container;
    }

    // Initialize the chat widget
    function initializeWidget() {
        // Inject styles first
        injectStyles();

        // Create container
        createWidgetContainer();

        console.log('Chat widget initialized');
    }

    // Load React and ReactDOM if not already present
    function loadReact() {
        return new Promise((resolve, reject) => {
            if (window.React && window.ReactDOM) {
                resolve();
                return;
            }

            // Create script elements for React and ReactDOM
            const reactScript = document.createElement('script');
            reactScript.src = 'https://unpkg.com/react@18/umd/react.production.min.js';
            reactScript.crossOrigin = 'anonymous';

            const reactDOMScript = document.createElement('script');
            reactDOMScript.src = 'https://unpkg.com/react-dom@18/umd/react-dom.production.min.js';
            reactDOMScript.crossOrigin = 'anonymous';

            let loadedCount = 0;
            const checkLoaded = () => {
                loadedCount++;
                if (loadedCount === 2 && window.React && window.ReactDOM) {
                    resolve();
                }
            };

            reactScript.onload = checkLoaded;
            reactDOMScript.onload = checkLoaded;

            reactScript.onerror = reject;
            reactDOMScript.onerror = reject;

            document.head.appendChild(reactScript);
            document.head.appendChild(reactDOMScript);
        });
    }

    // Main initialization
    function init() {
        // Wait for DOM to be ready
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', () => {
                loadReact().then(initializeWidget).catch(console.error);
            });
        } else {
            loadReact().then(initializeWidget).catch(console.error);
        }
    }

    // Start initialization
    init();

})();