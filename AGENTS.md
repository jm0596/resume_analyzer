# AGENTS.md

Guidance for AI coding agents (Claude Code, Codex, Copilot, etc.) working in this repository.

## Project overview

**resume_analyzer** is a tool for analyzing resumes. The project is in its earliest stage:
the repository currently holds only a placeholder file (`test.txt`) and no application code.

> TODO: Describe what the analyzer does (e.g., parse resumes, extract skills, score
> against a job description), who uses it, and its inputs and outputs.

## Repository layout

```
.
├── AGENTS.md        # This file
├── test.txt         # Placeholder from the initial commit
└── .claude/         # Claude Code project settings (currently untracked)
```

Update this section as directories such as `src/`, `tests/` and `docs/` are added.

## Tech stack

> TODO: Language, framework, and key libraries (for example Python 3.12, FastAPI,
> pdfplumber, spaCy) once chosen.

## Setup

> TODO: Commands to install dependencies and configure the environment, for example:
>
> ```bash
> python -m venv .venv
> source .venv/bin/activate   # Windows: .venv\Scripts\activate
> pip install -r requirements.txt
> ```

## Build, run, and test

> TODO: Fill in the exact commands once they exist.

| Task   | Command |
|--------|---------|
| Run    | _TBD_   |
| Test   | _TBD_   |
| Lint   | _TBD_   |
| Format | _TBD_   |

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
  it and it is documented here.
- Keep API keys and credentials in environment variables or a `.env` file. Never commit
  them.

## Git workflow

- Default branch: `main`. Create a feature branch for non-trivial work.
- Write commit messages in the imperative mood, for example "Add PDF text extraction".
- Don't commit `.claude/settings.local.json`, `.env`, or other local or secret files.
- Don't push, force-push, or rewrite history without explicit approval.

## Open items

- [ ] Choose a tech stack and fill in the Setup and Build sections
- [ ] Add a `README.md` for human contributors
- [ ] Add a `.gitignore` (include `.env`, virtualenvs, and `.claude/settings.local.json`)
- [ ] Remove `test.txt` once real code lands
