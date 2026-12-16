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
