from typing import Any

from pydantic import BaseModel, Field


class CandidateEvaluation(BaseModel):
    candidate: str
    profile: dict[str, Any] = Field(default_factory=dict)
    skills: dict[str, Any] = Field(default_factory=dict)
    interview_questions: dict[str, Any] = Field(default_factory=dict)
    scoring: dict[str, Any] = Field(default_factory=dict)
    overall_score: int = 0
    recommendation: str = "Unknown"
    raw_output: str | None = None


class RankingResponse(BaseModel):
    job_description_preview: str
    candidates: list[CandidateEvaluation]
    ranking: list[dict[str, Any]]
