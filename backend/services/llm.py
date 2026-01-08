"""LLM service for Ollama and Gemini providers."""
import os
import ollama
import google.generativeai as genai
from config import DEFAULT_OLLAMA_MODEL, DEFAULT_GEMINI_MODEL

# Current LLM settings
_current_provider = "ollama"  # "ollama" or "gemini"
_current_model = DEFAULT_OLLAMA_MODEL
_gemini_api_key = None


def set_provider(provider: str, model: str = None, api_key: str = None) -> dict:
    """
    Set the active LLM provider and model.
    
    Args:
        provider: "ollama" or "gemini"
        model: Model name (optional, uses default if not provided)
        api_key: API key for Gemini (required when switching to Gemini)
        
    Returns:
        Current settings dictionary
    """
    global _current_provider, _current_model, _gemini_api_key
    
    provider = provider.lower()
    if provider not in ["ollama", "gemini"]:
        raise ValueError(f"Invalid provider: {provider}. Must be 'ollama' or 'gemini'")
    
    _current_provider = provider
    
    if provider == "gemini":
        if api_key:
            _gemini_api_key = api_key
            genai.configure(api_key=api_key)
        elif _gemini_api_key is None:
            raise ValueError("Gemini API key required")
        _current_model = model or DEFAULT_GEMINI_MODEL
    else:
        _current_model = model or DEFAULT_OLLAMA_MODEL
    
    return get_current_settings()


def get_current_settings() -> dict:
    """Get current LLM settings."""
    return {
        "provider": _current_provider,
        "model": _current_model
    }


def list_ollama_models() -> list[str]:
    """
    List available Ollama models.
    
    Returns:
        List of model names
    """
    try:
        response = ollama.list()
        models = [model.get('name', model.get('model', '')) for model in response.get('models', [])]
        return models
    except Exception as e:
        return []


def generate_response(prompt: str, system_prompt: str = None) -> str:
    """
    Generate a response using the current LLM provider.
    
    Args:
        prompt: User prompt
        system_prompt: Optional system prompt
        
    Returns:
        Generated response text
    """
    if _current_provider == "ollama":
        return _generate_ollama(prompt, system_prompt)
    else:
        return _generate_gemini(prompt, system_prompt)


def _generate_ollama(prompt: str, system_prompt: str = None) -> str:
    """Generate response using Ollama."""
    messages = []
    
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    
    messages.append({"role": "user", "content": prompt})
    
    try:
        response = ollama.chat(
            model=_current_model,
            messages=messages
        )
        return response['message']['content']
    except Exception as e:
        raise RuntimeError(f"Ollama error: {str(e)}")


def _generate_gemini(prompt: str, system_prompt: str = None) -> str:
    """Generate response using Gemini."""
    try:
        model = genai.GenerativeModel(_current_model)
        
        # Combine system prompt and user prompt
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"
        
        response = model.generate_content(full_prompt)
        return response.text
    except Exception as e:
        raise RuntimeError(f"Gemini error: {str(e)}")
