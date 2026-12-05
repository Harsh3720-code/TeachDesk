# Changelog

One entry per completed step, newest first. Each entry records what changed,
why, and the key point worth being able to explain.

## 2026-12-05 — `feature/db-info`: Postgres + pgvector, docker compose and readiness

**What changed**

- Added ADR-0006, which chooses the asyncpg driver, docker compose for app and
  database, real Postgres for database tests, separate liveness and readiness
  endpoints, and explicit migrations.
- New dependencies: SQLAlchemy 2.x (async), asyncpg and Alembic.
- New setting `TEACHDESK_DATABASE_URL`, held as a `SecretStr` so the password
  never appears in logs or reprs. It is unset by default, which means no database.
- `app/db/engine.py`: `build_engine()` and `database_is_ready()`. The FastAPI
  `lifespan` creates the engine on start-up and disposes of it on shutdown.
- New `GET /ready`: 200 when the database answers `SELECT 1` within 2 seconds,
  otherwise 503. `GET /health` still never touches the database.
- Alembic set up under `app/db/migrations/`, with the URL read from settings.
  Revision `0001` enables the `vector` extension. There are no domain tables yet.
- `Dockerfile` (Python 3.12 slim, locked dependencies through uv, non-root user),
  `.dockerignore` and `docker-compose.yml`. The compose file runs the services
  `app` and `db` (`pgvector/pgvector:pg16`), with data in the volume
  `teachdesk-db-data`.
- New make targets: `up`, `down`, `migrate`.
- Tests:
  - the database URL setting;
  - `/ready` with no database and with an unreachable database;
  - `/health` staying up while the database is down;
  - two `integration` tests (`/ready` against a real database, and pgvector
    enabled by migrations). These skip with a printed reason when no URL is set.
- CI now starts a Postgres + pgvector service container, runs `make migrate`
  before `make test`, and builds the Docker image.
- Developer guide: Docker prerequisite, the new variable, commands, and
  instructions for running integration tests. Added "Separate test database"
  to the open questions.

**Why**

Ingestion, retrieval, drafts and the audit log all need Postgres. Building the
database plumbing on its own, before any domain table, keeps the next steps
focused on features. It also proves the full path works: the image builds, the
app connects, migrations run and pgvector is available, both locally and in CI.

**Key point**

"Liveness and readiness are different questions. `/health` asks whether the
process is alive, and `/ready` asks whether it can serve requests. If they were
one check, an orchestrator would restart a healthy app just because the database
blipped. Database tests run against real Postgres with pgvector, never SQLite,
because vector search and Postgres types can't be faked faithfully."

## 2026-10-01 — `feature/app-skeleton`: application skeleton and tooling

**What changed**

- Added ADR-0005: commit messages follow Conventional Commits, with the type
  (`feat`, `fix`, `docs`, `test`, `refactor`, `build`, `ci`, `chore`) chosen
  per change.
- Added `.gitattributes` so text files always use LF line endings, whatever
  each machine's git settings are.
- Added the first application code: `create_app()` (an application factory)
  in `app/main.py`, `Settings` in `app/config.py`, and `GET /health`.
- Configuration comes from four `TEACHDESK_*` environment variables, listed
  with defaults in `.env.example`. The two model names default to the values
  in `SPEC.md` §4 and appear nowhere else in the code.
- Added FastAPI, uvicorn and pydantic-settings, and the dev tools pytest,
  httpx, ruff and mypy. Their settings live in `pyproject.toml`.
- New make targets: `lint` (ruff + `mypy --strict`), `test`, `format`, `run`.
- Seven tests: the health endpoint, settings defaults, overrides and
  validation, and LibreOffice discovery.
- `make docs` now finds LibreOffice in its default Windows location, since
  the Windows installer does not add it to `PATH`.
- Developer guide: configuration table, new commands, and a *Windows setup*
  section.
- Added continuous integration (`.github/workflows/ci.yml`). Every pull request
  into `main`, and every push to `main`, runs `uv sync --locked`, `make lint`,
  `make test` and a Word-only handbook build on Ubuntu. Superseded pull-request
  runs are cancelled; runs on `main` are not.
- Added "Pin GitHub Actions to commit SHAs (with Dependabot)" to the open
  questions.

**Why**

Every later feature needs somewhere to live and a way to be checked. Getting
the app factory, typed configuration and quality gates in place first means
each feature from here on is a small, tested change on a known-good base.

**Key point**

"The app is built by a factory, not a global, so tests can build it with their
own settings and never pick up a developer's `.env`. Configuration is typed and
validated at startup, so a typo in an environment variable fails loudly instead
of silently running with a bad value."

## 2026-09-28 — `feature/project-info`: project information and documentation pipeline

**What changed**

- Added `SPEC.md` (product requirements) and `CLAUDE.md` (engineering rules)
  to the repository.
- Added a `README.md` front page.
- Created this Engineering Handbook as Markdown chapters in `docs/handbook/`,
  and the first four Architecture Decision Records in `docs/adr/`.
- Added `scripts/build_docs.py` and `make docs`, which build the handbook into
  a styled Word document and a PDF in `docs/build/`. The PDF step drives
  LibreOffice through its scripting bridge so the contents page is filled in
  with page numbers before export.
- Set up the Python project with uv: `pyproject.toml`, `uv.lock` and
  `.python-version` (3.12). The only dependency so far is `pypandoc-binary`
  (development), which bundles a pinned pandoc.
- Added `docs/templates/reference.docx`, the Word style template (A4, house
  fonts and colours).

**Why**

Documentation had to exist in Word/PDF form, but binary files cannot be
reviewed or diffed. Keeping Markdown as the source and generating Word/PDF gives
both: reviewable text in pull requests and professional documents on demand.
Recording decisions as ADRs from day one means every "why did you choose X?"
has a written, dated answer.

**Key point**

"Documentation is treated like code: it lives next to the code, is reviewed in
the same pull request, and is built reproducibly — the pandoc version is pinned
in the lockfile, and every built copy is stamped with the git commit it came
from."

## 2026-09-28 — `main`: repository initialised

**What changed**

- Created the default branch `main` with a root commit containing only
  `.gitignore`.

**Why**

A pull request needs a base branch. Committing `.gitignore` first means
secrets (`.env`, key files), virtual environments, caches and generated
documents are excluded before any other file is added.
