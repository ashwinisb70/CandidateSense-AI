from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_versioned_health_endpoint_returns_project_details() -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "project_name": "CandidateSense AI",
        "message": "CandidateSense AI API is healthy.",
    }


def test_legacy_health_endpoint_remains_available() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
