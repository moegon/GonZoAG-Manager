.PHONY: help format lint type-check test coverage run

help:
	@echo "Available targets:"
	@echo "  format      - Format code with black and isort"
	@echo "  lint        - Lint code with flake8"
	@echo "  type-check  - Type check with mypy"
	@echo "  test        - Run tests"
	@echo "  coverage    - Run tests with coverage"
	@echo "  run         - Run the application"

format:
	black .
	isort .

lint:
	flake8 . --max-line-length=100 --extend-ignore=E203

type-check:
	mypy . || true

test:
	pytest tests/ -v

coverage:
	pytest tests/ --cov=. --cov-report=html --cov-report=term --cov-report=xml --cov-fail-under=60

run:
	opentelemetry-instrument uvicorn main:app --reload --host 0.0.0.0 --port 8000

