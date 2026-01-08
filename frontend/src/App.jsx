import React, { useState, useEffect } from 'react';
import ChatInterface from './components/ChatInterface';
import PlaylistInput from './components/PlaylistInput';
import ModelSelector from './components/ModelSelector';
import { getPlaylistStatus } from './api/api';
import './App.css';

export default function App() {
    const [isPlaylistReady, setIsPlaylistReady] = useState(false);
    const [currentModel, setCurrentModel] = useState(null);

    // Check if there's an existing index on mount
    useEffect(() => {
        checkExistingStatus();
    }, []);

    const checkExistingStatus = async () => {
        try {
            const status = await getPlaylistStatus();
            if (status.index_ready) {
                setIsPlaylistReady(true);
            }
        } catch (err) {
            console.error('Failed to check status:', err);
        }
    };

    const handlePlaylistReady = (status) => {
        setIsPlaylistReady(true);
    };

    const handleModelChange = (settings) => {
        setCurrentModel(settings);
    };

    return (
        <div className="app">
            {/* Sidebar */}
            <aside className="sidebar">
                <div className="sidebar-header">
                    <div className="logo">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M22 12c0 5.523-4.477 10-10 10S2 17.523 2 12 6.477 2 12 2s10 4.477 10 10z" />
                            <path d="M10 8l6 4-6 4V8z" />
                        </svg>
                        <span>Playlist Chat</span>
                    </div>
                </div>

                <div className="sidebar-content">
                    {/* Playlist Input */}
                    <PlaylistInput onReady={handlePlaylistReady} />

                    {/* Model Selector */}
                    <ModelSelector
                        onModelChange={handleModelChange}
                        disabled={!isPlaylistReady}
                    />

                    {/* Status Info */}
                    {currentModel && (
                        <div className="current-model-info">
                            <div className="info-row">
                                <span className="info-label">Provider:</span>
                                <span className="info-value">{currentModel.provider}</span>
                            </div>
                            <div className="info-row">
                                <span className="info-label">Model:</span>
                                <span className="info-value">{currentModel.model}</span>
                            </div>
                        </div>
                    )}
                </div>

                <div className="sidebar-footer">
                    <p>Built for learning • No auth required</p>
                </div>
            </aside>

            {/* Main Content */}
            <main className="main-content">
                <ChatInterface isReady={isPlaylistReady} />
            </main>
        </div>
    );
}
