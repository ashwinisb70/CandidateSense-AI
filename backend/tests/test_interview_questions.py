from bson import ObjectId
from fastapi.testclient import TestClient
from pymongo.errors import PyMongoError

import app.main as main_module
from app.main import app
from app.interview_questions import (
    QUESTION_TEMPLATES,
    generate_interview_questions,
)
from app.skill_extraction import TECHNICAL_SKILLS


client = TestClient(app)


class MockCandidates:
    def __init__(self, candidate=None, find_error=None) -> None:
        self.candidate = candidate
        self.find_error = find_error

    def find_one(self, query):
        if self.find_error:
            raise self.find_error
        return self.candidate


def set_candidates(monkeypatch, candidates) -> None:
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )


def test_generate_interview_questions_success(monkeypatch) -> None:
    candidate_id = ObjectId()
    set_candidates(
        monkeypatch,
        MockCandidates({
            "_id": candidate_id,
            "candidate_name": "Alex Doe",
            "extracted_skills": ["Python", "FastAPI", "MongoDB"],
        }),
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/interview-questions",
        json={
            "job_description": "Python FastAPI Docker",
            "number_of_questions": 6,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["candidate_id"] == str(candidate_id)
    assert body["candidate_name"] == "Alex Doe"
    assert body["total_questions"] == 6
    assert len(body["questions"]) == 6
    assert body["skills_covered"]


def test_candidate_not_found(monkeypatch) -> None:
    candidate_id = ObjectId()
    set_candidates(monkeypatch, MockCandidates(candidate=None))
    response = client.post(
        f"/api/v1/candidates/{candidate_id}/interview-questions",
        json={"job_description": "Python"},
    )
    assert response.status_code == 404
    assert response.json() == {"detail": "Candidate not found."}


def test_resume_skills_missing(monkeypatch) -> None:
    candidate_id = ObjectId()
    set_candidates(
        monkeypatch,
        MockCandidates({"_id": candidate_id, "candidate_name": "Alex"}),
    )
    response = client.post(
        f"/api/v1/candidates/{candidate_id}/interview-questions",
        json={"job_description": "Python"},
    )
    assert response.status_code == 422
    assert response.json() == {"detail": "Resume skills have not been extracted."}


def test_resume_skills_empty(monkeypatch) -> None:
    candidate_id = ObjectId()
    set_candidates(
        monkeypatch,
        MockCandidates({
            "_id": candidate_id,
            "candidate_name": "Alex",
            "extracted_skills": [],
        }),
    )
    response = client.post(
        f"/api/v1/candidates/{candidate_id}/interview-questions",
        json={"job_description": "Python"},
    )
    assert response.status_code == 422
    assert response.json() == {"detail": "Resume skills have not been extracted."}


def test_empty_job_description(monkeypatch) -> None:
    candidate_id = ObjectId()
    set_candidates(
        monkeypatch,
        MockCandidates({
            "_id": candidate_id,
            "extracted_skills": ["Python"],
        }),
    )
    response = client.post(
        f"/api/v1/candidates/{candidate_id}/interview-questions",
        json={"job_description": "   ", "number_of_questions": 5},
    )
    assert response.status_code == 422


def test_invalid_candidate_id(monkeypatch) -> None:
    response = client.post(
        "/api/v1/candidates/not-an-id/interview-questions",
        json={"job_description": "Python"},
    )
    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid candidate ID."}


def test_invalid_question_counts(monkeypatch) -> None:
    candidate_id = ObjectId()
    for count in (0, 21):
        response = client.post(
            f"/api/v1/candidates/{candidate_id}/interview-questions",
            json={"job_description": "Python", "number_of_questions": count},
        )
        assert response.status_code == 422


def test_response_schema(monkeypatch) -> None:
    candidate_id = ObjectId()
    set_candidates(
        monkeypatch,
        MockCandidates({
            "_id": candidate_id,
            "candidate_name": "Alex",
            "extracted_skills": ["Python"],
        }),
    )
    response = client.post(
        f"/api/v1/candidates/{candidate_id}/interview-questions",
        json={"job_description": "Python", "number_of_questions": 3},
    )
    body = response.json()
    assert set(body) == {
        "candidate_id",
        "candidate_name",
        "total_questions",
        "questions",
        "skills_covered",
    }
    assert set(body["questions"][0]) == {
        "question_id",
        "skill",
        "question",
        "difficulty",
    }
    assert body["questions"][0]["difficulty"] in {
        "Beginner",
        "Intermediate",
        "Advanced",
    }


def test_unique_questions(monkeypatch) -> None:
    candidate_id = ObjectId()
    set_candidates(
        monkeypatch,
        MockCandidates({
            "_id": candidate_id,
            "candidate_name": "Alex",
            "extracted_skills": ["Python"],
        }),
    )
    response = client.post(
        f"/api/v1/candidates/{candidate_id}/interview-questions",
        json={"job_description": "Python", "number_of_questions": 20},
    )
    questions = response.json()["questions"]
    assert len({item["question"] for item in questions}) == 20


def test_required_skills_are_prioritized(monkeypatch) -> None:
    candidate_id = ObjectId()
    set_candidates(
        monkeypatch,
        MockCandidates({
            "_id": candidate_id,
            "candidate_name": "Alex",
            "extracted_skills": ["React", "Python"],
        }),
    )
    response = client.post(
        f"/api/v1/candidates/{candidate_id}/interview-questions",
        json={"job_description": "Python Docker", "number_of_questions": 5},
    )
    questions = response.json()["questions"]
    assert questions[0]["skill"] == "Python"
    assert {"Python", "Docker"} <= {item["skill"] for item in questions}


def test_additional_resume_skill_waits_for_required_initial_coverage() -> None:
    questions, _ = generate_interview_questions(
        ["React", "Python", "Docker"],
        ["Python", "Docker"],
        5,
    )

    assert [item["skill"] for item in questions[:2]] == ["Python", "Docker"]
    assert questions[2]["skill"] == "React"


def test_every_catalog_skill_generates_finite_unique_valid_questions() -> None:
    canonical_skills = [canonical for canonical, _aliases in TECHNICAL_SKILLS]

    assert set(QUESTION_TEMPLATES) == set(canonical_skills)

    for skill in canonical_skills:
        questions, skills_covered = generate_interview_questions(
            [skill],
            [skill],
            20,
        )
        assert len(questions) == 20
        assert len({item["question"] for item in questions}) == 20
        assert all(
            item["difficulty"] in {"Beginner", "Intermediate", "Advanced"}
            for item in questions
        )
        assert skills_covered == [skill]


def test_database_error(monkeypatch) -> None:
    candidate_id = ObjectId()
    set_candidates(
        monkeypatch,
        MockCandidates(find_error=PyMongoError("database lookup failed")),
    )
    response = client.post(
        f"/api/v1/candidates/{candidate_id}/interview-questions",
        json={"job_description": "Python"},
    )
    assert response.status_code == 503
    assert response.json() == {
        "detail": "Could not retrieve candidate information."
    }


def test_database_unavailable(monkeypatch) -> None:
    monkeypatch.setattr(main_module, "get_candidates_collection", lambda: None)
    candidate_id = ObjectId()
    response = client.post(
        f"/api/v1/candidates/{candidate_id}/interview-questions",
        json={"job_description": "Python"},
    )
    assert response.status_code == 503
    assert response.json() == {"detail": "Database is unavailable."}
