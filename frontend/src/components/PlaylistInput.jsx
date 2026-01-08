import React, { useState, useEffect, useRef } from 'react';
import { processPlaylist, getPlaylistStatus } from '../api/api';
import './PlaylistInput.css';

export default function PlaylistInput({ onReady, disabled }) {
    const [url, setUrl] = useState('');
    const [status, setStatus] = useState(null);
    const [isProcessing, setIsProcessing] = useState(false);
    const [error, setError] = useState('');
    const pollingRef = useRef(null);

    // Poll for status during processing
    useEffect(() => {
        if (isProcessing) {
            pollingRef.current = setInterval(async () => {
                try {
                    const statusData = await getPlaylistStatus();
                    setStatus(statusData);

                    if (statusData.status === 'completed') {
                        setIsProcessing(false);
                        clearInterval(pollingRef.current);
                        if (onReady) onReady(statusData);
                    } else if (statusData.status === 'error') {
                        setIsProcessing(false);
                        setError(statusData.message);
                        clearInterval(pollingRef.current);
                    }
                } catch (err) {
                    console.error('Polling error:', err);
                }
            }, 1000);
        }

        return () => {
            if (pollingRef.current) {
                clearInterval(pollingRef.current);
            }
        };
    }, [isProcessing, onReady]);

    const handleSubmit = async (e) => {
        e.preventDefault();

        if (!url.trim()) {
            setError('Please enter a YouTube playlist URL');
            return;
        }

        setError('');
        setIsProcessing(true);
        setStatus(null);

        try {
            await processPlaylist(url);
        } catch (err) {
            setError(err.message);
            setIsProcessing(false);
        }
    };

    const isValidUrl = url.includes('youtube.com') || url.includes('youtu.be');

    return (
        <div className={`playlist-input ${disabled ? 'disabled' : ''}`}>
            <h3 className="playlist-title">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M22 12c0 5.523-4.477 10-10 10S2 17.523 2 12 6.477 2 12 2s10 4.477 10 10z" />
                    <path d="M10 8l6 4-6 4V8z" />
                </svg>
                YouTube Playlist
            </h3>

            <form onSubmit={handleSubmit}>
                <div className="input-wrapper">
                    <input
                        type="url"
                        value={url}
                        onChange={(e) => setUrl(e.target.value)}
                        placeholder="Paste YouTube playlist URL..."
                        className={`url-input ${isValidUrl && url ? 'valid' : ''}`}
                        disabled={isProcessing}
                    />
                    <button
                        type="submit"
                        className="process-btn"
                        disabled={isProcessing || !url.trim()}
                    >
                        {isProcessing ? (
                            <span className="btn-spinner"></span>
                        ) : (
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                <path d="M5 12h14M12 5l7 7-7 7" />
                            </svg>
                        )}
                    </button>
                </div>
            </form>

            {/* Error Message */}
            {error && (
                <div className="error-message slide-up">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <circle cx="12" cy="12" r="10" />
                        <line x1="15" y1="9" x2="9" y2="15" />
                        <line x1="9" y1="9" x2="15" y2="15" />
                    </svg>
                    {error}
                </div>
            )}

            {/* Processing Status */}
            {status && isProcessing && (
                <div className="processing-status slide-up">
                    <div className="status-header">
                        <span className="status-icon pulse"></span>
                        <span className="status-text">Processing...</span>
                    </div>

                    <div className="progress-bar">
                        <div
                            className="progress-fill"
                            style={{ width: `${status.progress || 0}%` }}
                        ></div>
                    </div>

                    <p className="status-message">{status.message}</p>

                    {status.playlist_title && (
                        <div className="playlist-info">
                            <span className="info-label">Playlist:</span>
                            <span className="info-value">{status.playlist_title}</span>
                        </div>
                    )}
                </div>
            )}

            {/* Completed Status */}
            {status && status.status === 'completed' && !isProcessing && (
                <div className="completed-status slide-up">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
                        <path d="M22 4L12 14.01l-3-3" />
                    </svg>
                    <div className="completed-info">
                        <p className="completed-title">{status.playlist_title}</p>
                        <p className="completed-stats">
                            {status.processed_videos} videos • {status.chunks_created} chunks indexed
                        </p>
                    </div>
                </div>
            )}
        </div>
    );
}
