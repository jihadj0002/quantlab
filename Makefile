# QuantLab — developer entrypoints
PY := venv/bin/python
PIP := venv/bin/pip

.DEFAULT_GOAL := help

.PHONY: help install doctor lint test check migrate run seed backup

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

install: ## Create the venv (if missing) and install dev dependencies
	@test -d venv || python3 -m venv venv
	$(PIP) install --upgrade pip -q
	$(PIP) install -r requirements/development.txt -q
	@echo "Installed. Activate with: source venv/bin/activate"

doctor: ## Report environment diagnostics
	$(PY) scripts/doctor.py

lint: ## Run ruff lint and format check
	$(PY) -m ruff check .
	$(PY) -m ruff format --check .

test: ## Run the test suite (skips gracefully before the Django project exists)
	@if [ -f manage.py ]; then $(PY) -m pytest; else echo "No Django project yet — skipping tests."; fi

check: lint test ## Run lint and tests

migrate: ## Apply database migrations
	@if [ -f manage.py ]; then $(PY) manage.py migrate; else echo "No Django project yet."; fi

run: ## Start the local development server
	@if [ -f manage.py ]; then $(PY) manage.py runserver; else echo "No Django project yet."; fi

seed: ## Load demo/seed data
	@if [ -f manage.py ]; then $(PY) manage.py seed_demo; else echo "No Django project yet."; fi

backup: ## Back up the local database and artifacts
	@bash scripts/backup.sh
