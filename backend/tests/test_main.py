import pytest
from fastapi.testclient import TestClient

from app import gemini_client
from app.main import PING_PROMPT, app

client = TestClient(app)


def test_health():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ping_gemini_returns_model_response(monkeypatch):
    received_prompts = []

    def fake_generate_text(prompt):
        received_prompts.append(prompt)
        return "Hello from Gemini!", "gemini-test-model"

    monkeypatch.setattr(gemini_client, "generate_text", fake_generate_text)

    response = client.get("/api/ping-gemini")

    assert response.status_code == 200
    assert response.json() == {
        "model": "gemini-test-model",
        "prompt": PING_PROMPT,
        "response": "Hello from Gemini!",
    }
    assert received_prompts == [PING_PROMPT]


def test_ping_gemini_without_api_key_returns_503(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    response = client.get("/api/ping-gemini")

    assert response.status_code == 503
    assert "GEMINI_API_KEY" in response.json()["detail"]


@pytest.mark.parametrize(
    ("side_effect", "expected_detail"),
    [
        (RuntimeError("boom"), "Gemini request failed: RuntimeError"),
        (None, "Gemini returned an empty response"),
    ],
)
def test_ping_gemini_upstream_failures_return_502(monkeypatch, side_effect, expected_detail):
    def fake_generate_text(prompt):
        if side_effect:
            raise side_effect
        return "", "gemini-test-model"

    monkeypatch.setattr(gemini_client, "generate_text", fake_generate_text)

    response = client.get("/api/ping-gemini")

    assert response.status_code == 502
    assert response.json()["detail"] == expected_detail
