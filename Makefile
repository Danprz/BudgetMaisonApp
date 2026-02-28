PYTHON ?= python3
VENV ?= .venv
VENV_BIN := $(VENV)/bin
PY := $(VENV_BIN)/python
PIP := $(VENV_BIN)/pip

.PHONY: install migrate seed dev test

install:
	$(PYTHON) -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

migrate:
	$(PY) scripts/migrate.py

seed:
	$(PY) scripts/seed.py

dev:
	$(PY) -m app.main --host 127.0.0.1 --port 8000

test:
	$(PY) -m unittest discover -s tests -v
