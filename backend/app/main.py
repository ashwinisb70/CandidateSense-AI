from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi import HTTPException, status
from pymongo.errors import PyMongoError

from app.database import (
    close_database,
    connect_database,
    get_candidates_collection,
)
from app.schemas import CandidateProfile, CandidateProfileResponse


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
