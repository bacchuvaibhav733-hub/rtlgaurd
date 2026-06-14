# RTLGuard - reproducible Makefile
# Standard targets for development, testing, evaluation, and packaging.

.PHONY: help install install-dev lint format type-check test test-cov \
        pipeline clean docs build publish-docker run-cli

PYTHON ?= python
PIP    ?= $(PYTHON) -m pip

help:  ## Show this help message
	@$(PYTHON) scripts/print_help.py

install:  ## Install runtime dependencies
	$(PIP) install -r requirements.txt

install-dev:  ## Install all development dependencies
	$(PIP) install -r requirements-dev.txt
	$(PIP) install -e .

lint:  ## Run ruff linter
	ruff check rtlguard tests scripts

format:  ## Auto-format code with black + ruff
	black rtlguard tests scripts
	ruff check --fix rtlguard tests scripts

type-check:  ## Static type analysis
	mypy rtlguard

test:  ## Run unit tests
	pytest tests/

test-cov:  ## Run tests with coverage report
	pytest tests/ --cov=rtlguard --cov-report=term-missing --cov-report=html

pipeline:  ## Run the full data -> training -> evaluation pipeline
	bash scripts/run_full_pipeline.sh

clean:  ## Remove build artifacts and caches
	rm -rf build/ dist/ .pytest_cache/ .ruff_cache/ .mypy_cache/ htmlcov/
	find . -name "__pycache__" -type d -exec rm -rf {} +

docs:  ## Build documentation
	mkdocs build --strict

build:  ## Build sdist and wheel
	$(PYTHON) -m build

publish-docker:  ## Build Docker image
	docker build -t rtlguard:latest .

run-cli:  ## Run the CLI in development mode
	$(PYTHON) -m rtlguard.cli --help
