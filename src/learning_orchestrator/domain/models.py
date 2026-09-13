from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from learning_orchestrator.domain.enums import EvidenceType, MasteryState, RecommendationStatus


def utc_now() -> datetime:
    return datetime.now(UTC)


class Skill(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    description: str = ""
    parent_skill_id: UUID | None = None
    mastery_state: MasteryState = MasteryState.UNKNOWN
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    retention_estimate: float = Field(default=0.0, ge=0.0, le=1.0)
    last_practiced_at: datetime | None = None
    last_assessed_at: datetime | None = None
    created_at: datetime = Field(default_factory=utc_now)


class Concept(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    skill_id: UUID
    name: str
    description: str = ""
    prerequisites: list[UUID] = Field(default_factory=list)
    mastery_state: MasteryState = MasteryState.UNKNOWN
    next_review_at: datetime | None = None
    recurring_mistakes: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=utc_now)


class LearningGoal(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    title: str
    description: str = ""
    target_date: datetime | None = None
    status: str = "ACTIVE"
    created_at: datetime = Field(default_factory=utc_now)


class EvidenceRecord(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    skill_id: UUID
    concept_id: UUID | None = None
    evidence_type: EvidenceType
    summary: str
    strength: float = Field(ge=0.0, le=1.0)
    score: float | None = Field(default=None, ge=0.0, le=1.0)
    artifact_uri: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    occurred_at: datetime = Field(default_factory=utc_now)


class Assessment(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    skill_id: UUID
    knowledge: float = Field(ge=0.0, le=1.0)
    application: float = Field(ge=0.0, le=1.0)
    retention: float = Field(ge=0.0, le=1.0)
    transfer: float = Field(ge=0.0, le=1.0)
    independence: float = Field(ge=0.0, le=1.0)
    mastery_state: MasteryState
    rationale: str
    created_at: datetime = Field(default_factory=utc_now)


class Project(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    goal: str
    status: str = "PLANNED"
    repository_url: str | None = None
    technologies: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=utc_now)


class Recommendation(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    skill_id: UUID | None = None
    action: str
    rationale: str
    evidence_ids: list[UUID] = Field(default_factory=list)
    status: RecommendationStatus = RecommendationStatus.PROPOSED
    created_at: datetime = Field(default_factory=utc_now)
