# Build Log

Daily evidence of what was built, how it was verified, and any known gaps.
See `docs/PROGRESS.md` for the generated status board.

---

## Day 1 — Repository, documentation, environment

- **Date:** 2026-12-16
- **Phase:** Foundation
- **Goal:** establish a reproducible workspace and the documentation contract before application code.

### Built

- Git repository initialized (branch `main`, remote `origin` → GitHub `jihadj0002/quantlab`).
- `.gitignore` and `.editorconfig`.
- Python 3.14 virtualenv; installed Django 6.1.4, django-environ 0.14.0, pytest 9.2.0,
  pytest-django 4.14.0, coverage 7.18.0, ruff 0.17.7.
- Pinned `requirements/{base,development,future}.txt`.
- `pyproject.toml` (ruff + pytest + coverage), `Makefile`, `.env.example`, `README.md`.
- `scripts/doctor.py`, `scripts/backup.sh`, `scripts/render_progress.py`.
- Full directory skeleton per `IMPLEMENTATION_PLAN.md` §4.1.
- Documentation set (SRS §23) plus progress model `apps/core/progress_data.py`.

### Verified

- `make doctor` — reports Python, virtualenv, Sqlite, Django, Git and Redis status.
- `make lint` — ruff check + format check pass.

### Known gaps / notes

- Database resolved to Sqlite (plan) over PostgreSQL (SRS); swappable later behind one loader.
- Python runtime is 3.14 (system); Django pinned to latest stable (6.1.4) which supports it.
- No Django project or web page yet — the deliverable for Day 1 is terminal-verifiable by design.
- Day 2 creates the Django project, settings split, and `/` + `/health/`.

---

## Day 2 — Django project, Sqlite, health check

- **Date:** 2026-12-16
- **Phase:** Foundation
- **Goal:** a running local application with verified database connectivity.

### Built

- `manage.py` and the `config` package with split settings: `base.py`, `development.py`,
  `local.py` (env-driven via django-environ; `.env` optional, sane defaults).
- `config/urls.py`, `config/wsgi.py`, `config/asgi.py`.
- `apps/core` (AppConfig + views): landing page and JSON health endpoint.
- Sqlite database configured through `QUANTLAB_DB_PATH` (default `db.sqlite3`).
- Base document shell (`templates/base/base.html`), landing page
  (`templates/dashboard/landing.html`), and a minimal `static/css/app.css`.
- Tests: health success, health failure path (DB check monkeypatched), landing render.

### Verified

- `python manage.py check` — no issues.
- `make migrate` — all built-in migrations applied; `db.sqlite3` created.
- `make test` — 3 passed.
- `make lint` — ruff check + format clean.
- Live server: `GET /health/` → `200 {"status":"ok","app":"quantlab","database":"ok"}`;
  `GET /` renders the QuantLab landing page.

### Known gaps / notes

- Auth uses Django's default `User` for now. Day 4 introduces the custom user model; the local
  database is reset at that point (no user data exists yet), which is safe pre-Day 6.
- Settings resolve the database path relative to `BASE_DIR` when a relative path is given.

---

## Day 3 — Design system, layout, navigation, progress page

- **Date:** 2026-12-16
- **Phase:** Foundation
- **Goal:** a coherent application shell with no dead navigation and a visible build-progress surface.

### Built

- Design tokens and expanded `static/css/app.css`: color/status/spacing tokens, app shell,
  sidebar, topbar, cards, metric cards, tables, badges, buttons, alerts, empty states, forms,
  filter bar, pagination, tabs, modal, chart container, provenance panel, checklist, error pages,
  focus-visible states and responsive behavior.
- Base layout (`templates/base/layout.html`) with sidebar + topbar + content region.
- Reusable component partials: sidebar, topbar, page_header, card, metric_card, table, pagination,
  form_field, filter_bar, alert, empty_state, badge, tabs, modal, chart_container,
  provenance_panel.
- Navigation model (`apps/core/navigation.py`, SRS §18) and context processor; sidebar rendered
  from data, with 24 destinations and active-route highlighting.
- Placeholder pages for every not-yet-built destination with a "Planned for Day N" note.
- Progress page (`/progress/`) reading `apps/core/progress_data.py`: summary metrics, phases, days,
  gates and the 17-item acceptance checklist.
- Error views + templates for 404 and 500.

### Verified

- `make check` — lint clean, 32 tests passed (route smoke test for every nav entry, sidebar coverage,
  progress page, placeholder day, custom 404 and 500).
- Live server: `/`, `/progress/`, `/datasets/`, `/lab/mathematics/`, `/finance/assets/`, `/reports/`,
  `/settings/` all return 200; 24 nav links render; progress page shows status badges.

### Known gaps / notes

- All non-foundation modules are placeholders until their scheduled days.
- Sidebar items become real routes as their apps are built; URL names stay stable.

## Day 4 — Accounts and authentication

### Built

- Custom `User` model (`apps/accounts`) with `display_name`, registered in admin with `UserAdmin`;
  `AUTH_USER_MODEL = "accounts.User"`.
