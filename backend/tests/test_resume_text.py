import pytest

from app.resume_text import (
    MAX_RESUME_BYTES,
    ResumeFileError,
    ResumeTooLargeError,
    extract_text,
)
from tests.pdf_fixtures import make_pdf


def test_extracts_text_from_pdf():
    pdf = make_pdf("Sample Candidate - Python developer")

    assert "Python developer" in extract_text("resume.pdf", pdf)


def test_extracts_text_from_markdown():
    markdown = b"# Sample Candidate\n\n- Built REST APIs with FastAPI\n"

    assert extract_text("Resume.MD", markdown).startswith("# Sample Candidate")


@pytest.mark.parametrize("filename", ["resume.docx", "resume.txt", "resume", ""])
def test_rejects_unsupported_file_types(filename):
    with pytest.raises(ResumeFileError, match="Unsupported file type"):
        extract_text(filename, b"content")


def test_rejects_files_over_the_size_limit():
    with pytest.raises(ResumeTooLargeError, match="5 MB"):
        extract_text("resume.md", b"a" * (MAX_RESUME_BYTES + 1))


@pytest.mark.parametrize(
    ("filename", "content", "message"),
    [
        ("resume.md", b"", "empty"),
        ("resume.md", b"   \n", "No readable text"),
        ("resume.pdf", make_pdf(""), "No readable text"),
        ("resume.pdf", b"not a pdf", "couldn't be read"),
        ("resume.md", b"\xff\xfe\x00bad", "UTF-8"),
    ],
)
def test_rejects_unreadable_resumes(filename, content, message):
    with pytest.raises(ResumeFileError, match=message):
        extract_text(filename, content)
