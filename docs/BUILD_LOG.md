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

