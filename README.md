# Resume Analyzer

> This is a dummy README created for testing purposes.

## Overview

Resume Analyzer scores a resume against a job description. Upload a resume (`.pdf` or
`.md`, up to 5 MB), paste the job description, and get a 0–100 fitment score with
recommendations: missing keywords, skill gaps and phrasing suggestions.

Each analysis is saved, so you can reopen past reports from the **Past analyses** list
or delete them.

The resume text and job description are sent to Google Gemini for the analysis. They're
also saved with the report in a local SQLite database (`backend/data/analyses.db`,
created automatically on first run).

## Features

- **Resume upload:** PDF or Markdown, up to 5 MB, by drag and drop or file picker. Text
  is extracted on the server.
- **AI fit analysis:** Google Gemini compares the resume with the job description and
  returns structured JSON with a 0–100 score, a Strong, Moderate or Weak label, a
  summary, missing keywords, skill gaps and phrasing suggestions.
- **Visual report:** the score is drawn as a measuring tape, followed by the summary and
  the recommendations. The page works on desktop and mobile.
- **History:** every analysis is saved to SQLite and can be reopened or deleted from the
  **Past analyses** list.
- **Clear errors:** wrong file types, files that are too large, empty job descriptions,
  unreadable PDFs and AI service failures each show a specific message.

## Tech stack

| Area | Technology |
|------|------------|
| Backend | Python 3.12+, [FastAPI](https://fastapi.tiangolo.com/), Uvicorn, Pydantic |
| AI | [Google Gemini API](https://ai.google.dev/) via the `google-genai` SDK, with structured JSON output |
| Resume parsing | [pypdf](https://pypdf.readthedocs.io/) for PDFs; Markdown read as text |
| Database | SQLite (Python's built-in `sqlite3`) |
| Frontend | [React 19](https://react.dev/) and [Vite 7](https://vite.dev/), plain JavaScript and CSS |
| Testing and quality | pytest (44 tests, with Gemini mocked), ruff for linting and formatting |

### API

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `POST` | `/api/analyze` | Upload a resume and job description; returns and saves the report |
| `GET` | `/api/analyses` | List past analyses, newest first |
| `GET` | `/api/analyses/{id}` | Reopen one saved report |
| `DELETE` | `/api/analyses/{id}` | Delete a saved analysis |
| `GET` | `/api/health` | Health check |

With the backend running, interactive API docs are at http://localhost:8000/docs.

## How it was built

This project was built on Windows with a typical team workflow:

- **Planning:** work was split into Jira tickets, each with acceptance criteria:
  1. Scaffold the FastAPI and React app and check the Gemini connection end to end.
  2. Resume and job description upload with an AI analysis report.
  3. Save analyses to SQLite with a history view.
- **Version control:** each ticket was built on its own feature branch and merged into
  `main` through a GitHub pull request, with the ticket number in commit messages and
  PR titles.
- **AI-assisted development:** written with
  [Claude Code](https://claude.com/claude-code), Anthropic's AI coding assistant, for
  implementation, tests, code review and UI design. Each change was checked with the
  test suite, the linter and a live run before merging.
- **Privacy by design:** resume text is never logged or returned by the API, tests use
  only synthetic data, the database is excluded from git, and saved analyses can be
  deleted from the app.

## Getting Started

Prerequisites: Python 3.12+, Node.js 20.19+ and a [Gemini API key](https://aistudio.google.com/apikey).

1. Clone the repository:
   ```bash
   git clone https://github.com/jm0596/resume_analyzer.git
   cd resume_analyzer
   ```
2. Copy `.env.example` to `.env` and set `GEMINI_API_KEY`.
3. Start the backend (http://localhost:8000):
   ```bash
   cd backend
   python -m venv .venv
   .venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
   pip install -r requirements-dev.txt
   uvicorn app.main:app --reload
   ```
4. In a second terminal, start the frontend (http://localhost:5173):
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
5. Open http://localhost:5173, choose a resume file, paste a job description and click
   **Analyze resume**. You should see the fitment score and recommendations.

Run the backend tests and linter from `backend/` with `pytest` and `ruff check .`.

## License

TBD
