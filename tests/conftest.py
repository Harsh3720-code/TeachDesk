"""Shared pytest fixtures."""

import os
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.config import Settings
from app.main import create_app


@pytest.fixture
def client() -> Iterator[TestClient]:
    """A test client for an app built with test settings, ignoring any local .env."""
    settings = Settings(_env_file=None, env="test")
    with TestClient(create_app(settings)) as test_client:
        yield test_client


@pytest.fixture
def database_url() -> SecretStr:
    """The real test database URL; skips the test when none is configured (ADR-0006)."""
    url = os.environ.get("TEACHDESK_DATABASE_URL")
    if not url:
        pytest.skip("TEACHDESK_DATABASE_URL not set")
    return SecretStr(url)
