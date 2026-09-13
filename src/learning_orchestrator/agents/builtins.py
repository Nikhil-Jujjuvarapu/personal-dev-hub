from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from learning_orchestrator.agents.base import AgentContext, AgentResult
from learning_orchestrator.domain.enums import EventType, EvidenceType, MasteryState
from learning_orchestrator.domain.models import Recommendation
from learning_orchestrator.evaluation import assess_skill


def _skill_from_context(context: AgentContext):
    value = context.payload.get("skill_id") or context.payload.get("skill")
    if not value:
        raise ValueError("Workflow requires 'skill_id' or 'skill'")
    skill = context.repository.get_skill(str(value))
    if skill is None:
        skill = context.repository.get_skill_by_name(str(value))
    if skill is None:
        raise LookupError(f"Unknown skill '{value}'")
    return skill


class RoadmapAgent:
    """Recommends a progression without silently changing the user's roadmap."""

    def execute(self, context: AgentContext) -> AgentResult:
        skills = context.repository.list_skills()
        candidates = [
            skill
            for skill in skills
            if skill.mastery_state in {MasteryState.UNKNOWN, MasteryState.EXPOSED, MasteryState.STALE}
        ]
        candidates.sort(key=lambda skill: (skill.mastery_state == MasteryState.STALE, skill.confidence))
        if not candidates:
            return AgentResult(output={"roadmap_change": None}, decisions=["No roadmap change proposed."])
        skill = candidates[0]
        recommendation = Recommendation(
            skill_id=skill.id,
            action=f"Prioritize {skill.name} for a focused practice cycle.",
            rationale=(
                f"Current evidence places {skill.name} in {skill.mastery_state}; "
                "this is a recommendation only and requires user acceptance before any roadmap change."
            ),
        )
        context.repository.add_recommendation(recommendation)
        return AgentResult(
            output={"roadmap_change": recommendation.model_dump(mode="json")},
            decisions=[recommendation.rationale],
        )


class LearningAgent:
    """Chooses a learning mode from evidence rather than from resource availability."""

    def execute(self, context: AgentContext) -> AgentResult:
        skill = _skill_from_context(context)
        evidence = context.repository.list_evidence(str(skill.id))
        assessment = context.repository.latest_assessment(str(skill.id))
        if assessment is None or assessment.knowledge < 0.45:
            action = f"Study one focused concept in {skill.name}, then explain it from memory."
            reason = "There is insufficient knowledge evidence; exposure alone will not count as progress."
        elif assessment.application < 0.55:
            action = f"Build a small implementation exercise for {skill.name}."
            reason = "Knowledge exists, but application evidence is weak."
        elif assessment.transfer < 0.5:
            action = f"Solve an unfamiliar transfer problem in {skill.name} without a template."
            reason = "The next bottleneck is transfer, not more content consumption."
        else:
            action = f"Increase difficulty: design and critique a production-oriented {skill.name} artifact."
            reason = "The evidence supports moving beyond basic practice."
        recommendation = Recommendation(
            skill_id=skill.id,
            action=action,
            rationale=f"{reason} Evidence items considered: {len(evidence)}.",
            evidence_ids=[item.id for item in evidence[:5]],
        )
        context.repository.add_recommendation(recommendation)
        return AgentResult(
            output={"recommendation": recommendation.model_dump(mode="json")},
            decisions=[recommendation.rationale],
        )


class RetrievalPracticeAgent:
    """Generates attempt-first prompts. Answers are deliberately not included."""

    def execute(self, context: AgentContext) -> AgentResult:
        skill = _skill_from_context(context)
        concepts = context.repository.list_concepts(str(skill.id))
        requested_name = context.payload.get("concept")
        selected = [concept for concept in concepts if concept.name == requested_name] if requested_name else concepts[:3]
        if not selected:
            selected = concepts[:1]
        questions = [
            {
                "concept_id": str(concept.id),
                "prompt": (
                    f"Without notes, explain '{concept.name}' in {skill.name}. "
                    "Give a concrete example, one limitation, and when you would use it."
                ),
            }
            for concept in selected
        ]
        if not questions:
            questions = [
                {
                    "concept_id": None,
                    "prompt": (
                        f"Without notes, explain the most important principles of {skill.name}, "
                        "then name one thing you cannot yet implement independently."
                    ),
                }
            ]
        return AgentResult(
            output={"quiz": questions, "answers_revealed": False},
            decisions=["Generated attempt-first retrieval prompts; no answer key was returned."],
        )


class SkillAssessmentAgent:
    def execute(self, context: AgentContext) -> AgentResult:
        requested = context.payload.get("skill_id") or context.payload.get("skill")
        skills = [_skill_from_context(context)] if requested else context.repository.list_skills()
        assessments = []
        events = []
        for skill in skills:
            evidence = context.repository.list_evidence(str(skill.id))
            assessment = assess_skill(skill, evidence)
            context.repository.add_assessment(assessment)
            confidence = round(
                sum(
                    [
                        assessment.knowledge,
                        assessment.application,
                        assessment.retention,
                        assessment.transfer,
                        assessment.independence,
                    ]
                )
                / 5,
                3,
            )
            updated = skill.model_copy(
                update={
                    "mastery_state": assessment.mastery_state,
                    "confidence": confidence,
                    "retention_estimate": assessment.retention,
                    "last_assessed_at": datetime.now(UTC),
                }
            )
            context.repository.update_skill(updated)
            assessments.append(assessment.model_dump(mode="json"))
            events.append((EventType.SKILL_ASSESSED, {"skill_id": str(skill.id), "state": assessment.mastery_state}))
        return AgentResult(
            output={"assessments": assessments},
            events=events,
            decisions=["Updated skills from multi-dimensional evidence, not activity volume."],
        )


class WeeklyReviewAgent:
    def execute(self, context: AgentContext) -> AgentResult:
        skills = context.repository.list_skills()
        evidence = context.repository.list_evidence()
        recommendations = context.repository.list_recommendations()
        demonstrated = [item for item in evidence if item.evidence_type in {EvidenceType.CODE, EvidenceType.PROJECT, EvidenceType.DESIGN, EvidenceType.DEBUGGING, EvidenceType.TRANSFER_PROBLEM}]
        consumption = [item for item in evidence if item.evidence_type in {EvidenceType.READ, EvidenceType.WATCHED}]
        weak = [skill.name for skill in skills if skill.mastery_state in {MasteryState.UNKNOWN, MasteryState.EXPOSED, MasteryState.STALE}]
        report = {
            "skills_assessed": len(skills),
            "evidence_recorded": len(evidence),
            "demonstration_evidence": len(demonstrated),
            "consumption_evidence": len(consumption),
            "weak_or_stale_skills": weak,
            "proposed_actions": [item.action for item in recommendations[:5]],
            "honest_feedback": (
                "Activity increased, but demonstrated capability did not increase proportionally."
                if consumption and not demonstrated
                else "Evidence includes demonstrated work; keep testing retention and transfer."
            ),
        }
        context.repository.append_audit_event(EventType.WEEKLY_REVIEW_COMPLETED, report)
        return AgentResult(
            output={"weekly_review": report},
            events=[(EventType.WEEKLY_REVIEW_COMPLETED, report)],
            decisions=[report["honest_feedback"]],
        )
