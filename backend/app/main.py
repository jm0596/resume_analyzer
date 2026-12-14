"""FastAPI entry point for the Resume Analyzer backend."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import PurePath
from typing import Annotated

from fastapi import FastAPI, File, Form, HTTPException, Response, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app import analysis, gemini_client, history, resume_text
from app.config import get_cors_origins

logger = logging.getLogger(__name__)

PING_PROMPT = "Reply with one short, friendly sentence confirming you are reachable."


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    history.init_db()  # Create the database file on first run.
    yield


app = FastAPI(title="Resume Analyzer API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_methods=["GET", "POST", "DELETE"],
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


class AnalyzeResponse(analysis.AnalysisReport):
    """A new report, plus its history id and time; both are null if saving failed."""

    id: int | None = None
    created_at: str | None = None


@app.post("/api/analyze", response_model=AnalyzeResponse)
def analyze_resume(
    resume: Annotated[UploadFile | None, File()] = None,
    job_description: Annotated[str, Form()] = "",
) -> AnalyzeResponse:
    """Score an uploaded resume (.pdf or .md) against a pasted job description with Gemini.

    The resume text is sent to Gemini and saved to the history database; it is never logged.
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
        report = analysis.analyze(text, job_description)
    except Exception as error:
        raise gemini_http_error(error) from error

    # Save right away. If saving fails, still return the report so the user doesn't lose it;
    # `id` is null so the frontend can say it wasn't saved to history.
    try:
        saved = history.save_analysis(PurePath(resume.filename).name, text, job_description, report)
    except Exception:
        logger.exception("Saving the analysis to the database failed")
        return AnalyzeResponse(**report.model_dump())
    return AnalyzeResponse(**saved.model_dump())


@app.get("/api/analyses", response_model=list[history.AnalysisSummary])
def list_analyses() -> list[history.AnalysisSummary]:
    """List past analyses, newest first."""
    return history.list_analyses()


@app.get("/api/analyses/{analysis_id}", response_model=history.SavedAnalysis)
def get_analysis(analysis_id: int) -> history.SavedAnalysis:
    saved = history.get_analysis(analysis_id)
    if saved is None:
        raise HTTPException(status_code=404, detail="That analysis doesn't exist.")
    return saved


@app.delete("/api/analyses/{analysis_id}", status_code=204)
def delete_analysis(analysis_id: int) -> Response:
    if not history.delete_analysis(analysis_id):
        raise HTTPException(status_code=404, detail="That analysis doesn't exist.")
    return Response(status_code=204)
