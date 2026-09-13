from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from uuid import UUID

from sqlalchemy import DateTime, String, Text, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from learning_orchestrator.domain.models import (
    Assessment,
    Concept,
    EvidenceRecord,
    LearningGoal,
    Recommendation,
    Skill,
)


class Base(DeclarativeBase):
    pass


class EntityRow(Base):
    __tablename__ = "entities"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    entity_type: Mapped[str] = mapped_column(String(40), index=True)
    parent_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    name: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    payload: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)


class AuditRow(Base):
    __tablename__ = "audit_events"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    event_type: Mapped[str] = mapped_column(String(80), index=True)
    payload: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)


class SQLiteProgressRepository:
    """Local repository using JSON payloads behind stable domain interfaces.

    The entity envelope keeps the initial schema small while preserving a clean
    migration path to relational tables or PostgreSQL later.
    """

    def __init__(self, database_url: str = "sqlite:///data/progress.db") -> None:
        if database_url.startswith("sqlite:///"):
            Path(database_url.removeprefix("sqlite:///")) .parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(database_url, future=True)
        Base.metadata.create_all(self.engine)

    @staticmethod
    def _payload(model: object) -> str:
        return json.dumps(model.model_dump(mode="json"), sort_keys=True)

    @staticmethod
    def _load(row: EntityRow, model_type: type):
        return model_type.model_validate_json(row.payload)

    def _add(self, model: object, entity_type: str, parent_id: UUID | None = None, name: str | None = None):
        timestamp = getattr(model, "created_at", None) or getattr(model, "occurred_at")
        with Session(self.engine) as session:
            session.add(
                EntityRow(
                    id=str(model.id),
                    entity_type=entity_type,
                    parent_id=str(parent_id) if parent_id else None,
                    name=name,
                    payload=self._payload(model),
                    created_at=timestamp,
                )
            )
            session.commit()
        return model

    def add_skill(self, skill: Skill) -> Skill:
        return self._add(skill, "skill", skill.parent_skill_id, skill.name)

    def _update(self, model: object, entity_type: str, parent_id: UUID | None = None, name: str | None = None):
        with Session(self.engine) as session:
            row = session.get(EntityRow, str(model.id))
            if row is None or row.entity_type != entity_type:
                raise KeyError(f"Unknown {entity_type} '{model.id}'")
            row.parent_id = str(parent_id) if parent_id else None
            row.name = name
            row.payload = self._payload(model)
            session.commit()
        return model

    def update_skill(self, skill: Skill) -> Skill:
        return self._update(skill, "skill", skill.parent_skill_id, skill.name)

    def get_skill(self, skill_id: str) -> Skill | None:
        with Session(self.engine) as session:
            row = session.get(EntityRow, skill_id)
            return self._load(row, Skill) if row and row.entity_type == "skill" else None

    def get_skill_by_name(self, name: str) -> Skill | None:
        with Session(self.engine) as session:
            row = session.scalar(
                select(EntityRow).where(EntityRow.entity_type == "skill", EntityRow.name == name)
            )
            return self._load(row, Skill) if row else None

    def list_skills(self) -> list[Skill]:
        with Session(self.engine) as session:
            rows = session.scalars(select(EntityRow).where(EntityRow.entity_type == "skill")).all()
            return [self._load(row, Skill) for row in rows]

    def add_concept(self, concept: Concept) -> Concept:
        return self._add(concept, "concept", concept.skill_id, concept.name)

    def get_concept(self, concept_id: str) -> Concept | None:
        with Session(self.engine) as session:
            row = session.get(EntityRow, concept_id)
            return self._load(row, Concept) if row and row.entity_type == "concept" else None

    def update_concept(self, concept: Concept) -> Concept:
        return self._update(concept, "concept", concept.skill_id, concept.name)

    def list_concepts(self, skill_id: str) -> list[Concept]:
        with Session(self.engine) as session:
            rows = session.scalars(
                select(EntityRow).where(
                    EntityRow.entity_type == "concept", EntityRow.parent_id == skill_id
                )
            ).all()
            return [self._load(row, Concept) for row in rows]

    def add_goal(self, goal: LearningGoal) -> LearningGoal:
        return self._add(goal, "goal", name=goal.title)

    def add_evidence(self, evidence: EvidenceRecord) -> EvidenceRecord:
        return self._add(evidence, "evidence", evidence.skill_id, evidence.evidence_type)

    def list_evidence(self, skill_id: str | None = None) -> list[EvidenceRecord]:
        with Session(self.engine) as session:
            query = select(EntityRow).where(EntityRow.entity_type == "evidence")
            if skill_id:
                query = query.where(EntityRow.parent_id == skill_id)
            rows = session.scalars(query.order_by(EntityRow.created_at.desc())).all()
            return [self._load(row, EvidenceRecord) for row in rows]

    def add_assessment(self, assessment: Assessment) -> Assessment:
        return self._add(assessment, "assessment", assessment.skill_id)

    def latest_assessment(self, skill_id: str) -> Assessment | None:
        with Session(self.engine) as session:
            row = session.scalar(
                select(EntityRow)
                .where(EntityRow.entity_type == "assessment", EntityRow.parent_id == skill_id)
                .order_by(EntityRow.created_at.desc())
            )
            return self._load(row, Assessment) if row else None

    def add_recommendation(self, recommendation: Recommendation) -> Recommendation:
        return self._add(recommendation, "recommendation", recommendation.skill_id)

    def list_recommendations(self) -> list[Recommendation]:
        with Session(self.engine) as session:
            rows = session.scalars(
                select(EntityRow)
                .where(EntityRow.entity_type == "recommendation")
                .order_by(EntityRow.created_at.desc())
            ).all()
            return [self._load(row, Recommendation) for row in rows]

    def append_audit_event(self, event_type: str, payload: dict) -> None:
        from learning_orchestrator.domain.models import utc_now

        with Session(self.engine) as session:
            session.add(AuditRow(event_type=event_type, payload=json.dumps(payload, default=str), created_at=utc_now()))
            session.commit()
