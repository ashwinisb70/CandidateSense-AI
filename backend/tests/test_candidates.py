from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_create_candidate_accepts_valid_profile() -> None:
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
        "status": "validated",
        "message": "Candidate profile validated. No data has been saved.",
        "candidate": {
            "candidate_name": "Alex Doe",
            "email": "alex@example.com",
            "job_role": "Backend Engineer",
            "experience": 3.5,
        },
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
