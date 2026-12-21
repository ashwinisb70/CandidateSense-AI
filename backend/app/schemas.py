from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class CandidateProfile(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    candidate_name: str = Field(min_length=1)
    email: EmailStr
    job_role: str = Field(min_length=1)
    experience: float = Field(ge=0)


class CandidateProfileResponse(BaseModel):
    status: Literal["created"]
    message: str
    inserted_candidate_id: str


class ResumeUploadResponse(BaseModel):
    status: Literal["success"]
    message: str
    candidate_id: str
    filename: str
    extracted_text: str
    character_count: int


class ExtractSkillsResponse(BaseModel):
    status: Literal["success"]
    candidate_id: str
    extracted_skills: list[str]
    skills_count: int


class JobDescriptionRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    job_description: str = Field(min_length=1)


class JobDescriptionSkillsResponse(BaseModel):
    status: Literal["success"]
    extracted_skills: list[str]
    skills_count: int
