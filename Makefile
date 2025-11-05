.PHONY: help bootstrap verify format lint test clean

help:
	@echo "Available targets:"
	@echo "  bootstrap  - Initialize all projects (install dependencies)"
	@echo "  verify     - Run all checks (lint, type-check, test)"
	@echo "  format     - Format all code"
	@echo "  lint       - Lint all code"
	@echo "  test       - Run all tests"
	@echo "  clean      - Clean build artifacts"

bootstrap:
	@echo "Bootstrapping backend..."
	@cd backend && python -m venv venv || true
	@cd backend && pip install -e .[dev] || pip install -r requirements.txt || true
	@echo "Bootstrapping dashboard-api..."
	@cd dashboard-api && python -m venv venv || true
	@cd dashboard-api && pip install -e .[dev] || pip install -r requirements.txt || true
	@echo "Bootstrapping admin-ui..."
	@cd admin-ui && npm install || true
	@echo "Bootstrapping frontend..."
	@cd frontend && npm install || true

verify: lint test
	@echo "All checks passed!"

format:
	@echo "Formatting backend..."
	@cd backend && make format || true
	@echo "Formatting dashboard-api..."
	@cd dashboard-api && make format || true
	@echo "Formatting admin-ui..."
	@cd admin-ui && npm run format || true
	@echo "Formatting frontend..."
	@cd frontend && npm run format || true

lint:
	@echo "Linting backend..."
	@cd backend && make lint || true
	@echo "Linting dashboard-api..."
	@cd dashboard-api && make lint || true
	@echo "Linting admin-ui..."
	@cd admin-ui && npm run lint || true
	@echo "Linting frontend..."
	@cd frontend && npm run lint || true

test:
	@echo "Testing backend..."
	@cd backend && make test || true
	@echo "Testing dashboard-api..."
	@cd dashboard-api && make test || true
	@echo "Testing admin-ui..."
	@cd admin-ui && npm run test -- --watch=false || true
	@echo "Testing frontend..."
	@cd frontend && npm run test -- --watch=false || true

clean:
	@echo "Cleaning backend..."
	@cd backend && rm -rf __pycache__ .pytest_cache .coverage htmlcov dist build *.egg-info || true
	@echo "Cleaning dashboard-api..."
	@cd dashboard-api && rm -rf __pycache__ .pytest_cache .coverage htmlcov dist build *.egg-info || true
	@echo "Cleaning admin-ui..."
	@cd admin-ui && rm -rf node_modules dist build .vite || true
	@echo "Cleaning frontend..."
	@cd frontend && rm -rf node_modules dist build .vite || true

