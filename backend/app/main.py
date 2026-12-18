from fastapi import FastAPI

from app.schemas import CandidateProfile, CandidateProfileResponse

app = FastAPI(
    title="CandidateSense AI API",
    version="0.1.0",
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
    return CandidateProfileResponse(
        status="validated",
        message="Candidate profile validated. No data has been saved.",
        candidate=candidate,
    )
