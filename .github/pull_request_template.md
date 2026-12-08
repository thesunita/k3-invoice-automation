## What
<!-- One or two sentences. -->

## Why
<!-- Which capstone requirement this moves, e.g. "PII redaction before model calls". -->

## How to test
<!-- Commands to run, or steps in the UI. -->

## Eval impact (required if extraction, rules or routing changed)
| Metric | Before | After |
| --- | --- | --- |
| Field accuracy (dev) | | |
| STP (dev) | | |
| False-accept (dev) | | |

## Screenshots / recording (UI PRs)

## Risks and follow-ups

## Checklist
- [ ] Does one thing; no unrelated refactors
- [ ] Tests added or updated; CI is green
- [ ] Test-set files read only in `eval/`
- [ ] No raw PII in logs, fixtures or prompts
- [ ] No secrets in the diff
- [ ] ADR added if a hard-to-reverse choice was made
