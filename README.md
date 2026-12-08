# K3 — Claims / Invoice Document Automation

Capstone project: an invoice pipeline that turns PDFs into validated, posted records.
Confident documents post automatically; uncertain ones go to a human review UI.

See the capstone plan doc for scope, measurement method and the PR roadmap.

## Repository layout

```
backend/        Python pipeline + API (FastAPI)
  src/k3/       application code
  tests/        unit tests
docs/adr/       architecture decision records
data/           local only — invoices are NOT committed (see data/README.md)
.github/        CI workflow and PR template
```

The review UI (React + TypeScript) is added in its own PR (roadmap PR 18).

## Getting started

Requires Python 3.12+.

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp ../.env.example ../.env      # fill in values; never commit .env
```

## Everyday commands (run from `backend/`)

| Command | What it does |
| --- | --- |
| `ruff check .` | Lint |
| `ruff format .` | Format |
| `mypy` | Type-check (strict) |
| `pytest` | Run tests |
| `python -m k3.eval --help` | Scorecard: score predictions against answer keys |
| `uvicorn k3.api:app --reload` | Run the API at http://localhost:8000 (`/health`) |

CI runs lint, format check, type-check and tests on every pull request.

## Working agreements

- Small PRs: one concern, under ~400 changed lines (excluding fixtures/reports).
- Fill in the PR template; the "Eval impact" table is required once extraction exists.
- The test set is frozen. Only `eval/` may read it.
- No raw PII in code, fixtures, logs or prompts. No secrets in the repo.
