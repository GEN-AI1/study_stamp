import React, { useState, useEffect } from 'react';
import { getOllamaModels, setModel } from '../api/api';
import './ModelSelector.css';

export default function ModelSelector({ onModelChange, disabled }) {
    const [provider, setProvider] = useState('ollama');
    const [ollamaModels, setOllamaModels] = useState([]);
    const [selectedOllamaModel, setSelectedOllamaModel] = useState('');
    const [geminiModel, setGeminiModel] = useState('gemini-1.5-flash');
    const [geminiApiKey, setGeminiApiKey] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [applied, setApplied] = useState(false);

    // Fetch Ollama models on mount
    useEffect(() => {
        fetchOllamaModels();
    }, []);

    const fetchOllamaModels = async () => {
        try {
            const result = await getOllamaModels();
            setOllamaModels(result.models || []);
            if (result.models?.length > 0) {
                setSelectedOllamaModel(result.models[0]);
            }
        } catch (err) {
            console.error('Failed to fetch Ollama models:', err);
        }
    };

    const handleApply = async () => {
        setLoading(true);
        setError('');
        setApplied(false);

        try {
            const model = provider === 'ollama' ? selectedOllamaModel : geminiModel;
            const apiKey = provider === 'gemini' ? geminiApiKey : null;

            if (provider === 'gemini' && !geminiApiKey.trim()) {
                throw new Error('Gemini API key is required');
            }

            const result = await setModel(provider, model, apiKey);
            setApplied(true);
            if (onModelChange) {
                onModelChange(result);
            }

            setTimeout(() => setApplied(false), 2000);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className={`model-selector ${disabled ? 'disabled' : ''}`}>
            <h3 className="model-selector-title">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M12 2L2 7l10 5 10-5-10-5z" />
                    <path d="M2 17l10 5 10-5" />
                    <path d="M2 12l10 5 10-5" />
                </svg>
                LLM Provider
            </h3>

            {/* Provider Toggle */}
            <div className="provider-toggle">
                <button
                    className={`toggle-btn ${provider === 'ollama' ? 'active' : ''}`}
                    onClick={() => setProvider('ollama')}
                    disabled={loading}
                >
                    <span className="toggle-icon">🦙</span>
                    Ollama
                </button>
                <button
                    className={`toggle-btn ${provider === 'gemini' ? 'active' : ''}`}
                    onClick={() => setProvider('gemini')}
                    disabled={loading}
                >
                    <span className="toggle-icon">✨</span>
                    Gemini
                </button>
            </div>

            {/* Ollama Settings */}
            {provider === 'ollama' && (
                <div className="provider-settings slide-up">
                    <label className="setting-label">Select Model</label>
                    {ollamaModels.length > 0 ? (
                        <select
                            value={selectedOllamaModel}
                            onChange={(e) => setSelectedOllamaModel(e.target.value)}
                            className="model-select"
                            disabled={loading}
                        >
                            {ollamaModels.map((model) => (
                                <option key={model} value={model}>
                                    {model}
                                </option>
                            ))}
                        </select>
                    ) : (
                        <p className="no-models">
                            No models found. Make sure Ollama is running.
                        </p>
                    )}
                    <button
                        className="refresh-btn"
                        onClick={fetchOllamaModels}
                        disabled={loading}
                        title="Refresh models"
                    >
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M23 4v6h-6" />
                            <path d="M1 20v-6h6" />
                            <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15" />
                        </svg>
                    </button>
                </div>
            )}

            {/* Gemini Settings */}
            {provider === 'gemini' && (
                <div className="provider-settings slide-up">
                    <label className="setting-label">Model Name</label>
                    <input
                        type="text"
                        value={geminiModel}
                        onChange={(e) => setGeminiModel(e.target.value)}
                        className="model-input"
                        placeholder="e.g., gemini-1.5-flash"
                        disabled={loading}
                    />

                    <label className="setting-label">API Key</label>
                    <input
                        type="password"
                        value={geminiApiKey}
                        onChange={(e) => setGeminiApiKey(e.target.value)}
                        className="model-input"
                        placeholder="Enter your Gemini API key"
                        disabled={loading}
                    />
                </div>
            )}

            {/* Error Message */}
            {error && <p className="model-error">{error}</p>}

            {/* Apply Button */}
            <button
                className={`apply-btn ${applied ? 'applied' : ''}`}
                onClick={handleApply}
                disabled={loading || disabled}
            >
                {loading ? (
                    <>
                        <span className="btn-spinner"></span>
                        Applying...
                    </>
                ) : applied ? (
                    <>
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M20 6L9 17l-5-5" />
                        </svg>
                        Applied!
                    </>
                ) : (
                    'Apply Settings'
                )}
            </button>
        </div>
    );
}
