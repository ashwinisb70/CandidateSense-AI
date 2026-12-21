from bson import ObjectId
from fastapi.testclient import TestClient
from pymongo.errors import PyMongoError

import app.main as main_module
from app.main import app
from app.skill_matching import match_skills


client = TestClient(app)


class MockCandidates:
    def __init__(self, candidate=None, find_error=None) -> None:
        self.candidate = candidate
        self.find_error = find_error

    def find_one(self, query):
        if self.find_error:
            raise self.find_error
        return self.candidate


def test_service_correct_matched_missing_and_additional_skills() -> None:
    result = match_skills(
        ["Python", "FastAPI", "MongoDB", "JavaScript"],
        ["Python", "FastAPI", "MongoDB", "Docker"],
    )

    assert result["matched_skills"] == ["Python", "FastAPI", "MongoDB"]
    assert result["missing_skills"] == ["Docker"]
    assert result["additional_skills"] == ["JavaScript"]


def test_service_matching_is_case_insensitive() -> None:
    result = match_skills(
        ["python", "fast api", "mongo"],
        ["Python", "FastAPI", "MongoDB"],
    )

    assert result["matched_skills"] == ["Python", "FastAPI", "MongoDB"]
    assert result["match_percentage"] == 100.0


def test_service_duplicate_skills_are_removed() -> None:
    result = match_skills(
        ["Python", "python", "py", "FastAPI"],
        ["Python", "PY", "FastAPI", "FastAPI"],
    )

    assert result["resume_skills"] == ["Python", "FastAPI"]
    assert result["matched_skills"] == ["Python", "FastAPI"]
    assert result["total_required_skills"] == 2


def test_service_calculates_match_percentage() -> None:
    result = match_skills(
        ["Python", "FastAPI"],
        ["Python", "FastAPI", "MongoDB", "Docker"],
    )

    assert result["match_percentage"] == 50.0
    assert result["matched_skills_count"] == 2
    assert result["missing_skills_count"] == 2


def test_service_rounds_percentage_to_one_decimal() -> None:
    result = match_skills(
        ["Python", "FastAPI"],
        ["Python", "FastAPI", "MongoDB"],
    )

    assert result["match_percentage"] == 66.7


def test_service_empty_resume_skills() -> None:
    result = match_skills(
        [],
        ["Python", "Docker"],
    )

    assert result["resume_skills"] == []
    assert result["matched_skills"] == []
    assert result["missing_skills"] == ["Python", "Docker"]
    assert result["match_percentage"] == 0.0


def test_service_output_uses_deterministic_catalog_order() -> None:
    result = match_skills(
        ["Docker", "Python", "Git", "JavaScript"],
        ["Docker", "Python", "Git", "JavaScript"],
    )

    assert result["resume_skills"] == ["Python", "JavaScript", "Git", "Docker"]
    assert result["matched_skills"] == ["Python", "JavaScript", "Git", "Docker"]


def test_api_successful_matching(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(
        candidate={
            "_id": candidate_id,
            "extracted_skills": [
                "Python",
                "FastAPI",
                "MongoDB",
                "JavaScript",
            ],
        }
    )
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/match-job-description",
        json={
            "job_description": (
                "Python, FastAPI, MongoDB and Docker"
            )
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "status": "success",
        "candidate_id": str(candidate_id),
        "job_description_skills": [
            "Python",
            "FastAPI",
            "MongoDB",
            "Docker",
        ],
        "resume_skills": [
            "Python",
            "JavaScript",
            "FastAPI",
            "MongoDB",
        ],
        "matched_skills": ["Python", "FastAPI", "MongoDB"],
        "missing_skills": ["Docker"],
        "additional_skills": ["JavaScript"],
        "match_percentage": 75.0,
        "total_required_skills": 4,
        "matched_skills_count": 3,
        "missing_skills_count": 1,
    }


def test_api_candidate_not_found(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(candidate=None)
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/match-job-description",
        json={"job_description": "Python"},
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Candidate not found."}


def test_api_invalid_candidate_id() -> None:
    response = client.post(
        "/api/v1/candidates/not-an-object-id/match-job-description",
        json={"job_description": "Python"},
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid candidate ID."}


def test_api_missing_resume_skills_field(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(candidate={"_id": candidate_id})
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/match-job-description",
        json={"job_description": "Python"},
    )

    assert response.status_code == 422
    assert response.json() == {
        "detail": "Resume skills have not been extracted."
    }


def test_api_empty_resume_skills_list(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(
        candidate={"_id": candidate_id, "extracted_skills": []}
    )
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/match-job-description",
        json={"job_description": "Python and Docker"},
    )

    assert response.status_code == 200
    assert response.json()["resume_skills"] == []
    assert response.json()["matched_skills"] == []
    assert response.json()["missing_skills"] == ["Python", "Docker"]
    assert response.json()["match_percentage"] == 0.0


def test_api_empty_and_whitespace_job_description(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(
        candidate={"_id": candidate_id, "extracted_skills": ["Python"]}
    )
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    for job_description in ("", "   "):
        response = client.post(
            f"/api/v1/candidates/{candidate_id}/match-job-description",
            json={"job_description": job_description},
        )
        assert response.status_code == 422


def test_api_missing_job_description(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(
        candidate={"_id": candidate_id, "extracted_skills": ["Python"]}
    )
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/match-job-description",
        json={},
    )

    assert response.status_code == 422


def test_api_no_recognizable_job_description_skills(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(
        candidate={"_id": candidate_id, "extracted_skills": ["Python"]}
    )
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/match-job-description",
        json={"job_description": "Cooking and photography"},
    )

    assert response.status_code == 422
    assert response.json() == {
        "detail": "No recognizable technical skills found in job description."
    }


def test_api_database_lookup_failure(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(
        find_error=PyMongoError("database lookup failed")
    )
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/match-job-description",
        json={"job_description": "Python"},
    )

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Could not retrieve candidate information."
    }


def test_api_case_insensitive_and_duplicate_skills(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(
        candidate={
            "_id": candidate_id,
            "extracted_skills": ["python", "PY", "Fast API", "FastAPI"],
        }
    )
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/match-job-description",
        json={"job_description": "PYTHON, python, FastAPI, Fast API"},
    )

    assert response.status_code == 200
    assert response.json()["resume_skills"] == ["Python", "FastAPI"]
    assert response.json()["job_description_skills"] == [
        "Python",
        "FastAPI",
    ]
    assert response.json()["matched_skills"] == ["Python", "FastAPI"]
    assert response.json()["match_percentage"] == 100.0
