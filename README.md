# Resume Analyzer

> This is a dummy README created for testing purposes.

## Overview

Resume Analyzer is a project for analyzing resumes. More details coming soon.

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
5. Open http://localhost:5173 and click **Ping Gemini**. You should see a reply from Gemini.

Run the backend tests and linter from `backend/` with `pytest` and `ruff check .`.

## License

TBD
