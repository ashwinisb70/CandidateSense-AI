from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)
ENDPOINT = "/api/v1/job-descriptions/extract-skills"


def test_successful_job_description_skill_extraction() -> None:
    response = client.post(
        ENDPOINT,
        json={
            "job_description": (
                "We are looking for a Python developer with experience "
                "in FastAPI, MongoDB, SQL, Machine Learning and Docker."
            )
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "status": "success",
        "extracted_skills": [
            "Python",
            "SQL",
            "FastAPI",
            "MongoDB",
            "Machine Learning",
            "Docker",
        ],
        "skills_count": 6,
    }


def test_job_description_matching_is_case_insensitive() -> None:
    response = client.post(
        ENDPOINT,
        json={"job_description": "python FASTAPI mongodb sql"},
    )

    assert response.status_code == 200
    assert response.json()["extracted_skills"] == [
        "Python",
        "SQL",
        "FastAPI",
        "MongoDB",
    ]


def test_job_description_aliases_normalize_to_canonical_names() -> None:
    response = client.post(
        ENDPOINT,
        json={
            "job_description": (
                "Required skills include py, Fast API, Mongo, "
                "Postgres and Machine-Learning."
            )
        },
    )

    assert response.status_code == 200
    assert response.json()["extracted_skills"] == [
        "Python",
        "FastAPI",
        "MongoDB",
        "PostgreSQL",
        "Machine Learning",
    ]


def test_duplicate_job_description_skills_appear_only_once() -> None:
    response = client.post(
        ENDPOINT,
        json={
            "job_description": (
                "Python, Python, py, FastAPI, Fast API and FastAPI."
            )
        },
    )

    assert response.status_code == 200
    assert response.json()["extracted_skills"] == ["Python", "FastAPI"]
    assert response.json()["skills_count"] == 2


def test_job_description_skills_follow_catalog_order() -> None:
    response = client.post(
        ENDPOINT,
        json={
            "job_description": (
                "Docker Linux Python Git PostgreSQL FastAPI"
            )
        },
    )

    assert response.status_code == 200
    assert response.json()["extracted_skills"] == [
        "Python",
        "FastAPI",
        "PostgreSQL",
        "Git",
        "Docker",
        "Linux",
    ]


def test_job_description_without_catalog_skills_returns_empty_list() -> None:
    response = client.post(
        ENDPOINT,
        json={"job_description": "Cooking and photography experience."},
    )

    assert response.status_code == 200
    assert response.json() == {
        "status": "success",
        "extracted_skills": [],
        "skills_count": 0,
    }


def test_missing_job_description_returns_422() -> None:
    response = client.post(ENDPOINT, json={})

    assert response.status_code == 422


def test_empty_job_description_returns_422() -> None:
    response = client.post(
        ENDPOINT,
        json={"job_description": ""},
    )

    assert response.status_code == 422


def test_whitespace_only_job_description_returns_422() -> None:
    response = client.post(
        ENDPOINT,
        json={"job_description": "   "},
    )

    assert response.status_code == 422


def test_incorrect_job_description_type_returns_422() -> None:
    response = client.post(
        ENDPOINT,
        json={"job_description": 123},
    )

    assert response.status_code == 422


def test_invalid_json_returns_422() -> None:
    response = client.post(
        ENDPOINT,
        content="{",
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422
