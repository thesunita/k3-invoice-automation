# ADR-0001: Tech stack

- Status: Proposed
- Date: 2026-12-04

## Context

K3 needs a document pipeline (PDF parsing, OCR, PII redaction, LLM extraction, evaluation
statistics) and a review UI. The team's strength is frontend (React/TypeScript); the
document-AI ecosystem is strongest in Python.

## Decision

- **Backend and pipeline:** Python 3.12, FastAPI, Pydantic v2. Pydantic models serve as both
  the extraction schema sent to the LLM and the API contract.
- **Quality gates:** ruff (lint + format), mypy in strict mode, pytest, GitHub Actions CI.
- **Review UI:** React + TypeScript + Vite with PDF.js, added in roadmap PR 18.
- **Storage:** SQLite for the capstone; Postgres in the production estimate.
- **Config:** environment variables with a `K3_` prefix, read through pydantic-settings;
  secrets typed as `SecretStr`.

## Alternatives considered

- **Single TypeScript stack (Node + Zod).** One language, but weaker libraries for OCR,
  PII detection (Presidio) and bootstrap statistics. Rejected for the pipeline.
- **Managed IDP service end to end.** Faster start, but hides the extraction and confidence
  logic the capstone is meant to demonstrate. May still be used for OCR on scans.

## Consequences

- Two languages in the repo; the API schema must be shared with the UI (generate TS types
  from FastAPI's OpenAPI spec when the UI lands).
- Strict typing slows the first PRs slightly but catches schema drift early.
