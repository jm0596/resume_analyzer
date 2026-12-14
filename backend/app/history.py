"""SQLite storage for past analyses.

Each run's resume text, job description and report are saved so results survive a page
refresh. The resume text is stored but never returned by the API or logged.
"""

import json
import sqlite3
from contextlib import closing
from datetime import UTC, datetime

from pydantic import BaseModel

from app.analysis import AnalysisReport
from app.config import get_database_path

JOB_SNIPPET_LENGTH = 140

SCHEMA = """
CREATE TABLE IF NOT EXISTS analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    resume_filename TEXT NOT NULL,
    resume_text TEXT NOT NULL,
    job_description TEXT NOT NULL,
    score INTEGER NOT NULL,
    label TEXT NOT NULL,
    report_json TEXT NOT NULL
)
"""


class AnalysisSummary(BaseModel):
    id: int
    created_at: str
    resume_filename: str
    job_snippet: str
    score: int
    label: str


class SavedAnalysis(AnalysisReport):
    id: int
    created_at: str
    resume_filename: str
    job_description: str


def _connect() -> sqlite3.Connection:
    """Open the database, creating the file, its folder and the table if they don't exist."""
    path = get_database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute(SCHEMA)
    return connection


def init_db() -> None:
    with closing(_connect()):
        pass


def _snippet(text: str) -> str:
    text = " ".join(text.split())
    if len(text) <= JOB_SNIPPET_LENGTH:
        return text
    return text[: JOB_SNIPPET_LENGTH - 1].rstrip() + "…"


def save_analysis(
    resume_filename: str, resume_text: str, job_description: str, report: AnalysisReport
) -> SavedAnalysis:
    created_at = datetime.now(UTC).isoformat(timespec="seconds")
    with closing(_connect()) as connection, connection:
        cursor = connection.execute(
            "INSERT INTO analyses (created_at, resume_filename, resume_text, job_description,"
            " score, label, report_json) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                created_at,
                resume_filename,
                resume_text,
                job_description,
                report.score,
                report.label,
                report.model_dump_json(),
            ),
        )
    return SavedAnalysis(
        **report.model_dump(),
        id=cursor.lastrowid,
        created_at=created_at,
        resume_filename=resume_filename,
        job_description=job_description,
    )


def list_analyses(limit: int = 100) -> list[AnalysisSummary]:
    """Return the most recent analyses, newest first."""
    with closing(_connect()) as connection:
        rows = connection.execute(
            "SELECT id, created_at, resume_filename, job_description, score, label"
            " FROM analyses ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [
        AnalysisSummary(
            id=row["id"],
            created_at=row["created_at"],
            resume_filename=row["resume_filename"],
            job_snippet=_snippet(row["job_description"]),
            score=row["score"],
            label=row["label"],
        )
        for row in rows
    ]


def get_analysis(analysis_id: int) -> SavedAnalysis | None:
    with closing(_connect()) as connection:
        row = connection.execute(
            "SELECT id, created_at, resume_filename, job_description, report_json"
            " FROM analyses WHERE id = ?",
            (analysis_id,),
        ).fetchone()
    if row is None:
        return None
    return SavedAnalysis(
        **json.loads(row["report_json"]),
        id=row["id"],
        created_at=row["created_at"],
        resume_filename=row["resume_filename"],
        job_description=row["job_description"],
    )


def delete_analysis(analysis_id: int) -> bool:
    """Delete one analysis; return False if it didn't exist."""
    with closing(_connect()) as connection, connection:
        cursor = connection.execute("DELETE FROM analyses WHERE id = ?", (analysis_id,))
    return cursor.rowcount > 0
