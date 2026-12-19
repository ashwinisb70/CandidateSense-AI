from fastapi.testclient import TestClient
from bson import ObjectId
from pymongo.errors import PyMongoError, ServerSelectionTimeoutError
from types import SimpleNamespace

from app.main import app
import app.main as main_module

client = TestClient(app)


def test_create_candidate_accepts_valid_profile(monkeypatch) -> None:
    inserted_id = ObjectId()
    candidates = MockCandidates(insert_result=inserted_id)
    monkeypatch.setattr(main_module, "get_candidates_collection", lambda: candidates)

    response = client.post(
        "/api/v1/candidates",
        json={
            "candidate_name": "  Alex Doe  ",
            "email": "alex@example.com",
            "job_role": " Backend Engineer ",
            "experience": 3.5,
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "status": "created",
        "message": "Candidate profile created successfully.",
        "inserted_candidate_id": str(inserted_id),
    }


def test_create_candidate_rejects_missing_required_fields() -> None:
    response = client.post(
        "/api/v1/candidates",
        json={"email": "alex@example.com", "experience": 3},
    )

    assert response.status_code == 422
    error_fields = {error["loc"][-1] for error in response.json()["detail"]}
    assert {"candidate_name", "job_role"} <= error_fields


def test_create_candidate_rejects_invalid_email() -> None:
    response = client.post(
        "/api/v1/candidates",
        json={
            "candidate_name": "Alex Doe",
            "email": "not-an-email",
            "job_role": "Backend Engineer",
            "experience": 3,
        },
    )

    assert response.status_code == 422
    assert any(
        error["loc"] == ["body", "email"]
        for error in response.json()["detail"]
    )


def test_create_candidate_rejects_negative_experience() -> None:
    response = client.post(
        "/api/v1/candidates",
        json={
            "candidate_name": "Alex Doe",
            "email": "alex@example.com",
            "job_role": "Backend Engineer",
            "experience": -1,
        },
    )

    assert response.status_code == 422
    assert any(
        error["loc"] == ["body", "experience"]
        for error in response.json()["detail"]
    )


def test_list_candidates_returns_json(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(records=[
        {
            "_id": candidate_id,
            "candidate_name": "Alex Doe",
            "email": "alex@example.com",
            "job_role": "Backend Engineer",
            "experience": 3.5,
        }
    ])
    monkeypatch.setattr(main_module, "get_candidates_collection", lambda: candidates)

    response = client.get("/api/v1/candidates")

    assert response.status_code == 200
    assert response.json()[0]["_id"] == str(candidate_id)


def test_create_candidate_handles_insertion_error(monkeypatch) -> None:
    candidates = MockCandidates(insertion_error=PyMongoError("insert failed"))
    monkeypatch.setattr(main_module, "get_candidates_collection", lambda: candidates)

    response = client.post(
        "/api/v1/candidates",
        json={
            "candidate_name": "Alex Doe",
            "email": "alex@example.com",
            "job_role": "Backend Engineer",
            "experience": 3.5,
        },
    )

    assert response.status_code == 503
    assert response.json() == {"detail": "Could not save candidate information."}


def test_database_connection_failure_keeps_health_available(monkeypatch) -> None:
    monkeypatch.setattr(
        main_module,
        "connect_database",
        lambda: (_ for _ in ()).throw(
            ServerSelectionTimeoutError("database unavailable")
        ),
    )
    monkeypatch.setattr(main_module, "close_database", lambda: None)

    with TestClient(app) as unavailable_client:
        health_response = unavailable_client.get("/api/v1/health")
        candidate_response = unavailable_client.post(
            "/api/v1/candidates",
            json={
                "candidate_name": "Alex Doe",
                "email": "alex@example.com",
                "job_role": "Backend Engineer",
                "experience": 3.5,
            },
        )

    assert health_response.status_code == 200
    assert candidate_response.status_code == 503
    assert candidate_response.json() == {"detail": "Database is unavailable."}


class MockCandidates:
    def __init__(
        self,
        insert_result=None,
        insertion_error=None,
        records=None,
    ) -> None:
        self.insert_result = insert_result
        self.insertion_error = insertion_error
        self.records = records or []

    def insert_one(self, document):
        if self.insertion_error:
            raise self.insertion_error

        return SimpleNamespace(inserted_id=self.insert_result)

    def find(self):
        return iter(self.records)
