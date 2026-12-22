from datetime import datetime, timezone
from contextlib import asynccontextmanager
from pathlib import Path

import pymupdf
from bson import ObjectId
from bson.errors import InvalidId
from fastapi import FastAPI, File, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from pymongo.errors import PyMongoError

from app.database import (
    close_database,
    connect_database,
    get_candidates_collection,
)
from app.schemas import (
    CandidateProfile,
    CandidateProfileResponse,
    ExtractSkillsResponse,
    InterviewQuestionsRequest,
    InterviewQuestionsResponse,
    JobDescriptionRequest,
    JobDescriptionSkillsResponse,
    ResumeUploadResponse,
    SkillMatchResponse,
)
from app.interview_questions import generate_interview_questions
from app.skill_extraction import extract_technical_skills
from app.skill_matching import match_skills


MAX_RESUME_SIZE_BYTES = 5 * 1024 * 1024


class ResumeExtractionError(Exception):
    pass


def extract_pdf_text(pdf_bytes: bytes) -> str:
    try:
        document = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    except Exception as exc:
        raise ResumeExtractionError("The uploaded PDF could not be parsed.") from exc

    try:
        return "\n".join(page.get_text() for page in document).strip()
    except Exception as exc:
        raise ResumeExtractionError("Text could not be extracted from the PDF.") from exc
    finally:
        document.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        connect_database()
        app.state.database_available = True
    except (RuntimeError, PyMongoError):
        close_database()
        app.state.database_available = False

    yield

    close_database()


app = FastAPI(
    title="CandidateSense AI API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", include_in_schema=False)
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/health")
def api_v1_health_check() -> dict[str, str]:
    return {
        "status": "ok",
        "project_name": "CandidateSense AI",
        "message": "CandidateSense AI API is healthy.",
    }


@app.post("/api/v1/candidates", response_model=CandidateProfileResponse)
def validate_candidate_profile(
    candidate: CandidateProfile,
) -> CandidateProfileResponse:
    candidates = get_candidates_collection()
    if candidates is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable.",
        )

    candidate_data = candidate.model_dump(mode="json")
    try:
        insert_result = candidates.insert_one(candidate_data)
    except PyMongoError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not save candidate information.",
        ) from exc

    return CandidateProfileResponse(
        status="created",
        message="Candidate profile created successfully.",
        inserted_candidate_id=str(insert_result.inserted_id),
    )


@app.get("/api/v1/candidates")
def list_candidates() -> list[dict]:
    candidates = get_candidates_collection()
    if candidates is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable.",
        )

    try:
        records = list(candidates.find())
    except PyMongoError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not retrieve candidate information.",
        ) from exc

    for record in records:
        record["_id"] = str(record["_id"])
    return records


@app.post(
    "/api/v1/candidates/{candidate_id}/resume",
    response_model=ResumeUploadResponse,
)
async def upload_candidate_resume(
    candidate_id: str,
    resume: UploadFile = File(...),
) -> ResumeUploadResponse:
    filename = resume.filename or ""
    if not Path(filename).suffix.lower() == ".pdf":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are supported.",
        )

    try:
        pdf_bytes = await resume.read(MAX_RESUME_SIZE_BYTES + 1)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded resume could not be read.",
        ) from exc
    finally:
        await resume.close()

    if not pdf_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded PDF file is empty.",
        )
    if len(pdf_bytes) > MAX_RESUME_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Resume PDF exceeds the 5 MB size limit.",
        )
    if b"%PDF-" not in pdf_bytes[:1024]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file is not a valid PDF.",
        )

    try:
        extracted_text = extract_pdf_text(pdf_bytes)
    except ResumeExtractionError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    if not extracted_text:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="The PDF contains no extractable text.",
        )

    try:
        object_id = ObjectId(candidate_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid candidate ID.",
        )

    candidates = get_candidates_collection()
    if candidates is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable.",
        )

    try:
        candidate = candidates.find_one({"_id": object_id})
    except PyMongoError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not retrieve candidate information.",
        ) from exc

    if candidate is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found.",
        )

    resume_data = {
        "resume_filename": filename,
        "resume_text": extracted_text,
        "resume_character_count": len(extracted_text),
        "resume_uploaded_at": datetime.now(timezone.utc),
    }
    try:
        update_result = candidates.update_one(
            {"_id": object_id},
            {"$set": resume_data},
        )
    except PyMongoError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not save resume information.",
        ) from exc

    if getattr(update_result, "matched_count", 1) == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found.",
        )

    return ResumeUploadResponse(
        status="success",
        message="Resume uploaded and processed successfully.",
        candidate_id=candidate_id,
        filename=filename,
        extracted_text=extracted_text,
        character_count=len(extracted_text),
    )


