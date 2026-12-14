# AGENTS.md

Guidance for AI coding agents (Claude Code, Codex, Copilot, etc.) working in this repository.

## Project overview

**resume_analyzer** scores a resume against a job description. The user uploads a resume
(`.pdf` or `.md`, up to 5 MB) and pastes a job description. The backend extracts the
resume text and asks Google Gemini for a structured report: a 0–100 fitment score with a
label (Strong 75+, Moderate 50–74, Weak <50), a summary, missing keywords, skill gaps and
phrasing suggestions (`POST /api/analyze`). Every run is saved to SQLite, and past
analyses can be listed, reopened and deleted (`/api/analyses`). `GET /api/ping-gemini`
remains as a backend smoke test for the Gemini connection.

## Repository layout

```
.
├── AGENTS.md              # This file
├── README.md              # Human-facing overview and quick start
├── .env.example           # Template for the repo-root .env (copy to .env)
├── backend/               # FastAPI app (Python)
│   ├── app/
│   │   ├── main.py        # FastAPI app and routes (/api/analyze, /api/analyses, ...)
│   │   ├── resume_text.py # Text extraction from .pdf (pypdf) and .md uploads
│   │   ├── analysis.py    # Analysis prompt, report model and score labels
│   │   ├── history.py     # SQLite storage for past analyses
│   ├── data/              # analyses.db, created on first run (git-ignored)
│   │   ├── config.py      # Settings from environment / .env
│   │   └── gemini_client.py  # Wrapper around the google-genai SDK
│   ├── tests/             # pytest tests (Gemini is mocked; no network calls)
│   ├── requirements.txt   # Runtime dependencies
│   ├── requirements-dev.txt  # Test and lint dependencies
│   └── pyproject.toml     # ruff and pytest configuration
├── frontend/              # React + Vite app (JavaScript)
│   ├── src/               # App.jsx, main.jsx, App.css
│   └── vite.config.js     # Dev server on :5173, proxies /api to :8000
├── test.txt               # Placeholder from the initial commit
└── .claude/               # Claude Code project settings
```

Update this section as new directories are added.

## Tech stack

- **Backend:** Python 3.12+, FastAPI, Uvicorn, `google-genai` (Gemini API), python-dotenv
- **Frontend:** React 19, Vite 7 (plain JavaScript)
- **Testing and linting:** pytest, ruff
- **Database:** SQLite through Python's built-in `sqlite3`, at `backend/data/analyses.db`
  by default (set `DATABASE_PATH` to change it). The file and table are created
  automatically; tests use a temporary database.

## Setup

Prerequisites: Python 3.12+, Node.js 20.19+ (or 22.12+), and a Gemini API key.

```bash
# 1. Secrets: copy the template and set GEMINI_API_KEY
cp .env.example .env

# 2. Backend
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

# 3. Frontend
cd ../frontend
npm install
```

## Build, run, and test

| Task           | Command (working directory)                          |
|----------------|------------------------------------------------------|
| Run backend    | `uvicorn app.main:app --reload` (`backend/`, port 8000) |
| Run frontend   | `npm run dev` (`frontend/`, port 5173)               |
| Test           | `pytest` (`backend/`)                                |
| Lint           | `ruff check .` (`backend/`)                          |
| Format         | `ruff format .` (`backend/`)                         |
| Build frontend | `npm run build` (`frontend/`)                        |

With both servers running, open http://localhost:5173, choose a resume, paste a job
description and click **Analyze** to check the full stack. To test only the Gemini
connection, open http://localhost:8000/api/ping-gemini. The Vite dev server proxies `/api` to the backend, so the frontend
calls relative URLs.

Agents must run the test and lint commands before reporting a change as finished.

## Conventions

- Keep changes small and focused; one logical change per commit.
- Match the style of the surrounding code; don't reformat unrelated files.
- Add or update tests alongside behavior changes.
- Use clear, descriptive names; avoid abbreviations that aren't obvious.
- The development environment is Windows. Keep paths and scripts cross-platform where
  practical, and note any OS-specific steps.

## Data and privacy

Resumes contain personal data such as names, contact details, and work history.

- Never commit real resumes or personally identifiable information. Use synthetic or
  anonymized sample files for tests and fixtures.
- Don't log full resume contents or contact details.
- Don't send resume data to external services unless the feature explicitly requires
  it and it is documented here. The current external calls, both to Google Gemini, are:
  - `POST /api/analyze` sends the extracted resume text and the job description, which
    the analysis feature requires. The resume text isn't logged.
  - `GET /api/ping-gemini` sends a fixed prompt with no resume data.
- Each analysis is stored in the local SQLite database: resume file name, resume text,
  job description, report and time. The API never returns the stored resume text, and
  users can delete any analysis from the app (`DELETE /api/analyses/{id}`). The
  database lives in `backend/data/`, which is git-ignored; never commit it.
- Keep API keys and credentials in environment variables or a `.env` file. Never commit
  them.

## Git workflow

- Default branch: `main`. Create a feature branch for non-trivial work.
- Write commit messages in the imperative mood, for example "Add PDF text extraction".
- Don't commit `.claude/settings.local.json`, `.env`, or other local or secret files.
- Don't push, force-push, or rewrite history without explicit approval.

## Open items

- [x] Choose a tech stack and fill in the Setup and Build sections
- [x] Add a `README.md` for human contributors
- [x] Add a `.gitignore` (include `.env`, virtualenvs, and `.claude/settings.local.json`)
- [ ] Add frontend linting and tests
- [ ] Remove `test.txt` once real code lands
