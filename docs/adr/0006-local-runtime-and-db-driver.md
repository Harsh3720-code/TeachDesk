# ADR-0006: Local runtime, database driver and database testing

- **Status:** Accepted
- **Date:** 2026-10-07
- **Decider:** Project owner

## Context

ADR-0003 chose SQLAlchemy 2.0 (async) and Alembic but left the asyncio
Postgres driver open. Before any domain tables exist, the project needs:

- a way to run the application and Postgres 16 with pgvector on a developer
  machine that matches CI and, later, the demo environment;
- a driver for the async engine;
- a policy for testing database code;
- a way for an orchestrator (docker compose now, the demo platform in Week 5)
  to tell "the process is alive" apart from "the process can serve requests".

## Options considered

### Async driver

1. **asyncpg.** Purpose-built for asyncio and fast. SQLAlchemy's most widely
   used async Postgres dialect (`postgresql+asyncpg://`).
2. **psycopg 3 (async mode).** One driver for sync and async code and closer
   to standard libpq behaviour, but its async path is less widely used with
   SQLAlchemy.

### Local runtime

1. **docker compose runs both the app and the database.** One command starts
   the whole stack, built from the same image that will be deployed.
2. **docker compose runs only the database; the app runs on the host.**
   Faster edit-reload loop, but the image is never exercised locally.

### Database tests

1. **A real Postgres + pgvector everywhere** (compose locally, a service
   container in CI).
2. **SQLite or mocks for unit tests, Postgres only in CI.** Faster and needs
   no Docker, but pgvector, Postgres types and SQL dialect differences cannot
   be emulated faithfully (see ADR-0003).

### Health checks

1. **Separate liveness and readiness endpoints.** `/health` says the process
   is up; `/ready` says its dependencies (the database) answer.
2. **One endpoint that also checks the database.** Simpler, but an
   orchestrator would restart a healthy process just because the database is
   briefly unavailable.

## Decision

- **Driver: asyncpg**, through SQLAlchemy 2.0's async engine.
- **Runtime: docker compose runs both services**: `app` (built from the
  project's `Dockerfile`) and `db` (`pgvector/pgvector:pg16`, data in the named
  volume `teachdesk-db-data`). `make run` remains for quick local work on the
  host against the Docker database.
- **Database tests use a real Postgres + pgvector everywhere.** They carry
  the pytest marker `integration`, and no database fakes are used for them.
  When `TEACHDESK_DATABASE_URL` is not set they are skipped with a visible
  reason; when it is set they must pass. CI always sets it.
- **Liveness and readiness are separate.** `GET /health` never touches the
  database. `GET /ready` runs a trivial query with a short timeout and
  returns 503 if the database does not answer.
- **Migrations are explicit.** They run only through `make migrate`, never
  automatically on start-up (consistent with ADR-0003).

## Consequences

- Running the full stack or the integration tests locally needs Docker
  (Docker Desktop with WSL 2 on Windows).
- The image built locally is the image that will be deployed, so packaging
  problems show up during development rather than at deployment.
- The app container reaches the database by its service name (`db`); tools on
  the host reach it on `localhost`. The two connection URLs therefore differ.
- Integration tests currently share the development database. A separate test
  database is an open question, to be decided with the first domain table.
- The compose file holds fixed, local-only Postgres credentials. Real
  environments take credentials from their secret store.
