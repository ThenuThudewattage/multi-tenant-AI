.PHONY: help install dev run test lint format clean docker-build docker-up docker-down

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Targets:'
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-20s %s\n", $$1, $$2}'

install: ## Install dependencies
	pip install -e ".[dev]"

dev: ## Install development dependencies
	pip install -e ".[dev]"

requirements: ## Update requirements.txt
	pip install pip-tools
	pip-compile pyproject.toml -o requirements.txt

run: ## Run application locally
	uvicorn asgi:app --reload --host 0.0.0.0 --port 8000

test: ## Run tests
	pytest tests/ -v --cov=app --cov-report=html

test-watch: ## Run tests in watch mode
	pytest-watch tests/ -- -v

lint: ## Run linters
	ruff check app/
	black --check app/
	mypy app/

format: ## Format code
	black app/
	ruff check --fix app/

clean: ## Clean build artifacts
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf .coverage
	rm -rf htmlcov/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

db-init: ## Initialize database
	alembic upgrade head

db-migrate: ## Create new migration
	alembic revision --autogenerate -m "$(MSG)"

docker-build: ## Build Docker image
	docker build -t agentic-ai:latest .

docker-up: ## Start Docker Compose stack
	docker-compose up -d

docker-down: ## Stop Docker Compose stack
	docker-compose down

docker-logs: ## View Docker logs
	docker-compose logs -f

docker-clean: ## Remove Docker volumes (caution!)
	docker-compose down -v

db-shell: ## Access database shell
	docker-compose exec postgres psql -U agentic_user -d agentic_ai

redis-shell: ## Access Redis shell
	docker-compose exec redis redis-cli

app-shell: ## Access app container shell
	docker-compose exec app bash

check-health: ## Check API health
	curl -X GET http://localhost:8000/api/v1/health

docs-local: ## Open API docs locally
	open http://localhost:8000/docs

docs-redoc: ## Open ReDoc docs locally
	open http://localhost:8000/redoc

all: clean install lint test ## Run all checks
