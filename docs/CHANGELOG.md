# Changelog

All notable changes to QuantLab are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/), and the project aims to follow
[Semantic Versioning](https://semver.org/).

## [Unreleased] — v0.1.0

### Added

#### Day 1 — Repository, documentation, environment
- Initialized git repository, `.gitignore`, `.editorconfig`.
- Python 3.14 virtual environment with Django 6.1.4, django-environ, pytest, pytest-django,
  coverage and ruff.
- Pinned requirements split: `base.txt`, `development.txt`, `future.txt`.
- `pyproject.toml` with ruff, pytest and coverage configuration.
- `Makefile` with `install`, `doctor`, `lint`, `test`, `check`, `migrate`, `run`, `seed`, `backup`.
- `.env.example` environment template and project `README.md`.
- `scripts/doctor.py` environment diagnostics and `scripts/backup.sh` backup stub.
- Full directory skeleton for apps, engines, domains, integrations, templates, static, media,
  `local_data`, tests and scripts.
- Architecture documentation set (SRS §23) and a single-source progress model
  (`apps/core/progress_data.py`) with a markdown renderer (`scripts/render_progress.py`).

#### Day 2 — Django project, Sqlite, health check
- Django project (`config`) with split env-driven settings (base/development/local), URLs,
  WSGI and ASGI entry points.
- `apps/core` with a landing page and a JSON health endpoint reporting app + database status.
- Sqlite database configuration and initial migrations.
- Base document shell, landing template, minimal base stylesheet.
- Tests for health success, health failure path, and landing render.

#### Day 3 — Design system, layout, navigation, progress page
- Design tokens and expanded application stylesheet with responsive shell and accessible focus states.
- Layout template (sidebar + topbar + content) and reusable component partials.
- Data-driven navigation (SRS §18) with placeholder pages for every destination ("Planned for Day N").
- In-app build progress page reading the single-source progress model.
- Custom 404 and 500 error views and templates.
- Route smoke tests for every navigation entry, progress page, and error handlers.

#### Day 4 — Accounts and authentication
- Custom user model (`accounts.User`) with admin registration; local DB reset and migrations.
- Registration with validation, automatic login, and default-workspace provisioning.
- Login, POST-only logout, password change, and profile management.
- Login-required middleware protecting application routes behind a public allowlist.
- Public landing page and authenticated app shell with user menu and sign-out.
- Auth templates, bound form-field/messages partials, and auth/public CSS.

#### Day 5 — Workspace, audit, admin, settings
- Workspace membership model with roles, constraints and owner backfill migration.
- Workspace services, active-workspace session middleware/context and topbar switcher.
- Workspace list, create, edit and owner-only delete UI with permission guards.
- AuditLog model, recorder service, view decorator, auth signals and admin.
- Audit log table with workspace/action filters and pagination.
- Settings page service and shell; admin registrations; custom 403 page.
- Navigation entries for Workspaces and Audit Log.

#### Day 6 — Dataset models and registry UI
- Added `apps.datasets` with Dataset, DatasetVersion, DatasetColumn, DataSource and DataImport
  models, constraints, indexes and admin registrations.
- Dataset catalogue services with workspace scoping, writer permissions, slug generation,
  audit recording and filterable querying.
- Dataset list UI with search, workspace/type/status filters and pagination.
- Create/edit dataset forms and dataset detail page with metadata, version, schema and import
  sections (empty states included).

#### Day 7 — CSV, Excel and JSON import with validation
- Added CSV/XLSX/JSON parsers with header, row-count, empty-row and dtype validation.
- Import service with extension/content-type/size checks, sanitized path-confined storage,
  SHA-256 checksums, lifecycle statuses, dataset versions/columns and audit records.
- Upload page with accepted formats and inline validation report; dedicated import report page
  and import history links on dataset detail.
- Added openpyxl/pyarrow dependencies and configurable import size/row limits.

#### Day 8 — Normalization, Parquet, preview, versioning, DatasetService
- Added typed Arrow normalization, Parquet artifact writing, version checksums and full
  schema metadata; import failures now cover normalization errors.
- Added `DatasetService` with dataset/version/schema access, frame loading with column
  selection, artifact path confinement and membership enforcement.
- Added preview page with version selection, first rows, dtypes, null counts and min/max.
- Added latest-version column metadata editor with schema sync, immutability guards and
  `dataset.columns_updated` audit entries.
- Re-upload creates new versions while older artifacts remain unchanged (Gate G2).
