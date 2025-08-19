.PHONY: help install install-dev format lint test clean run run-single
.DEFAULT_GOAL := help

help:  ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install:  ## Install the package and dependencies
	pip install -e .

install-dev:  ## Install development dependencies
	pip install -e ".[dev]"
	pre-commit install

format:  ## Format code with black and isort
	black src/ tests/
	isort src/ tests/

lint:  ## Run linting checks
	flake8 src/ tests/
	black --check src/ tests/
	isort --check-only src/ tests/
	mypy src/

test:  ## Run tests
	pytest

test-cov:  ## Run tests with coverage report
	pytest --cov-report=html --cov-report=term

clean:  ## Clean up build artifacts
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete

run:  ## Run the monitor in continuous mode
	python3 -m hawkes_bay_monitor.cli

run-single:  ## Run a single check
	python3 -m hawkes_bay_monitor.cli --single

setup:  ## Initial setup (copy config files)
	cp .env.example .env
	@echo "Created .env file. Please edit it with your configuration."
	@echo "The config.json file will be created automatically on first run."
