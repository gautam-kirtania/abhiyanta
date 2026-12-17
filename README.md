# Abhiyanta

An open source, multi-tenant platform for remote agentic coding. The goal: start a coding
task from a browser, close the tab, and come back to a branch or pull request.

> **Status: skeleton.** The services start and the database keeps organizations apart,
> but sign-in, sessions and agents are not built yet. Do not expose it to the internet.

## Try it

You need Docker with Compose.

```sh
docker compose -f deploy/compose.yaml up --build
```

Then open <http://localhost:8080>. The page shows whether the API and database are working.

## Develop

You also need [uv](https://docs.astral.sh/uv/) and Node.js (22.22.2 or later in the 22
line, or 24.15 or later).

```sh
make install   # Python and web dependencies
make db        # PostgreSQL in Docker
make migrate   # create the tables
make dev-api   # API on http://localhost:8000, docs at /api/v1/docs
make dev-web   # web app on http://localhost:5173 (second terminal)
make check     # everything CI checks except the containers
make api-types # after changing an API model
```

Tests create and drop a database called `abhiyanta_test`. Tests that need PostgreSQL are
skipped if it is not running (in CI they fail instead).

## Layout

| Path | Contents |
| --- | --- |
| `backend/server` | FastAPI control plane: api, worker and gateway roles |
| `backend/runner` | Program that will run inside each sandbox |
| `backend/protocol` | Session states, events and runner message names |
| `backend/db` | SQLAlchemy models and Alembic migrations |
| `backend/drivers` | Sandbox drivers (Docker, Kubernetes), not implemented yet |
| `backend/adapters` | Launch settings per coding agent |
| `web` | React and TypeScript app |
| `images` | Sandbox base image |
| `deploy` | Docker Compose file |
| `docs` | Architecture and decision records |

See [docs/architecture.md](docs/architecture.md), [CONTRIBUTING.md](CONTRIBUTING.md) and
[SECURITY.md](SECURITY.md).

## License

[Apache-2.0](LICENSE)
