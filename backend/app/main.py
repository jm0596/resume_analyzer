"""FastAPI entry point for the Resume Analyzer backend."""

import logging
from typing import Annotated

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app import analysis, gemini_client, resume_text
from app.config import get_cors_origins

logger = logging.getLogger(__name__)

PING_PROMPT = "Reply with one short, friendly sentence confirming you are reachable."

app = FastAPI(title="Resume Analyzer API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class PingGeminiResponse(BaseModel):
    model: str
    prompt: str
    response: str


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


def gemini_http_error(error: Exception) -> HTTPException:
    """Map an exception from a Gemini call to the HTTP error the frontend should see."""
    if isinstance(error, gemini_client.GeminiNotConfiguredError):
        return HTTPException(status_code=503, detail=str(error))
    if isinstance(error, gemini_client.GeminiEmptyResponseError):
        return HTTPException(status_code=502, detail=str(error))
    logger.exception("Gemini request failed")
    return HTTPException(status_code=502, detail=f"Gemini request failed: {type(error).__name__}")


@app.get("/api/ping-gemini", response_model=PingGeminiResponse)
def ping_gemini() -> PingGeminiResponse:
    """Send a hardcoded prompt to Gemini to verify the frontend -> backend -> Gemini wiring."""
    try:
        text, model = gemini_client.generate_text(PING_PROMPT)
    except Exception as error:
        raise gemini_http_error(error) from error

    if not text:
        raise HTTPException(status_code=502, detail="Gemini returned an empty response")

    return PingGeminiResponse(model=model, prompt=PING_PROMPT, response=text)


@app.post("/api/analyze", response_model=analysis.AnalysisReport)
def analyze_resume(
    resume: Annotated[UploadFile | None, File()] = None,
    job_description: Annotated[str, Form()] = "",
) -> analysis.AnalysisReport:
    """Score an uploaded resume (.pdf or .md) against a pasted job description with Gemini.

    The resume text is sent to Gemini; it is never logged.
    """
    if resume is None or not resume.filename:
        raise HTTPException(status_code=400, detail="Upload a resume file (.pdf or .md).")
    job_description = job_description.strip()
    if not job_description:
        raise HTTPException(status_code=400, detail="Paste the job description.")

    # Read one byte past the limit so oversized files are detected without reading them fully.
    content = resume.file.read(resume_text.MAX_RESUME_BYTES + 1)
    try:
        text = resume_text.extract_text(resume.filename, content)
    except resume_text.ResumeTooLargeError as error:
        raise HTTPException(status_code=413, detail=str(error)) from error
    except resume_text.ResumeFileError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    try:
        return analysis.analyze(text, job_description)
    except Exception as error:
        raise gemini_http_error(error) from error
