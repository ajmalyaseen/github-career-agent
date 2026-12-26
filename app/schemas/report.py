"""Pydantic models for career analysis reports."""

from pydantic import BaseModel, Field


class CareerReport(BaseModel):
    github_username: str
    target_role: str
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    score: int = Field(ge=0, le=100)
