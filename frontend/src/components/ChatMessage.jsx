import React from 'react';
import ReactMarkdown from 'react-markdown';
import './ChatMessage.css';

export default function ChatMessage({ message }) {
    const { role, content, sources, timestamp } = message;
    const isUser = role === 'user';

    return (
        <div className={`chat-message ${isUser ? 'user' : 'assistant'} slide-up`}>
            <div className="message-avatar">
                {isUser ? (
                    <svg viewBox="0 0 24 24" fill="currentColor">
                        <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z" />
                    </svg>
                ) : (
                    <svg viewBox="0 0 24 24" fill="currentColor">
                        <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z" />
                    </svg>
                )}
            </div>

            <div className="message-content">
                <div className="message-header">
                    <span className="message-role">{isUser ? 'You' : 'Assistant'}</span>
                    {timestamp && (
                        <span className="message-time">
                            {new Date(timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                        </span>
                    )}
                </div>

                <div className="message-text">
                    {isUser ? (
                        <p>{content}</p>
                    ) : (
                        <ReactMarkdown>{content}</ReactMarkdown>
                    )}
                </div>

                {/* Sources */}
                {sources && sources.length > 0 && (
                    <div className="message-sources">
                        <span className="sources-label">Sources:</span>
                        <div className="sources-list">
                            {sources.map((source, index) => (
                                <a
                                    key={index}
                                    href={source.url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="source-link"
                                    title={source.title}
                                >
                                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                        <path d="M22 12c0 5.523-4.477 10-10 10S2 17.523 2 12 6.477 2 12 2s10 4.477 10 10z" />
                                        <path d="M10 8l6 4-6 4V8z" />
                                    </svg>
                                    <span>{source.title || source.video_id}</span>
                                </a>
                            ))}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}
