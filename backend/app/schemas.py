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


class SkillMatchResponse(BaseModel):
    status: Literal["success"]
    candidate_id: str
    job_description_skills: list[str]
    resume_skills: list[str]
    matched_skills: list[str]
    missing_skills: list[str]
    additional_skills: list[str]
    match_percentage: float
    total_required_skills: int
    matched_skills_count: int
    missing_skills_count: int


class InterviewQuestionsRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    job_description: str = Field(min_length=1)
    number_of_questions: int = Field(default=10, ge=1, le=20)


class InterviewQuestion(BaseModel):
    question_id: str
    skill: str
    question: str
    difficulty: Literal["Beginner", "Intermediate", "Advanced"]


class InterviewQuestionsResponse(BaseModel):
    candidate_id: str
    candidate_name: str
    total_questions: int
    questions: list[InterviewQuestion]
    skills_covered: list[str]