- Minimal `Workspace` model (`apps.workspace`) with owner FK; `create_default_workspace` service
  provisions a default workspace on registration.
- Registration form: unique username, case-insensitive unique email, password confirmation and
  Django password validators; automatic login after registration.
- Login, POST-only logout and password change via Django auth class-based views with styled forms.
- Profile page and form (display name/email) plus account and security cards.
- `LoginRequiredMiddleware`: public allowlist (landing, `/accounts/`, `/admin/`, `/health`,
  static/media); all other routes redirect anonymous users to login with `next`.
- Public landing page with sign-in/register CTAs; authenticated landing renders the overview
  dashboard with user menu and sign-out in the topbar.
- Auth layout and templates (`accounts/*`, `public/landing.html`), bound form-field and messages
  partials; expanded CSS for auth, public landing, forms and profile.
- Local DB reset (safe pre-Day 6) and new migrations: `accounts.0001_initial`,
  `workspace.0001_initial`.
- Ruff per-file ignore for long autogenerated migration strings.

### Verified

- `make check` — lint clean, **52 tests passed**, including registration, duplicate username/email,
  password mismatch and weak password, CSRF enforcement, login success/failure, POST-only logout,
  protected-route redirects with `next`, public pages, password change, profile update and
  workspace provisioning.
- Live HTTP smoke against the real server with CSRF cookies: public landing 200; `/datasets/` and
  `/progress/` redirect anonymously to login; register POST → 302 `/` with authenticated session;
  overview and profile render; logout POST → 302; protected route redirects again; wrong login
  shows the error; correct login → 302 `/`; workspace count = 1.
- `make migrate` clean against a fresh SQLite database.

### Known gaps / notes

- Workspace is minimal on Day 4 (name/owner); membership, active-workspace switching, audit and
  admin UI arrive Day 5.
- Password hashing uses Django defaults; sessions are database-backed.
- Email uniqueness is enforced at form level, case-insensitively.

## Day 5 — Workspace, audit, admin, settings

### Built

- `WorkspaceMembership` model with roles (owner/admin/member/viewer), unique membership
  constraint, indexes, owner-provisioning helpers and a backfill data migration.
- Workspace services: provisioning, create/update/delete, membership add/remove with permission
  guards, role helpers, active-workspace session resolution and switching.
- `ActiveWorkspaceMiddleware` plus `workspace_context` template processor; topbar workspace
  switcher with safe `next` handling.
- Workspace management UI: list with roles/member counts/active state, create/edit form,
  owner-only delete confirmation with last-workspace guard.
- Audit app: `AuditLog` model (workspace/user scoped, JSON metadata, IP, indexed timestamps),
  `record()` recorder with JSON-safe metadata, `@audit_action` view decorator, and auth
  login/logout signal receivers.
- Audit log UI: workspace-scoped visible entries, workspace/action filters and pagination.
- Settings page service and shell (account, active workspace, platform, planned preferences).
- Admin registrations for Workspace, WorkspaceMembership, AuditLog; custom 403 page.
- Navigation additions for Workspaces and Audit Log; `/settings/` now a real route.

### Verified

- `make check` — lint clean, **80 tests passed** (workspace provisioning, create/edit/delete,
  isolation and permission guards, safe switching/redirects, membership services, audit
  recorder/visibility/filters/pagination, decorator, login/logout auditing, admin access
  control and settings page).
- Live HTTP smoke: register → default workspace; create "Second Lab" → active; switch back
  to first workspace; audit filtered by workspace shows only workspace-scoped entries;
  settings page renders active workspace; non-staff `/admin/` redirects to admin login;
  switching to a foreign workspace returns 403.
- Migrations applied cleanly (`workspace.0002`, `workspace.0003`, `audit.0001`).

### Known gaps / notes

- Membership management UI (invite/remove member screens) is not built yet; services and admin
  support it. Workspace scoping becomes visible in the dataset catalogue from Day 6.
- Login/logout events are workspace-scoped once the first workspace exists; entries created
  before any workspace is provisioned remain unscoped.


## Day 6 — Dataset models and registry UI

### Built

- `apps/datasets` with models: `Dataset`, `DatasetVersion`, `DatasetColumn`, `DataSource`,
  `DataImport`; enums for dataset type/status, version status, column type, missing policy,
  import status and file format.
- Constraints/indexes: workspace-scoped unique dataset slug, unique version number per dataset,
  unique column name per version, composite indexes for catalogue/version/column/import queries.
- Slug generator with collision suffixes and model validation; auto-incrementing dataset
  versions.
- Dataset services: create/update with writer guard, audit records (`dataset.created`,
  `dataset.updated`), workspace-scoped lookup with membership/write checks, and a filterable
  list query (search, type, status, workspace/all-workspaces).
- Catalogue UI: list with search, workspace/type/status filters and pagination; create/edit
  forms; detail page with metadata, latest version, versions table, schema table and import
  history sections (empty states included).
