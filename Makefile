.PHONY: help install dev install-dev lint typecheck test test-cov db-init db-migrate db-upgrade run-api run-worker run-web build push compose-up compose-down clean seed

PYTHON ?= python
PIP ?= $(PYTHON) -m pip
COMPOSE ?= docker compose

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-18s\033[0m %s\n", $$1, $$2}'

install: ## Install runtime dependencies
	$(PIP) install -r requirements.txt

dev: ## Install development dependencies
	$(PIP) install -r requirements-dev.txt

lint: ## Run ruff linter
	ruff check src/ tests/ scripts/

typecheck: ## Run mypy type checker
	mypy src/videoforge --ignore-missing-imports

test: ## Run test suite
	pytest tests/ -v

test-cov: ## Run tests with coverage
	pytest tests/ --cov=videoforge --cov-report=term-missing

db-init: ## Initialize alembic
	alembic init alembic

db-migrate: ## Create a new migration (usage: make db-migrate MSG="add column")
	alembic revision --autogenerate -m "$(MSG)"

db-upgrade: ## Apply migrations
	alembic upgrade head

db-downgrade: ## Rollback last migration
	alembic downgrade -1

run-api: ## Start API server (dev)
	uvicorn videoforge.main:app --reload --host 0.0.0.0 --port 8000

run-worker: ## Start Celery worker (dev)
	celery -A videoforge.workers.celery_app worker -l info -Q default,generation,evaluation,cleanup

run-beat: ## Start Celery beat (scheduler)
	celery -A videoforge.workers.celery_app beat -l info

run-web: ## Start web frontend (dev)
	cd web && npm run dev

build: ## Build docker images
	$(COMPOSE) -f docker/docker-compose.yml build

up: ## Start full stack
	$(COMPOSE) -f docker/docker-compose.yml up -d

down: ## Stop full stack
	$(COMPOSE) -f docker/docker-compose.yml down

logs: ## Tail logs
	$(COMPOSE) -f docker/docker-compose.yml logs -f

seed: ## Seed demo data
	$(PYTHON) -m videoforge.cli.commands.init seed-demo

clean: ## Remove build artifacts
	rm -rf build dist *.egg-info .pytest_cache .mypy_cache .ruff_cache htmlcov
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
