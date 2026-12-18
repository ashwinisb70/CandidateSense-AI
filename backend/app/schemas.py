from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class CandidateProfile(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    candidate_name: str = Field(min_length=1)
    email: EmailStr
    job_role: str = Field(min_length=1)
    experience: float = Field(ge=0)


class CandidateProfileResponse(BaseModel):
    status: Literal["validated"]
    message: str
    candidate: CandidateProfile
