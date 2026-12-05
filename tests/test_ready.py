import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.config import Settings
from app.main import create_app

# Nothing listens on port 1, so connecting fails straight away.
UNREACHABLE_URL = "postgresql+asyncpg://teachdesk:teachdesk@127.0.0.1:1/teachdesk"


def _client(database_url: SecretStr | None) -> TestClient:
    settings = Settings(_env_file=None, env="test", database_url=database_url)
    return TestClient(create_app(settings))


def test_ready_without_database_is_503() -> None:
    # Passing None explicitly overrides TEACHDESK_DATABASE_URL, which CI sets.
    with _client(None) as client:
        response = client.get("/ready")

    assert response.status_code == 503
    assert response.json() == {"status": "not ready"}


def test_ready_with_unreachable_database_is_503() -> None:
    with _client(SecretStr(UNREACHABLE_URL)) as client:
        response = client.get("/ready")

    assert response.status_code == 503
    assert response.json() == {"status": "not ready"}


def test_health_ignores_database() -> None:
    with _client(SecretStr(UNREACHABLE_URL)) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.integration
def test_ready_with_database_is_200(database_url: SecretStr) -> None:
    with _client(database_url) as client:
        response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}
