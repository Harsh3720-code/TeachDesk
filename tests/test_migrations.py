import asyncio

import pytest
from pydantic import SecretStr
from sqlalchemy import text

from app.db.engine import build_engine


async def _installed_extensions(database_url: SecretStr) -> set[str]:
    engine = build_engine(database_url)
    try:
        async with engine.connect() as connection:
            result = await connection.execute(text("SELECT extname FROM pg_extension"))
            return set(result.scalars())
    finally:
        await engine.dispose()


@pytest.mark.integration
def test_migrations_enable_pgvector(database_url: SecretStr) -> None:
    # Expects `make migrate` to have run first, as CI does.
    assert "vector" in asyncio.run(_installed_extensions(database_url))
