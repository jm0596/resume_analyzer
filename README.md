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
   **Analyze**. You should see the fitment score and recommendations.

Run the backend tests and linter from `backend/` with `pytest` and `ruff check .`.

## License

TBD
