# Software Requirements

This document summarizes the controlling specification in `srs.md` and the fixed decisions in
`IMPLEMENTATION_PLAN.md` §2. Where the two disagree, `IMPLEMENTATION_PLAN.md` governs execution and
this document records the resolved decision.

## Fixed technical decisions

| Area | Decision |
|---|---|
| Language | Python 3.14 |
| Framework | Django 6.1 (latest stable) |
| Database | Sqlite (local, timezone-aware, UTC internally) |
| Initial frontend | Django templates + Plotly, minimal vanilla JS |
| Future frontend | React + TypeScript against DRF (v0.3) |
| Computation | NumPy, Pandas, SciPy, Statsmodels, `arch` (added by phase) |
| Jobs | `JobService` contract, synchronous first; Celery later |
| API | Django REST Framework added on Day 30 |
| Engines | Standalone Python packages, no Django imports |
| Domain | `domains/finance` is the only domain |
| Secrets | Environment variables only (`.env`, git-ignored) |

## Non-functional requirements

| ID | Requirement | Priority |
|---|---|---|
| NFR-01 | Entire MVP runs locally | Critical |
| NFR-02 | Engines operate independently of Django | Critical |
| NFR-03 | Frontend replaceable without changing domain logic | Critical |
| NFR-04 | Mathematical functions have unit tests | Critical |
| NFR-05 | Experiment inputs and outputs reproducible | Critical |
| NFR-06 | Failed jobs do not corrupt datasets | Critical |
| NFR-07 | Large calculations do not block web requests | High |
| NFR-08 | Important operations are logged | High |
| NFR-09 | Database backups can be created locally | High |
| NFR-10 | Imports support validation and error reporting | High |
| NFR-11 | Engines have independent versioning | High |
| NFR-12 | Application supports future REST APIs | High |
| NFR-13 | System can accommodate new domains | High |
| NFR-14 | API keys never stored in source code | Critical |
| NFR-15 | Arbitrary user code never executed via formula inputs | Critical |

## Security requirements

- Django authentication; CSRF on all forms; login-required middleware for application areas.
- Upload allowlists, MIME/extension checks, size limits, safe filenames, path confinement.
- Restricted formula execution: no `eval`, imports, attribute access or dunder access.
- No secrets in code. No untrusted pickle loading.
- Server errors logged with correlation IDs; internal details never shown raw.
- Workspace-level isolation on all queries.

## Performance targets (engineering, not guarantees)

- Simple calculations complete within seconds.
- Small imports give immediate feedback.
- Long simulations run as jobs with configurable limits.
- The UI stays responsive during long-running work.
