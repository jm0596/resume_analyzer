"""Thin wrapper around the Google Gen AI SDK."""

from google import genai
from google.genai import types
from pydantic import BaseModel

from app.config import get_gemini_api_key, get_gemini_model


class GeminiNotConfiguredError(RuntimeError):
    """Raised when GEMINI_API_KEY is missing."""


class GeminiEmptyResponseError(RuntimeError):
    """Raised when Gemini returns no usable content."""


def _client_and_model() -> tuple[genai.Client, str]:
    api_key = get_gemini_api_key()
    if not api_key:
        raise GeminiNotConfiguredError("GEMINI_API_KEY is not set")
    return genai.Client(api_key=api_key), get_gemini_model()


def generate_text(prompt: str) -> tuple[str, str]:
    """Send a prompt to Gemini and return (response_text, model_name)."""
    client, model = _client_and_model()
    response = client.models.generate_content(model=model, contents=prompt)
    return (response.text or "").strip(), model


def generate_structured[SchemaT: BaseModel](
    prompt: str, schema: type[SchemaT]
) -> tuple[SchemaT, str]:
    """Send a prompt to Gemini, requiring JSON that matches `schema`; return (parsed, model_name).

    Raises GeminiEmptyResponseError if Gemini returns nothing, and pydantic.ValidationError if
    the JSON doesn't match the schema.
    """
    client, model = _client_and_model()
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json", response_schema=schema
        ),
    )
    if isinstance(response.parsed, schema):
        return response.parsed, model
    if not response.text:
        raise GeminiEmptyResponseError("Gemini returned an empty response")
    return schema.model_validate_json(response.text), model
