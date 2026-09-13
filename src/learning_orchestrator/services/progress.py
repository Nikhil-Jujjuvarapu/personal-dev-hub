from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from learning_orchestrator.domain.enums import EvidenceType, EventType, MasteryState
from learning_orchestrator.domain.models import Concept, EvidenceRecord, LearningGoal, Skill
from learning_orchestrator.repositories.base import ProgressRepository
from learning_orchestrator.scheduling import next_review_at


class ProgressService:
    def __init__(self, repository: ProgressRepository, evidence_strengths: dict[str, float]) -> None:
        self.repository = repository
        self.evidence_strengths = evidence_strengths

    def add_skill(self, name: str, description: str = "") -> Skill:
        if self.repository.get_skill_by_name(name):
            raise ValueError(f"Skill '{name}' already exists")
        skill = Skill(name=name, description=description)
        self.repository.add_skill(skill)
        self.repository.append_audit_event(EventType.LEARNING_STARTED, {"skill_id": str(skill.id)})
        return skill

    def add_concept(self, skill_ref: str, name: str, description: str = "") -> Concept:
        skill = self._skill(skill_ref)
        concept = Concept(skill_id=skill.id, name=name, description=description)
        self.repository.add_concept(concept)
        return concept

    def add_goal(self, title: str, description: str = "") -> LearningGoal:
        goal = LearningGoal(title=title, description=description)
        return self.repository.add_goal(goal)

    def record_evidence(
        self,
        skill_ref: str,
        evidence_type: EvidenceType,
        summary: str,
        *,
        concept_ref: str | None = None,
        strength: float | None = None,
        score: float | None = None,
        artifact_uri: str | None = None,
    ) -> EvidenceRecord:
        skill = self._skill(skill_ref)
        concept = self._concept(skill, concept_ref) if concept_ref else None
        evidence = EvidenceRecord(
            skill_id=skill.id,
            concept_id=concept.id if concept else None,
            evidence_type=evidence_type,
            summary=summary,
            strength=strength if strength is not None else self.evidence_strengths[evidence_type.value],
            score=score,
            artifact_uri=artifact_uri,
        )
        self.repository.add_evidence(evidence)
        if concept and evidence_type == EvidenceType.QUIZ_RESULT:
            self.repository.update_concept(
                concept.model_copy(
                    update={"next_review_at": next_review_at(score), "mastery_state": MasteryState.PRACTICING}
                )
            )
        event = EventType.QUIZ_COMPLETED if evidence_type == EvidenceType.QUIZ_RESULT else EventType.LEARNING_COMPLETED
        self.repository.append_audit_event(event, {"evidence_id": str(evidence.id), "skill_id": str(skill.id)})
        return evidence

    def dashboard(self) -> dict[str, Any]:
        skills = self.repository.list_skills()
        now = datetime.now(UTC)
        upcoming = []
        for skill in skills:
            for concept in self.repository.list_concepts(str(skill.id)):
                if concept.next_review_at and concept.next_review_at >= now:
                    upcoming.append({"skill": skill.name, "concept": concept.name, "at": concept.next_review_at})
        return {
            "skills": [skill.model_dump(mode="json") for skill in skills],
            "weak_skills": [skill.name for skill in skills if skill.confidence < 0.45],
            "stale_skills": [skill.name for skill in skills if skill.mastery_state == "STALE"],
            "upcoming_retrieval": sorted(upcoming, key=lambda item: item["at"]),
            "recent_recommendations": [
                item.model_dump(mode="json") for item in self.repository.list_recommendations()[:5]
            ],
        }

    def _skill(self, ref: str) -> Skill:
        skill = self.repository.get_skill(ref) or self.repository.get_skill_by_name(ref)
        if skill is None:
            raise LookupError(f"Unknown skill '{ref}'")
        return skill

    def _concept(self, skill: Skill, ref: str) -> Concept:
        concept = self.repository.get_concept(ref)
        if concept is None:
            concepts = self.repository.list_concepts(str(skill.id))
            concept = next((item for item in concepts if item.name == ref), None)
        if concept is None or concept.skill_id != skill.id:
            raise LookupError(f"Unknown concept '{ref}' for skill '{skill.name}'")
        return concept
