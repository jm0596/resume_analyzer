"""Resume vs. job description analysis using Gemini structured output."""

from pydantic import BaseModel, Field

from app import gemini_client


class GeminiAnalysis(BaseModel):
    """The JSON shape Gemini is asked to return."""

    score: int = Field(ge=0, le=100, description="Fitment score from 0 to 100")
    summary: str = Field(description="Two or three sentences on overall fit")
    missing_keywords: list[str] = Field(
        description="Important keywords or terms from the job description absent in the resume"
    )
    skill_gaps: list[str] = Field(
        description="Skills or experience the job requires that the resume doesn't show"
    )
    phrasing_suggestions: list[str] = Field(
        description="Concrete rewording suggestions for resume lines to better match the job"
    )


class AnalysisReport(GeminiAnalysis):
    label: str
    model: str


def score_label(score: int) -> str:
    if score >= 75:
        return "Strong fit"
    if score >= 50:
        return "Moderate fit"
    return "Weak fit"


def build_prompt(resume_text: str, job_description: str) -> str:
    return (
        "You are an experienced technical recruiter. Compare the resume with the job "
        "description and assess how well the candidate fits the role.\n"
        "Give a fitment score from 0 (no fit) to 100 (perfect fit), a short summary, and "
        "specific, actionable recommendations. Base everything only on the two texts below.\n\n"
        f"<job_description>\n{job_description}\n</job_description>\n\n"
        f"<resume>\n{resume_text}\n</resume>"
    )


def analyze(resume_text: str, job_description: str) -> AnalysisReport:
    """Ask Gemini to score the resume against the job description."""
    result, model = gemini_client.generate_structured(
        build_prompt(resume_text, job_description), GeminiAnalysis
    )
    return AnalysisReport(**result.model_dump(), label=score_label(result.score), model=model)
