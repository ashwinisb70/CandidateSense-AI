from types import SimpleNamespace

from bson import ObjectId
from fastapi.testclient import TestClient
from pymongo.errors import PyMongoError

import app.main as main_module
from app.main import app
from app.skill_extraction import extract_technical_skills


client = TestClient(app)


class MockCandidates:
    def __init__(
        self,
        candidate=None,
        update_error=None,
        update_result=None,
    ) -> None:
        self.candidate = candidate
        self.update_error = update_error
        self.update_result = update_result or SimpleNamespace(matched_count=1)
        self.updated_filter = None
        self.updated_document = None

    def find_one(self, query):
        return self.candidate

    def update_one(self, query, update):
        if self.update_error:
            raise self.update_error
        self.updated_filter = query
        self.updated_document = update
        for key, value in update.get("$set", {}).items():
            self.candidate[key] = value
        return self.update_result


def test_extracts_python_fastapi_mongodb_and_sql() -> None:
    text = "Developed projects using Python, FastAPI, MongoDB, and SQL."

    assert extract_technical_skills(text) == [
        "Python",
        "SQL",
        "FastAPI",
        "MongoDB",
    ]


def test_matching_is_case_insensitive() -> None:
    assert extract_technical_skills("python FASTAPI mongodb sql") == [
        "Python",
        "SQL",
        "FastAPI",
        "MongoDB",
    ]


def test_aliases_normalize_to_canonical_names() -> None:
    text = "Worked with py, Fast API, Mongo, Postgres, and Machine-Learning."

    assert extract_technical_skills(text) == [
        "Python",
        "FastAPI",
        "MongoDB",
        "PostgreSQL",
        "Machine Learning",
    ]


def test_duplicate_skills_appear_only_once() -> None:
    text = "Python Python py FASTAPI FastAPI Fast API"

    assert extract_technical_skills(text) == ["Python", "FastAPI"]


def test_partial_word_matches_are_not_returned() -> None:
    text = "A JavaScript developer used JavaScripty and Javanese tools."

    assert extract_technical_skills(text) == ["JavaScript"]


def test_empty_input_returns_empty_list() -> None:
    assert extract_technical_skills("") == []


def test_text_without_catalog_skills_returns_empty_list() -> None:
    assert extract_technical_skills("Cooking and photography experience.") == []


def test_output_follows_deterministic_catalog_order() -> None:
    text = "Docker Linux Python Git PostgreSQL FastAPI"

    assert extract_technical_skills(text) == [
        "Python",
        "FastAPI",
        "PostgreSQL",
        "Git",
        "Docker",
        "Linux",
    ]


def test_extracts_multiple_skills_from_different_categories() -> None:
    text = (
        "Experience with Java, React, MySQL, Machine Learning, "
        "TensorFlow, and GitHub."
    )

    assert extract_technical_skills(text) == [
        "Java",
        "React",
        "MySQL",
        "Machine Learning",
        "TensorFlow",
        "GitHub",
    ]


def test_extract_skills_success(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidate = {
        "_id": candidate_id,
        "candidate_name": "Alex Doe",
        "resume_filename": "resume.pdf",
        "resume_text": "Python, FastAPI, MongoDB and SQL",
    }
    candidates = MockCandidates(candidate=candidate)
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/skills/extract"
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert body["candidate_id"] == str(candidate_id)
    assert body["extracted_skills"] == ["Python", "SQL", "FastAPI", "MongoDB"]
    assert body["skills_count"] == 4
    assert candidates.updated_filter == {"_id": candidate_id}
    assert candidate["candidate_name"] == "Alex Doe"
    assert candidate["resume_filename"] == "resume.pdf"
    assert candidate["resume_text"] == "Python, FastAPI, MongoDB and SQL"


def test_extract_skills_candidate_not_found(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(candidate=None)
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/skills/extract"
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Candidate not found."}


def test_extract_skills_resume_text_missing(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(candidate={"_id": candidate_id})
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/skills/extract"
    )

    assert response.status_code == 422
    assert response.json() == {
        "detail": "Resume text has not been uploaded."
    }


def test_extract_skills_resume_text_empty(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(
        candidate={"_id": candidate_id, "resume_text": "   "}
    )
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/skills/extract"
    )

    assert response.status_code == 422
    assert response.json() == {
        "detail": "Resume text has not been uploaded."
    }


def test_extract_skills_no_matches(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(
        candidate={
            "_id": candidate_id,
            "resume_text": "Cooking and photography experience.",
        }
    )
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/skills/extract"
    )

    assert response.status_code == 200
    assert response.json()["extracted_skills"] == []
    assert response.json()["skills_count"] == 0


def test_extract_skills_mongodb_update_failure(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(
        candidate={"_id": candidate_id, "resume_text": "Python"},
        update_error=PyMongoError("update failed"),
    )
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/skills/extract"
    )

    assert response.status_code == 503
    assert response.json() == {"detail": "Could not save extracted skills."}


def test_extract_skills_saves_skills_and_utc_timestamp(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidate = {
        "_id": candidate_id,
        "candidate_name": "Alex Doe",
        "resume_text": "Python and FastAPI",
    }
    candidates = MockCandidates(candidate=candidate)
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/skills/extract"
    )

    assert response.status_code == 200
    update = candidates.updated_document["$set"]
    assert update["extracted_skills"] == ["Python", "FastAPI"]
    assert update["skills_extracted_at"].tzinfo is not None
