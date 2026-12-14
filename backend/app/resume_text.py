"""Extract plain text from uploaded resume files (.pdf and .md)."""

from io import BytesIO
from pathlib import PurePath

from pypdf import PdfReader
from pypdf.errors import PdfReadError

MAX_RESUME_BYTES = 5 * 1024 * 1024
SUPPORTED_EXTENSIONS = (".pdf", ".md")


class ResumeFileError(ValueError):
    """Raised when an uploaded resume can't be turned into text."""


class ResumeTooLargeError(ResumeFileError):
    """Raised when an uploaded resume is over MAX_RESUME_BYTES."""


def extract_text(filename: str, content: bytes) -> str:
    """Return the text of a resume file, or raise ResumeFileError with a user-facing message."""
    extension = PurePath(filename or "").suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise ResumeFileError("Unsupported file type. Upload a .pdf or .md resume.")
    if len(content) > MAX_RESUME_BYTES:
        raise ResumeTooLargeError("Resume file is too large. The limit is 5 MB.")
    if not content:
        raise ResumeFileError("The resume file is empty.")

    text = _pdf_text(content) if extension == ".pdf" else _markdown_text(content)
    text = text.strip()
    if not text:
        raise ResumeFileError(
            "No readable text found in the resume. Scanned (image-only) PDFs aren't supported."
        )
    return text


def _pdf_text(content: bytes) -> str:
    try:
        reader = PdfReader(BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except (PdfReadError, ValueError) as error:
        raise ResumeFileError("The PDF couldn't be read. Check that it isn't damaged.") from error


def _markdown_text(content: bytes) -> str:
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise ResumeFileError("The Markdown file must be UTF-8 text.") from error
