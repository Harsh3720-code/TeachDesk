"""Alembic environment: runs migrations through the async engine.

The URL comes from ``TEACHDESK_DATABASE_URL`` (via ``Settings``), never from
``alembic.ini``. Run with ``make migrate``; the app never migrates on start-up.
"""

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy.engine import Connection

from app.config import Settings
from app.db.engine import build_engine

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# No ORM models yet; set to the declarative Base's metadata with the first one.
target_metadata = None


def run_migrations_offline() -> None:
    """Not supported: emitting SQL scripts needs a URL in alembic.ini."""
    raise RuntimeError("Offline migrations are not supported; use `make migrate`.")


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    settings = Settings()
    if settings.database_url is None:
        raise RuntimeError("TEACHDESK_DATABASE_URL is not set.")
    engine = build_engine(settings.database_url)
    async with engine.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
