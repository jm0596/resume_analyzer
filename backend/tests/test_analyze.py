import pytest
from fastapi.testclient import TestClient

from app import gemini_client
from app.analysis import GeminiAnalysis, score_label
from app.main import app
from app.resume_text import MAX_RESUME_BYTES
from tests.pdf_fixtures import make_pdf

client = TestClient(app)

JOB_DESCRIPTION = "Backend engineer. Requires Python, FastAPI and PostgreSQL."
RESUME_MARKDOWN = b"# Sample Candidate\n\nPython developer. Built APIs with FastAPI.\n"

FAKE_ANALYSIS = GeminiAnalysis(
    score=68,
    summary="Solid Python background; no database experience shown.",
    missing_keywords=["PostgreSQL"],
    skill_gaps=["Relational database design"],
    phrasing_suggestions=["Quantify the impact of the APIs you built."],
)


@pytest.fixture
def gemini_prompts(monkeypatch):
    """Replace Gemini with a fake that records prompts and returns FAKE_ANALYSIS."""
    prompts = []

    def fake_generate_structured(prompt, schema):
        prompts.append(prompt)
        assert schema is GeminiAnalysis
        return FAKE_ANALYSIS, "gemini-test-model"

    monkeypatch.setattr(gemini_client, "generate_structured", fake_generate_structured)
    return prompts


def post_analyze(filename="resume.md", content=RESUME_MARKDOWN, job_description=JOB_DESCRIPTION):
    files = {"resume": (filename, content)} if filename is not None else None
    return client.post("/api/analyze", files=files, data={"job_description": job_description})


@pytest.mark.parametrize(
    ("filename", "content", "resume_snippet"),
    [
        ("resume.md", RESUME_MARKDOWN, "Built APIs with FastAPI"),
        ("resume.pdf", make_pdf("Sample Candidate Python developer"), "Python developer"),
    ],
)
def test_analyze_returns_report(gemini_prompts, filename, content, resume_snippet):
    response = post_analyze(filename, content)

    assert response.status_code == 200
    body = response.json()
    assert isinstance(body.pop("id"), int)
    assert body.pop("created_at")
    assert body == {
        **FAKE_ANALYSIS.model_dump(),
        "label": "Moderate fit",
        "model": "gemini-test-model",
    }
    [prompt] = gemini_prompts
    assert resume_snippet in prompt
    assert JOB_DESCRIPTION in prompt


@pytest.mark.parametrize(
    ("score", "label"),
    [
        (100, "Strong fit"),
        (75, "Strong fit"),
        (74, "Moderate fit"),
        (50, "Moderate fit"),
        (49, "Weak fit"),
        (0, "Weak fit"),
    ],
)
def test_score_label(score, label):
    assert score_label(score) == label


@pytest.mark.parametrize(
    ("kwargs", "status", "detail_snippet"),
    [
        ({"filename": "resume.docx"}, 400, "Unsupported file type"),
        ({"filename": None}, 400, "Upload a resume file"),
        ({"job_description": "   "}, 400, "Paste the job description"),
        ({"content": b"a" * (MAX_RESUME_BYTES + 1)}, 413, "too large"),
        ({"filename": "resume.pdf", "content": make_pdf("")}, 400, "No readable text"),
    ],
)
def test_analyze_rejects_bad_input(gemini_prompts, kwargs, status, detail_snippet):
    response = post_analyze(**kwargs)

    assert response.status_code == status
    assert detail_snippet in response.json()["detail"]
    assert gemini_prompts == []


def test_analyze_without_api_key_returns_503(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    response = post_analyze()

    assert response.status_code == 503
    assert "GEMINI_API_KEY" in response.json()["detail"]


@pytest.mark.parametrize(
    ("error", "expected_detail"),
    [
        (RuntimeError("boom"), "Gemini request failed: RuntimeError"),
        (
            gemini_client.GeminiEmptyResponseError("Gemini returned an empty response"),
            "Gemini returned an empty response",
        ),
    ],
)
def test_analyze_gemini_failures_return_502(monkeypatch, error, expected_detail):
    def failing_generate_structured(prompt, schema):
        raise error

    monkeypatch.setattr(gemini_client, "generate_structured", failing_generate_structured)

    response = post_analyze()

    assert response.status_code == 502
    assert response.json()["detail"] == expected_detail
