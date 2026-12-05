"""Async SQLAlchemy engine and a readiness probe for the database."""

import asyncio
import logging

from pydantic import SecretStr
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

logger = logging.getLogger(__name__)


def build_engine(url: SecretStr) -> AsyncEngine:
    """Create the async engine (asyncpg driver, ADR-0006).

    ``pool_pre_ping`` checks a pooled connection before use, so a database
    restart does not surface as an error on the next request.
    """
    return create_async_engine(url.get_secret_value(), pool_pre_ping=True)


async def database_is_ready(engine: AsyncEngine, timeout_seconds: float) -> bool:
    """Return True if the database answers a trivial query within the timeout."""
    try:
        async with asyncio.timeout(timeout_seconds):
            async with engine.connect() as connection:
                await connection.execute(text("SELECT 1"))
    except (TimeoutError, SQLAlchemyError, OSError) as error:
        # Log the error type only: messages can include the connection URL.
        logger.warning("Database not ready: %s", type(error).__name__)
        return False
    return True
