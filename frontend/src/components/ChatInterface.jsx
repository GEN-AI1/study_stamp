import React, { useState, useRef, useEffect } from 'react';
import ChatMessage from './ChatMessage';
import LoadingSpinner from './LoadingSpinner';
import { sendMessage } from '../api/api';
import './ChatInterface.css';

export default function ChatInterface({ isReady }) {
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState('');
    const messagesEndRef = useRef(null);
    const inputRef = useRef(null);

    // Auto-scroll to bottom when new messages arrive
    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages]);

    // Focus input when ready
    useEffect(() => {
        if (isReady) {
            inputRef.current?.focus();
        }
    }, [isReady]);

    const handleSubmit = async (e) => {
        e.preventDefault();

        const userMessage = input.trim();
        if (!userMessage || isLoading) return;

        setInput('');
        setError('');

        // Add user message
        const newUserMessage = {
            role: 'user',
            content: userMessage,
            timestamp: new Date().toISOString()
        };
        setMessages(prev => [...prev, newUserMessage]);
        setIsLoading(true);

        try {
            const response = await sendMessage(userMessage);

            // Add assistant message
            const assistantMessage = {
                role: 'assistant',
                content: response.response,
                sources: response.sources,
                timestamp: new Date().toISOString()
            };
            setMessages(prev => [...prev, assistantMessage]);
        } catch (err) {
            setError(err.message);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="chat-interface">
            {/* Messages Area */}
            <div className="messages-container">
                {messages.length === 0 ? (
                    <div className="empty-state">
                        <div className="empty-icon">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
                                <path d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                            </svg>
                        </div>
                        <h2 className="empty-title">
                            {isReady ? 'Start a conversation' : 'Load a playlist to begin'}
                        </h2>
                        <p className="empty-description">
                            {isReady
                                ? 'Ask questions about the videos in your loaded playlist. I\'ll search through the transcripts to find relevant answers.'
                                : 'Enter a YouTube playlist URL in the sidebar and process it to enable chat functionality.'}
                        </p>
                        {isReady && (
                            <div className="suggestions">
                                <p className="suggestions-label">Try asking:</p>
                                <div className="suggestion-chips">
                                    <button
                                        className="suggestion-chip"
                                        onClick={() => setInput('What are the main topics covered in this playlist?')}
                                    >
                                        What are the main topics covered?
                                    </button>
                                    <button
                                        className="suggestion-chip"
                                        onClick={() => setInput('Can you summarize the key points from these videos?')}
                                    >
                                        Summarize the key points
                                    </button>
                                    <button
                                        className="suggestion-chip"
                                        onClick={() => setInput('What did the speaker say about the most important concept?')}
                                    >
                                        Most important concept discussed
                                    </button>
                                </div>
                            </div>
                        )}
                    </div>
                ) : (
                    <div className="messages-list">
                        {messages.map((message, index) => (
                            <ChatMessage key={index} message={message} />
                        ))}

                        {/* Loading indicator */}
                        {isLoading && (
                            <div className="loading-message slide-up">
                                <div className="message-avatar assistant">
                                    <svg viewBox="0 0 24 24" fill="currentColor">
                                        <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z" />
                                    </svg>
                                </div>
                                <div className="typing-indicator">
                                    <span></span>
                                    <span></span>
                                    <span></span>
                                </div>
                            </div>
                        )}

                        <div ref={messagesEndRef} />
                    </div>
                )}
            </div>

            {/* Error Message */}
            {error && (
                <div className="chat-error fade-in">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <circle cx="12" cy="12" r="10" />
                        <line x1="15" y1="9" x2="9" y2="15" />
                        <line x1="9" y1="9" x2="15" y2="15" />
                    </svg>
                    <span>{error}</span>
                    <button onClick={() => setError('')}>×</button>
                </div>
            )}

            {/* Input Area */}
            <div className={`input-container ${!isReady ? 'disabled' : ''}`}>
                <form onSubmit={handleSubmit}>
                    <div className="chat-input-wrapper">
                        <textarea
                            ref={inputRef}
                            value={input}
                            onChange={(e) => setInput(e.target.value)}
                            onKeyDown={(e) => {
                                if (e.key === 'Enter' && !e.shiftKey) {
                                    e.preventDefault();
                                    handleSubmit(e);
                                }
                            }}
                            placeholder={isReady ? 'Ask a question about the playlist...' : 'Load a playlist first...'}
                            className="chat-input"
                            disabled={!isReady || isLoading}
                            rows={1}
                        />
                        <button
                            type="submit"
                            className="send-btn"
                            disabled={!isReady || isLoading || !input.trim()}
                        >
                            {isLoading ? (
                                <span className="btn-spinner"></span>
                            ) : (
                                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                    <path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z" />
                                </svg>
                            )}
                        </button>
                    </div>
                </form>
                <p className="input-hint">
                    {isReady ? 'Press Enter to send, Shift+Enter for new line' : 'Process a playlist to enable chat'}
                </p>
            </div>
        </div>
    );
}
