"""FastAPI entry point for the Resume Analyzer backend."""

import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app import gemini_client
from app.config import get_cors_origins

logger = logging.getLogger(__name__)

PING_PROMPT = "Reply with one short, friendly sentence confirming you are reachable."

app = FastAPI(title="Resume Analyzer API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_methods=["GET"],
    allow_headers=["*"],
)


class PingGeminiResponse(BaseModel):
    model: str
    prompt: str
    response: str


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/ping-gemini", response_model=PingGeminiResponse)
def ping_gemini() -> PingGeminiResponse:
    """Send a hardcoded prompt to Gemini to verify the frontend -> backend -> Gemini wiring."""
    try:
        text, model = gemini_client.generate_text(PING_PROMPT)
    except gemini_client.GeminiNotConfiguredError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except Exception as error:
        logger.exception("Gemini request failed")
        raise HTTPException(
            status_code=502, detail=f"Gemini request failed: {type(error).__name__}"
        ) from error

    if not text:
        raise HTTPException(status_code=502, detail="Gemini returned an empty response")

    return PingGeminiResponse(model=model, prompt=PING_PROMPT, response=text)
