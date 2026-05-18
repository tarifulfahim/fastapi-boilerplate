from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.app import create_app
from app.core.settings import Settings


def test_app_starts_with_minimal_settings() -> None:
    app = create_app(Settings(environment="test"))
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_openapi_schema_uses_versioned_url() -> None:
    app = create_app(Settings(environment="test"))
    client = TestClient(app)

    response = client.get("/api/v1/openapi.json")

    assert response.status_code == 200
    assert response.json()["info"]["title"] == "FastAPI Boilerplate"


def test_root_endpoint_returns_service_metadata() -> None:
    app = create_app(Settings(environment="test"))
    client = TestClient(app)

    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "name": "FastAPI Boilerplate",
        "version": "0.1.0",
        "environment": "test",
        "docs_url": "/docs",
    }


def test_docs_can_be_disabled() -> None:
    app = create_app(Settings(environment="test", enable_docs=False))
    client = TestClient(app)

    assert client.get("/docs").status_code == 404
    assert client.get("/redoc").status_code == 404
    assert client.get("/api/v1/openapi.json").status_code == 404


def test_error_response_shape() -> None:
    app = create_app(Settings(environment="test"))
    client = TestClient(app)

    response = client.get("/missing")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "http_error"
    assert response.json()["error"]["path"] == "/missing"


def test_ready_endpoint_reports_database_disabled_by_default() -> None:
    app = create_app(Settings(environment="test"))
    client = TestClient(app)

    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready", "database": "disabled"}


def test_operational_routes_are_not_canonical_under_api_prefix() -> None:
    app = create_app(Settings(environment="test"))
    client = TestClient(app)

    assert client.get("/api/v1/health").status_code == 404
    assert client.get("/api/v1/ready").status_code == 404
