.PHONY: up down db install migrate dev-api dev-web check e2e api-types

COMPOSE = docker compose -f deploy/compose.yaml
# The owner of the local development database, used only to apply migrations.
DEV_OWNER_URL = postgresql+psycopg://abhiyanta:abhiyanta@localhost:5432/abhiyanta

up: ## Build and start everything on http://localhost:8080
	$(COMPOSE) up --build

down:
	$(COMPOSE) down

db: ## Start only PostgreSQL, for development and tests
	$(COMPOSE) up --detach --wait postgres

install:
	cd backend && uv sync
	cd web && npm ci

migrate:
	cd backend && ABHIYANTA_MIGRATION_DATABASE_URL=$(DEV_OWNER_URL) uv run python -m abhiyanta_db.migrate

dev-api:
	cd backend && uv run python -m abhiyanta_server

dev-web:
	cd web && npm run dev

check: ## Lint, type checks, tests with coverage, and web build. Run `make db` first.
	cd backend && uv run ruff check . && uv run ruff format --check . && uv run pyright && uv run pytest --cov
	cd web && npm run typecheck && npm run test:coverage && npm run build

e2e: ## Browser tests against the stack started by `make up`
	cd web && npx playwright install chromium && npm run e2e

api-types: ## Regenerate the web app's types after changing an API model
	cd backend && uv run python -m abhiyanta_server.openapi > ../web/src/api/openapi.json
	cd web && npm run gen:api