@app.post(
    "/api/v1/candidates/{candidate_id}/skills/extract",
    response_model=ExtractSkillsResponse,
)
def extract_candidate_skills(
    candidate_id: str,
) -> ExtractSkillsResponse:
    try:
        object_id = ObjectId(candidate_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid candidate ID.",
        )

    candidates = get_candidates_collection()
    if candidates is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable.",
        )

    try:
        candidate = candidates.find_one({"_id": object_id})
    except PyMongoError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not retrieve candidate information.",
        ) from exc

    if candidate is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found.",
        )

    resume_text = candidate.get("resume_text")
    if not isinstance(resume_text, str) or not resume_text.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Resume text has not been uploaded.",
        )

    extracted_skills = extract_technical_skills(resume_text)
    skills_update = {
        "extracted_skills": extracted_skills,
        "skills_extracted_at": datetime.now(timezone.utc),
    }
    try:
        update_result = candidates.update_one(
            {"_id": object_id},
            {"$set": skills_update},
        )
    except PyMongoError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not save extracted skills.",
        ) from exc

    if getattr(update_result, "matched_count", 1) == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found.",
        )

    return ExtractSkillsResponse(
        status="success",
        candidate_id=candidate_id,
        extracted_skills=extracted_skills,
        skills_count=len(extracted_skills),
    )


@app.post(
    "/api/v1/job-descriptions/extract-skills",
    response_model=JobDescriptionSkillsResponse,
)
def extract_job_description_skills(
    job_description_request: JobDescriptionRequest,
) -> JobDescriptionSkillsResponse:
    extracted_skills = extract_technical_skills(
        job_description_request.job_description
    )
    return JobDescriptionSkillsResponse(
        status="success",
        extracted_skills=extracted_skills,
        skills_count=len(extracted_skills),
    )


@app.post(
    "/api/v1/candidates/{candidate_id}/match-job-description",
    response_model=SkillMatchResponse,
)
def match_candidate_job_description(
    candidate_id: str,
    job_description_request: JobDescriptionRequest,
) -> SkillMatchResponse:
    try:
        object_id = ObjectId(candidate_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid candidate ID.",
        )

    candidates = get_candidates_collection()
    if candidates is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable.",
        )

    try:
        candidate = candidates.find_one({"_id": object_id})
    except PyMongoError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not retrieve candidate information.",
        ) from exc

    if candidate is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found.",
        )

    if "extracted_skills" not in candidate:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Resume skills have not been extracted.",
        )

    resume_skills = candidate.get("extracted_skills")
    if not isinstance(resume_skills, list):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Resume skills have not been extracted.",
        )

    job_description_skills = extract_technical_skills(
        job_description_request.job_description
    )
    if not job_description_skills:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No recognizable technical skills found in job description.",
        )

    matching = match_skills(resume_skills, job_description_skills)
    return SkillMatchResponse(
        status="success",
        candidate_id=candidate_id,
        job_description_skills=job_description_skills,
        resume_skills=matching["resume_skills"],
        matched_skills=matching["matched_skills"],
        missing_skills=matching["missing_skills"],
        additional_skills=matching["additional_skills"],
        match_percentage=matching["match_percentage"],
        total_required_skills=matching["total_required_skills"],
        matched_skills_count=matching["matched_skills_count"],
        missing_skills_count=matching["missing_skills_count"],
    )


@app.post(
    "/api/v1/candidates/{candidate_id}/interview-questions",
    response_model=InterviewQuestionsResponse,
)
def generate_candidate_interview_questions(
    candidate_id: str,
    interview_request: InterviewQuestionsRequest,
) -> InterviewQuestionsResponse:
    try:
        object_id = ObjectId(candidate_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid candidate ID.",
        )

    candidates = get_candidates_collection()
    if candidates is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable.",
        )

    try:
        candidate = candidates.find_one({"_id": object_id})
    except PyMongoError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not retrieve candidate information.",
        ) from exc

    if candidate is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found.",
        )

    resume_skills = candidate.get("extracted_skills")
    if not isinstance(resume_skills, list) or not resume_skills:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Resume skills have not been extracted.",
        )

    job_description_skills = extract_technical_skills(
        interview_request.job_description
    )
    if not job_description_skills:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No recognizable technical skills found in job description.",
        )

    questions, skills_covered = generate_interview_questions(
        resume_skills,
        job_description_skills,
        interview_request.number_of_questions,
    )
    candidate_name = candidate.get("candidate_name")
    if not isinstance(candidate_name, str):
        candidate_name = ""

    return InterviewQuestionsResponse(
        candidate_id=candidate_id,
        candidate_name=candidate_name,
        total_questions=len(questions),
        questions=questions,
        skills_covered=skills_covered,
    )
