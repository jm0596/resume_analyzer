import sqlite3

import pytest
from fastapi.testclient import TestClient

from app import gemini_client, history
from app.analysis import GeminiAnalysis
from app.config import REPO_ROOT, get_database_path
from app.main import app

client = TestClient(app)

RESUME_MARKDOWN = b"# Sample Candidate\n\nPython developer. Built APIs with FastAPI.\n"


def fake_analysis(score):
    return GeminiAnalysis(
        score=score,
        summary=f"Summary for score {score}.",
        missing_keywords=["PostgreSQL"],
        skill_gaps=["Database design"],
        phrasing_suggestions=["Quantify your impact."],
    )


@pytest.fixture
def gemini_scores(monkeypatch):
    """Fake Gemini; append scores to the returned list to set what each call returns."""
    scores = []

    def fake_generate_structured(prompt, schema):
        return fake_analysis(scores.pop(0)), "gemini-test-model"

    monkeypatch.setattr(gemini_client, "generate_structured", fake_generate_structured)
    return scores


def analyze(job_description="Backend engineer. Python, FastAPI and PostgreSQL."):
    return client.post(
        "/api/analyze",
        files={"resume": ("sample.md", RESUME_MARKDOWN)},
        data={"job_description": job_description},
    )


def test_relative_database_path_counts_from_repo_root(monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", "backend/data/other.db")

    assert get_database_path() == REPO_ROOT / "backend" / "data" / "other.db"


def test_database_is_created_on_startup(database_path):
    assert not database_path.exists()

    with TestClient(app):
        pass

    assert database_path.exists()


def test_analysis_is_saved_with_resume_and_job_text(gemini_scores, database_path):
    gemini_scores.append(68)

    body = analyze().json()

    with sqlite3.connect(database_path) as connection:
        row = connection.execute(
            "SELECT resume_filename, resume_text, job_description, score, label"
            " FROM analyses WHERE id = ?",
            (body["id"],),
        ).fetchone()
    assert row == (
        "sample.md",
        RESUME_MARKDOWN.decode().strip(),
        "Backend engineer. Python, FastAPI and PostgreSQL.",
        68,
        "Moderate fit",
    )


def test_list_returns_newest_first_with_scores_and_times(gemini_scores):
    gemini_scores.extend([40, 80])
    first = analyze().json()
    second = analyze().json()

    response = client.get("/api/analyses")

    assert response.status_code == 200
    assert [(item["id"], item["score"], item["label"]) for item in response.json()] == [
        (second["id"], 80, "Strong fit"),
        (first["id"], 40, "Weak fit"),
    ]
    assert all(item["created_at"] and item["resume_filename"] for item in response.json())


def test_list_shortens_long_job_descriptions(gemini_scores):
    gemini_scores.append(50)
    analyze(job_description="word " * 100)

    [item] = client.get("/api/analyses").json()

    assert len(item["job_snippet"]) == history.JOB_SNIPPET_LENGTH
    assert item["job_snippet"].endswith("…")


def test_list_is_empty_without_analyses():
    assert client.get("/api/analyses").json() == []


def test_get_returns_full_report_without_resume_text(gemini_scores):
    gemini_scores.append(68)
    saved = analyze().json()

    response = client.get(f"/api/analyses/{saved['id']}")

    assert response.status_code == 200
    body = response.json()
    assert body == {
        **saved,
        "resume_filename": "sample.md",
        "job_description": "Backend engineer. Python, FastAPI and PostgreSQL.",
    }
    assert "resume_text" not in body


def test_delete_removes_the_analysis(gemini_scores):
    gemini_scores.append(68)
    saved_id = analyze().json()["id"]

    response = client.delete(f"/api/analyses/{saved_id}")

    assert response.status_code == 204
    assert client.get(f"/api/analyses/{saved_id}").status_code == 404
    assert client.get("/api/analyses").json() == []


@pytest.mark.parametrize("method", ["get", "delete"])
def test_unknown_analysis_returns_404(method):
    response = getattr(client, method)("/api/analyses/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "That analysis doesn't exist."


def test_report_is_still_returned_when_saving_fails(gemini_scores, monkeypatch):
    gemini_scores.append(68)

    def failing_save(*args):
        raise sqlite3.OperationalError("database is locked")

    monkeypatch.setattr(history, "save_analysis", failing_save)

    response = analyze()

    assert response.status_code == 200
    body = response.json()
    assert body["id"] is None
    assert body["created_at"] is None
    assert body["score"] == 68
