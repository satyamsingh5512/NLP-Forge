VENV := .venv
PYTHON := $(VENV)/bin/python
PIP := $(VENV)/bin/pip
PYTEST := $(VENV)/bin/pytest
UVICORN := $(VENV)/bin/uvicorn
RUFF := $(VENV)/bin/ruff

.PHONY: venv install test test-cov lint lint-fix dev docker-up docker-down

$(VENV)/bin/activate:
	python3 -m venv $(VENV)

venv: $(VENV)/bin/activate

install: venv
	$(PIP) install --upgrade pip --quiet
	$(PIP) install -e ".[dev]" --quiet
	$(VENV)/bin/python -m spacy download en_core_web_sm

test: install
	$(PYTEST) tests/ -v --no-cov

test-cov: install
	$(PYTEST) tests/ -v --cov=app --cov-report=term-missing --cov-fail-under=80

lint: install
	$(RUFF) check app/ tests/
	$(RUFF) format --check app/ tests/

lint-fix: install
	$(RUFF) check --fix app/ tests/
	$(RUFF) format app/ tests/

dev: install
	$(UVICORN) app.main:app --reload --host 0.0.0.0 --port 8000

docker-up:
	docker compose -f ../../infra/docker-compose.yml up --build -d

docker-down:
	docker compose -f ../../infra/docker-compose.yml down