- Admin registrations for all dataset models; `apps.datasets` wired into settings and URLs.
- Migration `datasets.0001_initial`; navigation route `/datasets/` now a real page.

### Verified

- `make check` — lint clean, **105 tests passed** (model validation, slug uniqueness and
  collision handling, version/column constraints, service permissions and audit records, list
  filters/scoping, pagination, create/detail/edit views, viewer 403 and 404 paths).
- Live HTTP smoke: login → `/datasets/` → create "Smoke Prices" (time_series) → appears in
  filtered list → detail page shows metadata, Versions/Schema/Imports sections → edit rename
  succeeds; no server errors.
- Migration applied cleanly.

### Known gaps / notes

- File upload, parsing, validation reports and artifact storage arrive Day 7; version
  population/preview/Parquet normalization arrive Day 8.
- Dataset delete UI is intentionally deferred until import/version lifecycle handling exists
  (admin can delete for now).

## Day 7 — CSV, Excel and JSON import with validation

### Built

- Format parsers (`apps/datasets/parsers.py`): CSV (UTF-8, delimiter sniffing), XLSX via
  openpyxl, and JSON arrays / `data`+`columns` objects.
- Validation: header detection, empty/duplicate/oversized header names, row column-count
  mismatches with source row numbers, empty-row skipping, row limits and type inference
  (integer, float, boolean, date, datetime, string).
- Import service (`apps/datasets/import_service.py`): extension/content-type/size checks,
  filename sanitization, path-confined storage under `MEDIA_ROOT/imports/<workspace>/<dataset>/`,
  SHA-256 checksums, import lifecycle (`processing → completed/failed`), dataset version and
  column creation, and audit records (`dataset.imported`, `dataset.import_failed`).
- Upload UI with accepted formats/limits and an inline validation report; dedicated import
  report page; import history links from dataset detail.
- Settings `DATASET_IMPORT_MAX_BYTES` (10 MB) and `DATASET_IMPORT_MAX_ROWS` (100k); runtime
  dependencies openpyxl 3.1.5 and pyarrow 26.0.1 pinned.

### Verified

- `make check` — lint clean, **129 tests passed** (parser types/duplicates/row errors/empty
  rows/encoding/limits, XLSX and JSON shapes, service lifecycle/audit, extension/MIME/size
  rejection, traversal-safe filenames, viewer/foreign permissions, upload and report views).
- Live HTTP smoke: upload good CSV → version v1 with 2 rows and schema columns; upload broken
  CSV → validation report shows row 3 and "Expected 2 columns, found 1"; no server errors.
- Plan amendment applied for Days 10/12–15 (expanded statistics, probability/RV/distribution
  and sampling/inference scope).

### Known gaps / notes

- Parsed values remain in the original artifact; Parquet normalization, preview, column
  metadata editing and the DatasetService arrive Day 8.
- Imports fail atomically on any row error (no partial imports); this is intentional for
  trustworthiness.

## Day 8 — Normalization, Parquet, preview, versioning, DatasetService

### Built

- Normalization (`apps/datasets/normalization.py`): converts parsed rows into typed PyArrow
  columns (int64, float64, boolean, date32, timestamp, string) and writes Parquet bytes;
  normalization failures fail the import cleanly.
- Import service now stores a versioned Parquet artifact beside the original upload, records
  the Parquet SHA-256 as the version checksum, and builds full schema metadata (types, units,
  timezones, missing policy, nullability, descriptions).
- `DatasetService` (`apps/datasets/dataset_service.py`): `get_dataset`, `get_version`,
  `get_schema`, `get_frame(version, columns)` with membership checks, artifact path
  confinement, ready-state enforcement and column selection errors.
- Preview helpers: first-row table, dtypes, null counts and min/max ranges.
- Preview UI with version pills, summary cards, first-rows table and column profile;
  version links from dataset detail.
- Column metadata editor (latest version only): unit, timezone, missing policy, nullability,
  description; schema JSON updates without rewriting the artifact or checksum; audit
  `dataset.columns_updated`; older versions remain immutable.
- Re-upload creates a new version while older versions keep their own artifacts/checksums.

### Verified

- `make check` — lint clean, **146 tests passed** (Arrow type normalization, overflow failure,
  Parquet artifact/checksum/schema, DatasetService frame selection/errors/permissions,
  v1/v2 immutability, preview rows/profile/limit/version selection/foreign/user restrictions,
  column editor validation/schema sync/immutability/audit).
- Live HTTP smoke: new dataset → upload v1 CSV → upload v2 CSV → preview defaults to v2
  showing Gamma/Delta/Epsilon; `?version=1` shows Alpha/Beta with null count; detail lists
  both versions with preview links; column metadata editor renders for latest version.
- **Gate G2 passed**: upload, validate, preview and version flows work end to end.

### Known gaps / notes

- Framing uses PyArrow directly; pandas/NumPy integration lands with the engine days
  (Days 10–15) through the same DatasetService.
- Preview column list selection is available through `DatasetService.get_frame(columns=...)`;
  the user-facing numerical-column picker arrives with statistics labs (Days 11–13).
