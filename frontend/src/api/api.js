/**
 * API client for YouTube Playlist Knowledge Chat backend.
 */

const API_BASE = '/api';

/**
 * Process a YouTube playlist URL.
 */
export async function processPlaylist(url) {
    const response = await fetch(`${API_BASE}/playlist/process`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url })
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Failed to process playlist');
    }

    return response.json();
}

/**
 * Get current playlist processing status.
 */
export async function getPlaylistStatus() {
    const response = await fetch(`${API_BASE}/playlist/status`);

    if (!response.ok) {
        throw new Error('Failed to get status');
    }

    return response.json();
}

/**
 * Send a chat message.
 */
export async function sendMessage(message) {
    const response = await fetch(`${API_BASE}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message })
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Failed to send message');
    }

    return response.json();
}

/**
 * Get available Ollama models.
 */
export async function getOllamaModels() {
    const response = await fetch(`${API_BASE}/models/ollama`);

    if (!response.ok) {
        throw new Error('Failed to get models');
    }

    return response.json();
}

/**
 * Set the active LLM provider and model.
 */
export async function setModel(provider, model, apiKey = null) {
    const body = { provider, model };
    if (apiKey) {
        body.api_key = apiKey;
    }

    const response = await fetch(`${API_BASE}/models/set`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Failed to set model');
    }

    return response.json();
}

/**
 * Get current model settings.
 */
export async function getCurrentModel() {
    const response = await fetch(`${API_BASE}/models/current`);

    if (!response.ok) {
        throw new Error('Failed to get current model');
    }

    return response.json();
}
