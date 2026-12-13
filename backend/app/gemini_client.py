"""Thin wrapper around the Google Gen AI SDK."""

from google import genai

from app.config import get_gemini_api_key, get_gemini_model


class GeminiNotConfiguredError(RuntimeError):
    """Raised when GEMINI_API_KEY is missing."""


def generate_text(prompt: str) -> tuple[str, str]:
    """Send a prompt to Gemini and return (response_text, model_name)."""
    api_key = get_gemini_api_key()
    if not api_key:
        raise GeminiNotConfiguredError("GEMINI_API_KEY is not set")

    model = get_gemini_model()
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(model=model, contents=prompt)
    return (response.text or "").strip(), model
