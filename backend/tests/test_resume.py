from types import SimpleNamespace

import pymupdf
from bson import ObjectId
from fastapi.testclient import TestClient
from pymongo.errors import PyMongoError

import app.main as main_module
from app.main import app


client = TestClient(app)


def create_pdf(text: str | None = None) -> bytes:
    document = pymupdf.open()
    page = document.new_page()
    if text:
        page.insert_text((72, 72), text)
    pdf_bytes = document.tobytes()
    document.close()
    return pdf_bytes


class MockCandidates:
    def __init__(
        self,
        candidate=None,
        update_result=None,
        update_error=None,
    ) -> None:
        self.candidate = candidate
        self.update_result = update_result or SimpleNamespace(matched_count=1)
        self.update_error = update_error
        self.updated_filter = None
        self.updated_document = None

    def find_one(self, query):
        return self.candidate

    def update_one(self, query, update):
        if self.update_error:
            raise self.update_error
        self.updated_filter = query
        self.updated_document = update
        return self.update_result


def test_successful_pdf_upload_and_text_extraction(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(candidate={"_id": candidate_id})
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/resume",
        files={
            "resume": (
                "resume.pdf",
                create_pdf("CandidateSense resume text"),
                "application/pdf",
            )
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert body["candidate_id"] == str(candidate_id)
    assert body["filename"] == "resume.pdf"
    assert body["extracted_text"] == "CandidateSense resume text"
    assert body["character_count"] == len("CandidateSense resume text")
    assert candidates.updated_filter == {"_id": candidate_id}
    resume_update = candidates.updated_document["$set"]
    assert resume_update["resume_filename"] == "resume.pdf"
    assert resume_update["resume_text"] == "CandidateSense resume text"
    assert resume_update["resume_character_count"] == len(
        "CandidateSense resume text"
    )
    assert resume_update["resume_uploaded_at"] is not None


def test_resume_upload_rejects_invalid_file_extension() -> None:
    candidate_id = ObjectId()

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/resume",
        files={"resume": ("resume.txt", b"%PDF-1.4", "application/pdf")},
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "Only PDF files are supported."}


def test_resume_upload_rejects_invalid_pdf_content() -> None:
    candidate_id = ObjectId()

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/resume",
        files={"resume": ("resume.pdf", b"not a PDF", "application/pdf")},
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "The uploaded file is not a valid PDF."}


def test_resume_upload_rejects_empty_file() -> None:
    candidate_id = ObjectId()

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/resume",
        files={"resume": ("resume.pdf", b"", "application/pdf")},
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "The uploaded PDF file is empty."}


def test_resume_upload_rejects_file_over_5_mb() -> None:
    candidate_id = ObjectId()
    oversized_pdf = b"%PDF-" + (b"0" * (5 * 1024 * 1024))

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/resume",
        files={"resume": ("resume.pdf", oversized_pdf, "application/pdf")},
    )

    assert response.status_code == 413
    assert response.json() == {
        "detail": "Resume PDF exceeds the 5 MB size limit."
    }


def test_resume_upload_candidate_not_found(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(candidate=None)
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/resume",
        files={
            "resume": (
                "resume.pdf",
                create_pdf("CandidateSense resume text"),
                "application/pdf",
            )
        },
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Candidate not found."}


def test_resume_upload_rejects_pdf_with_no_extractable_text(
    monkeypatch,
) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(candidate={"_id": candidate_id})
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/resume",
        files={"resume": ("resume.pdf", create_pdf(), "application/pdf")},
    )

    assert response.status_code == 422
    assert response.json() == {
        "detail": "The PDF contains no extractable text."
    }


def test_resume_upload_handles_mongodb_update_failure(monkeypatch) -> None:
    candidate_id = ObjectId()
    candidates = MockCandidates(
        candidate={"_id": candidate_id},
        update_error=PyMongoError("update failed"),
    )
    monkeypatch.setattr(
        main_module,
        "get_candidates_collection",
        lambda: candidates,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/resume",
        files={
            "resume": (
                "resume.pdf",
                create_pdf("CandidateSense resume text"),
                "application/pdf",
            )
        },
    )

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Could not save resume information."
    }


def test_resume_upload_handles_pdf_extraction_failure(monkeypatch) -> None:
    candidate_id = ObjectId()

    def raise_extraction_error(pdf_bytes):
        raise main_module.ResumeExtractionError(
            "Text could not be extracted from the PDF."
        )

    monkeypatch.setattr(
        main_module,
        "extract_pdf_text",
        raise_extraction_error,
    )

    response = client.post(
        f"/api/v1/candidates/{candidate_id}/resume",
        files={
            "resume": (
                "resume.pdf",
                create_pdf("CandidateSense resume text"),
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Text could not be extracted from the PDF."
    }
